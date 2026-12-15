"""Versioned, privacy-conscious envelopes shared by the two runners."""

import hashlib
import json
import math
import subprocess
import uuid
from datetime import datetime, timezone
from pathlib import Path

import psutil

from . import __version__
from .infra import inspect_hardware

NA = "UNAVAILABLE"
SCHEMA = "pml.run/1"


def revision():
    # Do not attribute an installed package to an arbitrary caller's Git checkout.
    root = Path(__file__).resolve().parents[2]
    if not (root / ".git").exists() or not (root / "src/pml").is_dir():
        return NA, NA

    def git(*args):
        return subprocess.check_output(
            ["git", "-C", str(root), *args], text=True,
            stderr=subprocess.DEVNULL, timeout=3,
        ).strip()

    try:
        return git("rev-parse", "HEAD"), bool(git("status", "--porcelain", "--", "src/pml", "pyproject.toml"))
    except (OSError, subprocess.SubprocessError):
        return NA, NA


def new_run(kind, config):
    commit, dirty = revision()
    simulated = config.get("backend") == "mock"
    fingerprint = hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()
    return {
        "schema": SCHEMA,
        "kind": kind,
        "run_id": uuid.uuid4().hex,
        "config_sha256": fingerprint,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "evidence": "SIMULATED" if simulated else "MEASURED",
        "software": {"pml": __version__, "psutil": psutil.__version__,
                     "commit": commit, "source_dirty": dirty},
        "hardware": inspect_hardware(),
        "config": config,
        "method": {
            "wall": "Monotonic seconds; separate warmups excluded from scored rows.",
            "resources": "Sampled RSS (root process), system RAM and device-wide GPU signals; short peaks may be missed.",
            "energy": "ESTIMATED over sampled power span only. UNAVAILABLE is never zero.",
            "scope": ("Client resources include discovery of serving capabilities and warmup, NOT remote server attribution."
                      if kind == "inference" else "Child process wall clock includes startup. No process-tree attribution."),
            "limitations": ("Synthetic tokens and local mock timing; not model performance."
                            if simulated else "Local observations; neither costs nor production capacity inferred."),
        },
    }


def _finite(value):
    if isinstance(value, dict):
        return all(_finite(v) for v in value.values())
    if isinstance(value, list):
        return all(_finite(v) for v in value)
    return not isinstance(value, float) or math.isfinite(value)


def validate(run, kind=None):
    if (not isinstance(run, dict) or run.get("schema") != SCHEMA
            or run.get("kind") not in ("infra", "inference")
            or (kind and run["kind"] != kind) or not _finite(run)):
        raise ValueError("Invalid or incompatible P-ML result")
    for key in ("config", "hardware", "software", "method", "metrics"):
        if not isinstance(run.get(key), dict):
            raise ValueError(f"Missing or invalid {key}")
    key = "requests" if run["kind"] == "inference" else "runs"
    rows = run.get(key)
    if not isinstance(rows, list) or not rows or any(
        not isinstance(r, dict) or r.get("status") not in ("ok", "error", "timeout")
        for r in rows
    ):
        raise ValueError("Missing or invalid observations")
    if not all(isinstance(run.get(k), str) and run[k] for k in
               ("run_id", "config_sha256", "timestamp", "evidence")):
        raise ValueError("Missing run metadata")
    digest = hashlib.sha256(json.dumps(run["config"], sort_keys=True).encode()).hexdigest()
    if run["config_sha256"] != digest:
        raise ValueError("Configuration fingerprint mismatch")
    if run["evidence"] not in ("SIMULATED", "MEASURED", "NOT_RUN"):
        raise ValueError("Invalid evidence type")
    if key == "requests":
        if not isinstance(run.get("resources"), dict) or not isinstance(run.get("warmups"), list):
            raise ValueError("Missing profiling or warmup results")
        if len(rows) != run["config"].get("requests") or len(run["warmups"]) != run["config"].get("warmup"):
            raise ValueError("Request count mismatch")
        required = ("requests_per_s", "goodput_per_s", "p50_ms", "p95_ms", "p99_ms",
                    "ttft_ms", "tpot_ms", "error_rate", "timeout_rate", "success_rate", "tokens_per_s")
        if run["config"].get("backend") == "mock" and run["evidence"] != "SIMULATED":
            raise ValueError("Mock evidence must be SIMULATED")
    else:
        required = ("successes", "attempts", "median_s", "timeouts", "failures")
        if (sum(r.get("warmup") is False for r in rows) != run["config"].get("repetitions")
                or sum(r.get("warmup") is True for r in rows) != run["config"].get("warmup")):
            raise ValueError("Repetition count mismatch")
    if key == "requests":
        if any(not isinstance(r, dict) or r.get("status") not in ("ok", "error", "timeout")
               for r in run["warmups"]):
            raise ValueError("Malformed warmup")
        for name in ("success_rate", "error_rate", "timeout_rate"):
            value = run["metrics"].get(name)
            if type(value) not in (int, float) or not 0 <= value <= 1:
                raise ValueError("Invalid rate")
        samples = [run["resources"]]
    else:
        samples = [r.get("resources") for r in rows]
    for sample in samples:
        if not isinstance(sample, dict):
            raise ValueError("Malformed resource sample")
        devices = sample.get("gpus", NA)
        if devices != NA and (not isinstance(devices, list)
                              or any(not isinstance(d, dict) or type(d.get("index")) is not int for d in devices)):
            raise ValueError("Malformed GPU observations")
    for field in required:
        value = run["metrics"].get(field)
        if value != NA and (type(value) not in (float, int) or value < 0):
            raise ValueError(f"Missing or invalid metric: {field}")
    return run
