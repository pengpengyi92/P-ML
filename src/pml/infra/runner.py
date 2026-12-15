"""Explicit local argv only; do not save arguments or output in benchmark results."""

import hashlib
import json
import os
import signal
import subprocess
import sys
import time

import psutil

from .discovery import NA
from .profiler import Profiler, positive


def benchmark_command(name: str, seed: int) -> list[str]:
    """Return a shell-free invocation of one of the two bundled workloads."""
    if name not in ("cpu-matmul", "gpu-matmul"):
        raise ValueError("unknown microbenchmark")
    if type(seed) is not int or not 0 <= seed < 2**63:
        raise ValueError("seed must be a nonnegative signed 64-bit integer")
    if name == "gpu-matmul" and os.getenv("PML_CPU_ONLY") == "1":
        raise ValueError("GPU benchmark disabled in CPU-only mode")
    return [sys.executable, "-m", "pml.infra.microbench", name, str(seed)]


def _stop(child):
    """Stop the workload on timeout or cancellation, including normal descendants."""
    if os.name == "posix":
        try:
            os.killpg(child.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    else:
        try:
            descendants = psutil.Process(child.pid).children(recursive=True)
        except psutil.Error:
            descendants = []
        child.kill()
        for descendant in descendants:
            try:
                descendant.kill()
            except psutil.Error:
                pass
    child.wait()


def _run_once(command, interval, timeout):
    start = time.perf_counter()
    try:
        child = subprocess.Popen(
            command, shell=False, start_new_session=os.name == "posix",
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
    except (OSError, ValueError) as error:
        return {
            "status": "error", "exit_code": NA, "elapsed_s": time.perf_counter() - start,
            "resources": {}, "error": f"launch: {type(error).__name__}",
        }

    try:
        with Profiler(interval, pid=child.pid) as profiler:
            try:
                child.wait(timeout=max(0, timeout - (time.perf_counter() - start)))
                status = "ok" if child.returncode == 0 else "error"
                error = None if status == "ok" else f"nonzero exit: {child.returncode}"
            except subprocess.TimeoutExpired:
                _stop(child)
                status, error = "timeout", "workload deadline exceeded"
            elapsed = time.perf_counter() - start
    finally:
        if child.poll() is None:
            _stop(child)
    return {
        "status": status, "exit_code": child.returncode, "elapsed_s": elapsed,
        "resources": profiler.result, "error": error,
    }


def run_workload(command: list[str], *, repetitions: int = 1, warmup: int = 0,
                 interval: float = 0.1, timeout: float = 60) -> list[dict]:
    """Measure spawn through exit for each cold process. Keep warmups separate.

    Supply only trusted commands. This is not an isolation boundary. No shell
    expansion or automatic command generation; stdout and stderr are discarded.
    """
    if (not isinstance(command, list) or not command
            or any(not isinstance(arg, str) or "\x00" in arg for arg in command)
            or not command[0].strip()):
        raise ValueError("expected a nonempty argv list of strings")
    if type(repetitions) is not int or repetitions < 1 or type(warmup) is not int or warmup < 0:
        raise ValueError("expected positive repetitions and nonnegative warmups")
    if not positive(interval) or not positive(timeout):
        raise ValueError("interval and timeout must be finite and positive")
    # The interpreter installation path is not part of the bundled workload.
    identity = command
    if command[:3] == [sys.executable, "-m", "pml.infra.microbench"]:
        identity = ["python", *command[1:]]
    workload_id = hashlib.sha256(json.dumps(identity).encode()).hexdigest()
    return [
        {"workload_id": workload_id, "warmup": i < warmup, "iteration": i,
         **_run_once(command, interval, timeout)}
        for i in range(warmup + repetitions)
    ]
