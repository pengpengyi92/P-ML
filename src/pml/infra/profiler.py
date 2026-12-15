"""Bounded-memory sampling. A missed peak cannot be recovered from these values."""

import math
import os
import threading
import time

import psutil

from .discovery import NA, gpu_query, number


def positive(value):
    return (type(value) in (float, int) and 0 < value <= threading.TIMEOUT_MAX
            and math.isfinite(value))


class _Samples:
    def __init__(self):
        self.last = self.peak = NA
        self.total = self.count = 0

    def add(self, value):
        if value != NA:
            self.last = value
            self.peak = max(value, self.peak) if self.count else value
            self.total += value
            self.count += 1

    @property
    def mean(self):
        return self.total / self.count if self.count else NA


class _Device:
    def __init__(self):
        self.util = _Samples()
        self.memory = _Samples()
        self.temperature = _Samples()
        self.power = _Samples()
        self.last_time = None
        self.joules = self.span = self.count = 0

    def observe(self, now, raw):
        util, memory, temperature, power = map(number, raw)
        self.util.add(util)
        self.memory.add(memory)
        self.temperature.add(temperature)
        # Integrate only across consecutive valid power samples, with no
        # extrapolation before the first sample or after the last one.
        if self.last_time is not None and power != NA:
            delta = now - self.last_time
            self.joules += (self.power.last + power) * delta / 2
            self.span += delta
        self.last_time = now if power != NA else None
        self.power.add(power)
        self.count += 1

    def summary(self, index):
        return {
            "index": index, "samples": self.count, "utilization_pct": self.util.mean,
            "vram_mib": self.memory.last, "peak_vram_mib": self.memory.peak,
            "temperature_c": self.temperature.mean, "power_w": self.power.mean,
            "estimated_energy_j": self.joules if self.span else NA,
            "energy_observation_s": self.span if self.span else NA,
            # utilization.memory is a busy fraction, not byte throughput.
            "memory_bandwidth_gb_s": NA,
        }


class Profiler:
    """Observe the current process (or the given PID), host and visible NVIDIA GPUs.

    CPU percentages omit the first reading. Process CPU may exceed 100% on
    multiple cores. Device counters are shared by all processes. This context
    can be used once; workload errors propagate after the result is recorded.
    """

    def __init__(self, interval: float, *, pid: int | None = None):
        if not positive(interval):
            raise ValueError("sampling interval must be finite and positive")
        self.interval = interval
        self.pid = pid
        self.stop = threading.Event()
        self.ready = threading.Event()
        self.devices = {}
        self.rss = _Samples()
        self.ram = _Samples()
        self.system_cpu = _Samples()
        self.process_cpu = _Samples()
        self.samples = 0
        self.result = {}

    def _sample_host(self):
        try:
            process = psutil.Process(self.pid)
        except (psutil.Error, OSError):
            process = None
        while not self.stop.is_set():
            tick = time.perf_counter()
            try:
                memory = psutil.virtual_memory()
                self.ram.add(memory.total - memory.available)
                cpu = psutil.cpu_percent()
                if self.samples:
                    self.system_cpu.add(cpu)
            except (OSError, psutil.Error, NotImplementedError):
                pass
            if process is not None:
                try:
                    self.rss.add(process.memory_info().rss)
                    cpu = process.cpu_percent()
                    if self.samples:
                        self.process_cpu.add(cpu)
                except (OSError, psutil.Error, NotImplementedError):
                    process = None
            self.samples += 1
            self.ready.set()
            self.stop.wait(max(0, self.interval - (time.perf_counter() - tick)))

    def _sample_gpu(self):
        while not self.stop.is_set():
            tick = time.perf_counter()
            rows = gpu_query("index,utilization.gpu,memory.used,temperature.gpu,power.draw")
            now = time.perf_counter()
            if not rows or self.stop.is_set():
                break
            for index, *values in rows:
                device = self.devices.setdefault(int(index), _Device())
                device.observe(now, values)
            self.stop.wait(max(0, self.interval - (now - tick)))

    def __enter__(self):
        if hasattr(self, "threads"):
            raise RuntimeError("use a new Profiler for each measurement")
        self.start = time.perf_counter()
        self.threads = [threading.Thread(target=self._sample_host, daemon=True)]
        if os.getenv("PML_CPU_ONLY") != "1":
            self.threads.append(threading.Thread(target=self._sample_gpu, daemon=True))
        for thread in self.threads:
            thread.start()
        # Fast client-side workloads can finish before the sampling thread
        # gets CPU time. Take a baseline first, but never delay the deadline
        # for an already-running child or wait for a GPU probe.
        if self.pid is None:
            self.ready.wait(timeout=1)
        return self

    def __exit__(self, *_):
        elapsed = time.perf_counter() - self.start
        self.stop.set()
        for thread in self.threads:
            thread.join()
        self.result = {
            "elapsed_s": elapsed, "interval_s": self.interval, "samples": self.samples,
            "process_cpu_pct": self.process_cpu.mean, "system_cpu_pct": self.system_cpu.mean,
            "rss_bytes": self.rss.last, "peak_rss_bytes": self.rss.peak,
            "peak_ram_bytes": self.ram.peak,
            "gpus": [gpu.summary(idx) for idx, gpu in sorted(self.devices.items())] or NA,
            "scope": "Sampled root process RSS and CPU; host RAM = total - available; "
                     "device-wide GPU; energy ESTIMATED only over sampled spans.",
        }
