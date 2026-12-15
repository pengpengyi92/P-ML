"""Aggregation for a single measured window. Never impute missing observations."""

from math import ceil, isfinite
from statistics import fmean

UNAVAILABLE = "UNAVAILABLE"


def summarize(rows: list[dict], elapsed_s: float, slo_ms: float) -> dict:
    """Nearest-rank latencies; successful requests / wall time including failures."""
    if not rows or not all(isfinite(value) and value > 0 for value in (elapsed_s, slo_ms)):
        raise ValueError("expected a nonempty window and positive duration and SLO")
    if any(r["status"] not in ("ok", "timeout", "error") for r in rows):
        raise ValueError("unknown request outcome")
    ok = [r for r in rows if r["status"] == "ok"]
    latencies = sorted(r["latency_ms"] for r in ok)
    result = {
        "elapsed_s": elapsed_s,
        "requests_per_s": len(ok) / elapsed_s,
        "goodput_per_s": sum(ms <= slo_ms for ms in latencies) / elapsed_s,
        "success_rate": len(ok) / len(rows),
        "error_rate": sum(r["status"] == "error" for r in rows) / len(rows),
        "timeout_rate": sum(r["status"] == "timeout" for r in rows) / len(rows),
    }
    for percentile in (50, 95, 99):
        rank = ceil(len(ok) * percentile / 100)
        result[f"p{percentile}_ms"] = latencies[rank - 1] if ok else UNAVAILABLE
    for name in ("ttft", "tpot"):
        values = [r[name + "_ms"] for r in ok if r[name + "_ms"] != UNAVAILABLE]
        result[name + "_count"] = len(values)
        result[name + "_ms"] = fmean(values) if values else UNAVAILABLE
    for key in ("input_tokens", "output_tokens"):
        counts = [r[key] for r in ok]
        result[key] = sum(counts) if counts and UNAVAILABLE not in counts else UNAVAILABLE
    output = result["output_tokens"]
    result["tokens_per_s"] = output / elapsed_s if output != UNAVAILABLE else UNAVAILABLE
    return result
