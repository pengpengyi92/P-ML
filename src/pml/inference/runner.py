"""Bounded concurrency, optionally paced arrivals, and isolated warmup."""

import http.client
import math
import time
from concurrent.futures import ThreadPoolExecutor

from .adapters import HTTP_ADAPTERS, Adapter, ContractError, MockAdapter
from .metrics import UNAVAILABLE, summarize
from .workloads import WORKLOADS, prompt_for


def _one(adapter: Adapter, workload, seed, index, timeout, scheduled=None):
    prompt = prompt_for(workload, seed, index)
    row = {
        "index": index,
        "workload": prompt.workload,
        "max_tokens": prompt.max_tokens,
        "input_tokens": UNAVAILABLE,
        "output_tokens": UNAVAILABLE,
        "ttft_ms": UNAVAILABLE,
        "tpot_ms": UNAVAILABLE,
        "protocol": UNAVAILABLE,
        "status": "error",
        "error": None,
    }
    dispatched = time.perf_counter()
    start = dispatched if scheduled is None else scheduled
    row["queue_ms"] = 1000 * (dispatched - start)
    try:
        observation = adapter.generate(prompt, timeout)
        if time.perf_counter() - dispatched >= timeout:
            raise TimeoutError
        row.update(status="ok", protocol=observation.protocol,
                   input_tokens=observation.input_tokens, output_tokens=observation.output_tokens)
        first, last = observation.first, observation.last
        tokens = observation.output_tokens
        if first is not None:
            row["ttft_ms"] = 1000 * (first - start)
            # A single buffered delta provides no inter-token timing information.
            if last is not None and isinstance(tokens, int) and tokens > 1:
                row["tpot_ms"] = 1000 * (last - first) / (tokens - 1)
    except TimeoutError:
        row.update(status="timeout", error="deadline_exceeded")
    except ContractError as exc:
        row["error"] = str(exc)
    except (OSError, http.client.HTTPException):
        row["error"] = "transport_error"
    except (ValueError, RecursionError):
        row["error"] = "invalid_response"
    row["latency_ms"] = 1000 * (time.perf_counter() - start)
    return row


def _validate(workload, requests, concurrency, rate, seed, timeout, warmup, slo_ms):
    if workload not in WORKLOADS:
        raise ValueError("unknown workload")
    for name, value, lower, upper in (
        ("requests", requests, 1, 10_000),
        ("concurrency", concurrency, 1, 128),
        ("warmup", warmup, 0, 1_000),
    ):
        if type(value) is not int or not lower <= value <= upper:
            raise ValueError(f"{name} must be an integer in [{lower}, {upper}]")
    if type(seed) is not int:
        raise ValueError("seed must be an integer")
    for value in (rate, timeout, slo_ms):
        if type(value) not in (int, float) or not math.isfinite(value):
            raise ValueError("rate, timeout and SLO must be finite numbers")
    if not 0 < timeout <= 3600 or slo_ms <= 0:
        raise ValueError("timeout must be in (0, 3600] seconds and SLO positive")
    if rate < 0 or (rate and (requests - 1) / rate > 86400):
        raise ValueError("use a non-negative arrival rate and at most 24h of scheduled arrivals")


def benchmark(*, backend="mock", base_url=None, model=None, workload="short",
              requests=8, concurrency=1, rate=0, seed=42, timeout=30,
              warmup=1, slo_ms=1000) -> dict:
    """Probe the explicit server, warm serially, then measure the scheduled window.

    Rate zero keeps up to 'concurrency' calls in flight, without client queue
    latency. Positive rates use a fixed arrival grid and include queueing in
    latency and TTFT. The network timeout always starts at worker dispatch.
    """
    _validate(workload, requests, concurrency, rate, seed, timeout, warmup, slo_ms)
    if backend == "mock":
        if base_url is not None or model not in (None, "mock"):
            raise ValueError("mock does not accept an endpoint or a real model")
        adapter = MockAdapter()
    elif backend in HTTP_ADAPTERS:
        adapter = HTTP_ADAPTERS[backend](base_url, model, timeout)
    else:
        raise ValueError("unknown backend")

    warmups = [_one(adapter, workload, seed, i, timeout) for i in range(-warmup, 0)]
    with ThreadPoolExecutor(max_workers=min(requests, concurrency)) as pool:
        pending = []
        start = time.perf_counter()
        for index in range(requests):
            scheduled = start + index / rate if rate else None
            if scheduled is not None:
                delay = scheduled - time.perf_counter()
                if delay > 0:
                    time.sleep(delay)
            pending.append(pool.submit(_one, adapter, workload, seed, index, timeout, scheduled))
        rows = [future.result() for future in pending]
        elapsed = time.perf_counter() - start

    ok = [row for row in rows if row["status"] == "ok"]
    return {
        "requests": rows,
        "warmups": warmups,
        "metrics": summarize(rows, elapsed, slo_ms),
        "backend_version": adapter.version,
        "capabilities": {
            "model_list_checked": backend != "mock",
            "scheduler_limits": getattr(adapter, "scheduler_limits", None) or UNAVAILABLE,
            "observed_protocols": sorted({row["protocol"] for row in ok}),
            "usage_complete": bool(ok) and all(
                UNAVAILABLE not in (r["input_tokens"], r["output_tokens"]) for r in ok
            ),
        },
        # Concurrency is client-side, not the server's batch size.
        "batch_size": UNAVAILABLE,
    }
