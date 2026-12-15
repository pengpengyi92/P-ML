"""Entry points: safe defaults, explicit commands, no implicit model downloads."""

import argparse
import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

from . import __version__
from .infra import Profiler, benchmark_command, inspect_hardware, run_workload
from .inference import benchmark
from .records import NA, new_run, validate
from .report import export, markdown, summary


def arguments():
    parser = argparse.ArgumentParser(prog="pml")
    parser.add_argument("--version", action="version", version=__version__)
    groups = parser.add_subparsers(dest="kind", required=True)
    for kind in ("infra", "inference"):
        actions = groups.add_parser(kind).add_subparsers(dest="action", required=True)
        if kind == "infra":
            inspect = actions.add_parser("inspect")
            inspect.add_argument("--output", type=Path, help="hardware JSON")
        for action in (("report", "profile", "benchmark") if kind == "infra"
                       else ("report", "compare", "benchmark")):
            cmd = actions.add_parser(action)
            cmd.add_argument("--output", type=Path, help="JSON path or report destination (.md)")
            if action in ("report", "compare"):
                cmd.add_argument("--input", required=True, type=Path)
                continue
            cmd.add_argument("--warmup", type=int, default=0 if action == "profile" else 1)
            cmd.add_argument("--timeout", type=float, default=30, help="seconds per attempt")
            cmd.add_argument("--interval", type=float, default=0.05, help="sampling seconds")
            cmd.add_argument("--seed", type=int, default=42)
            if kind == "infra":
                cmd.add_argument("--repetitions", type=int, default=1 if action == "profile" else 3)
                if action == "profile":
                    cmd.add_argument("command", nargs=argparse.REMAINDER)
                else:
                    cmd.add_argument("--workload", choices=["cpu-matmul", "gpu-matmul"], default="cpu-matmul")
            else:
                cmd.add_argument("--backend", choices=["mock", "openai", "vllm", "sglang"], default="mock")
                cmd.add_argument("--base-url")
                cmd.add_argument("--model")
                cmd.add_argument("--workload", default="short", choices=[
                    "short", "long-short", "long-context", "repeated-prefix", "mixed"])
                cmd.add_argument("--requests", type=int, default=8)
                cmd.add_argument("--concurrency", type=int, default=1)
                cmd.add_argument("--rate", type=float, default=0, help="requests/s, zero for unpaced")
                cmd.add_argument("--slo-ms", type=float, default=1000)
    return parser


def infrastructure(args):
    config = {k: getattr(args, k) for k in ("warmup", "repetitions", "timeout", "interval", "seed")}
    if args.action == "profile":
        if len(args.command) < 2 or args.command[0] != "--":
            raise ValueError("Use profile -- PROGRAM [ARG ...]")
        command = args.command[1:]
        config.update(workload="explicit-command", seed=NA,
                      argv_sha256=hashlib.sha256(json.dumps(command).encode()).hexdigest())
    else:
        config["workload"] = args.workload
        command = benchmark_command(args.workload, args.seed)
    run = new_run("infra", config)
    rows = run_workload(command, repetitions=args.repetitions, warmup=args.warmup,
                        interval=args.interval, timeout=args.timeout)
    scored = [r for r in rows if not r["warmup"]]
    times = [r["elapsed_s"] for r in scored if r["status"] == "ok"]
    run["runs"] = rows
    run["metrics"] = {
        "successes": len(times), "attempts": len(scored),
        "timeouts": sum(r["status"] == "timeout" for r in scored),
        "failures": sum(r["status"] == "error" for r in scored),
        "median_s": statistics.median(times) if times else NA,
    }
    if all(r["exit_code"] == NA for r in rows):
        run["evidence"] = "NOT_RUN"
    return run


def inference(args):
    if args.backend == "mock":
        if args.base_url or args.model not in (None, "mock"):
            raise ValueError("Do not supply an endpoint or real model to mock")
        args.model = "mock"
    elif not args.base_url or not args.model:
        raise ValueError("HTTP requires an explicit --base-url and --model")
    config = {k: getattr(args, k) for k in (
        "backend", "model", "workload", "requests", "concurrency", "rate",
        "seed", "timeout", "warmup", "slo_ms")}
    run = new_run("inference", {**config, "interval": args.interval, "repetitions": 1})
    with Profiler(args.interval) as profile:
        result = benchmark(**config, base_url=args.base_url)
    run.update(result, resources=profile.result)
    return run


def analyze(args):
    files = [args.input]
    if args.action == "compare" and args.input.is_dir():
        files = sorted(args.input.glob("*.json"))
    runs = [validate(json.loads(p.read_text(encoding="utf-8")), args.kind) for p in files]
    if not runs or len({r["run_id"] for r in runs}) != len(runs):
        raise ValueError("Supply distinct benchmark runs")
    if args.output and args.output.suffix != ".md":
        raise ValueError("Report output must be a Markdown path (.md)")
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
    report = markdown(runs, args.output)
    if args.output:
        args.output.write_text(report, encoding="utf-8")
    else:
        print(report)


def main(argv=None):
    parser = arguments()
    args = parser.parse_args(argv)
    try:
        if args.action in ("report", "compare"):
            analyze(args)
            return 0
        if args.output and args.output.suffix != ".json":
            raise ValueError("Use --output PATH.json to save a run")
        if args.action == "inspect":
            result = json.dumps(inspect_hardware(), indent=2, allow_nan=False)
            if args.output:
                args.output.parent.mkdir(parents=True, exist_ok=True)
                args.output.write_text(result + "\n", encoding="utf-8")
            print(result)
            return 0
        if not math.isfinite(args.interval) or not 0.005 <= args.interval <= 60:
            raise ValueError("Sampling interval must be 0.005 to 60 seconds")
        run = validate(infrastructure(args) if args.kind == "infra" else inference(args))
        if args.output:
            export(run, args.output)
        print(summary(run))
        rows = run["runs"] if args.kind == "infra" else run["requests"] + run["warmups"]
        return 1 if any(row["status"] != "ok" for row in rows) else 0
    except (ValueError, OSError, KeyError, TypeError, RuntimeError, OverflowError) as exc:
        print(f"pml: {exc}", file=sys.stderr)
        return 2
