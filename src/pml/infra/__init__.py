"""CPU-first discovery, workload execution and resource sampling."""

from .discovery import inspect_hardware
from .profiler import Profiler
from .runner import benchmark_command, run_workload

__all__ = ["Profiler", "benchmark_command", "inspect_hardware", "run_workload"]
