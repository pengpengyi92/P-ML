"""Plain text, CSV, Markdown and self-contained SVG from one recorded observation."""

import csv
import json
from collections import Counter
from html import escape
from urllib.parse import quote

from .records import NA


def number(value):
    return type(value) in (float, int)


def pretty(value):
    return f"{value:.5g}" if isinstance(value, float) else str(value)


def summary(run):
    failures = Counter(r["status"] for r in observations(run) if r["status"] != "ok")
    title = f"{run['kind']} | {run['evidence']} | {run['run_id']}"
    metrics = "  ".join(f"{k}={pretty(v)}" for k, v in run["metrics"].items())
    return f"{title}\n{metrics}\nAll attempts (incl. warmup) failures: {dict(failures)}"


def observations(run):
    if run["kind"] == "infra":
        yield from run["runs"]
    else:
        for key in ("warmups", "requests"):
            for row in run[key]:
                yield {**row, "warmup": key == "warmups"}


def export(run, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(run, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    rows = list(observations(run))
    columns = ["run_id", "evidence", "config_sha256"] + sorted(set().union(*(r.keys() for r in rows)))
    with path.with_suffix(".csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for row in rows:
            item = {**row, **{k: run[k] for k in columns[:3]}}
            writer.writerow({k: json.dumps(v) if isinstance(v, (dict, list)) else v for k, v in item.items()})
    report = path.with_suffix(".md")
    report.write_text(markdown([run], report), encoding="utf-8")


def bars(title, unit, points):
    """One zero-based axis per unit. Missing samples get text, not a zero bar."""
    maximum = max([v for _, v in points if number(v)] + [1e-15])
    height = 76 + 28 * max(1, len(points))
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 {height}" role="img">',
        f'<title>{escape(title)} ({escape(unit)})</title>',
        '<rect width="100%" height="100%" rx="10" fill="#102337"/>',
        '<g font-family="monospace" fill="#e3effa" font-size="14">',
        f'<text x="20" y="32" font-size="16">{escape(title)}  /  {escape(unit)}</text>',
    ]
    for i, (label, value) in enumerate(points or [("No samples", NA)]):
        y = 65 + 28 * i
        svg.append(f'<text x="20" y="{y}">{escape(label)}</text>')
        if number(value):
            svg.append(f'<rect x="282" y="{y-12}" width="{430*value/maximum:.2f}" height="13" fill="#51d8bf"/>')
        svg.append(f'<text x="726" y="{y}">{escape(pretty(value))}</text>')
    return "\n".join([*svg, "</g></svg>\n"])


def charts(runs):
    memory, gpu, latency, speed, timing, errors, goodput = [], [], [], [], [], [], []
    for i, run in enumerate(runs, 1):
        label = f"R{i}"
        metrics = run["metrics"]
        if run["kind"] == "inference":
            scope = [run["resources"]]
            label += f" c={run['config']['concurrency']}"
            speed.append((label, metrics["requests_per_s"]))
            for p in ("p50", "p95", "p99"):
                latency.append((f"{label} {p}", metrics[p + "_ms"]))
            for key in ("ttft", "tpot"):
                timing.append((f"{label} {key}", metrics[key + "_ms"]))
            for key in ("error", "timeout"):
                errors.append((f"{label} {key}", metrics[key + "_rate"]))
            goodput.extend([(label + " successful", metrics["requests_per_s"]),
                             (label + " within SLO", metrics["goodput_per_s"])])
        else:
            scope = [r["resources"] for r in run["runs"] if not r["warmup"]]
        for j, sample in enumerate(scope, 1):
            name = f"{label} #{j}"
            rss = sample.get("peak_rss_bytes")
            memory.append((name + " peak RSS", rss / 2**20 if number(rss) else NA))
            devices = sample.get("gpus")
            if not isinstance(devices, list) or not devices:
                gpu.append((name, NA))
                continue
            for device in devices:
                dev = f"{name} GPU{device['index']}"
                memory.append((dev + " peak", device.get("peak_vram_mib", NA)))
                gpu.append((dev, device.get("utilization_pct", NA)))
    if speed:
        yield "latency", "Successful latency distribution", "ms", latency
        yield "throughput", "Throughput by concurrency", "successful requests/s", speed
        yield "stream", "Mean TTFT and TPOT", "ms", timing
        yield "errors", "Errors and timeouts", "fraction of requests", errors
        yield "qos", "Throughput vs goodput", "requests/s", goodput
    yield "memory", "Sampled peak RSS and device VRAM", "MiB", memory
    yield "gpu", "Device-wide GPU utilization", "%", gpu


def markdown(runs, path=None):
    if len({r["evidence"] for r in runs}) > 1:
        raise ValueError("Separate simulations, measured results and unexecuted runs")
    lines = ["# P-ML | Benchmark report", "",
             "Each row is a separate run, not an estimate of production capacity. "
             "Compare like workloads, machines, version pins and deadlines only. "
             "SIMULATED means local mock traffic, never measured model speed.", ""]
    for i, run in enumerate(runs, 1):
        lines.extend([f"## R{i} · {run['kind']} · {run['evidence']}", "",
                      f"Run: {run['run_id']} · {run['timestamp']}", "",
                      "| Metric | Value |", "| :-- | --: |"])
        for key, value in run["metrics"].items():
            lines.append(f"| {escape(key)} | {escape(pretty(value))} |")
        issues = Counter(row["error"] for row in observations(run) if row["status"] != "ok")
        metadata = {k: run[k] for k in (
            "config", "software", "hardware", "backend_version", "capabilities",
            "batch_size", "resources", "method") if k in run}
        if run["kind"] == "infra":
            metadata["runs"] = run["runs"]
        metadata["failures_including_warmups"] = dict(issues)
        lines.extend(["", "### Conditions and observations", "", "~~~json",
                      json.dumps(metadata, indent=2), "~~~", ""])
    if path:
        lines += ["## Figures", "", "Each plot uses its own scale. R numbers refer to runs above.", ""]
        for slug, title, unit, points in charts(runs):
            fig = path.with_name(f"{path.stem}-{slug}.svg")
            title = f"{runs[0]['evidence']} | {title}"
            fig.write_text(bars(title, unit, points), encoding="utf-8")
            lines.extend([f"![{title}]({quote(fig.name)})", ""])
    return "\n".join(lines)
