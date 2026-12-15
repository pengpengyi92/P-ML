"""Read host facts without importing a framework or initializing a CUDA context."""

import csv
import math
import os
import platform
import shutil
import subprocess
from importlib import metadata
from pathlib import Path

import psutil

NA = "UNAVAILABLE"


def _cpu_model():
    try:
        if platform.system() == "Windows":
            import winreg

            key = r"HARDWARE\DESCRIPTION\System\CentralProcessor\0"
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key) as handle:
                return winreg.QueryValueEx(handle, "ProcessorNameString")[0].strip() or NA
        if platform.system() == "Linux":
            with Path("/proc/cpuinfo").open(errors="replace") as source:
                for line in source:
                    key, _, value = line.partition(":")
                    if key.strip() == "model name" and value.strip():
                        return value.strip()
    except (OSError, ImportError):
        pass
    return platform.processor() or NA


def _version(package):
    try:
        return metadata.version(package) or NA
    except (metadata.PackageNotFoundError, OSError):
        return NA


def number(value):
    """Unsupported counters such as [N/A] are missing, not zero."""
    try:
        value = float(value)
    except ValueError:
        return NA
    return value if math.isfinite(value) and value >= 0 else NA


def gpu_query(fields):
    """Use only fixed, read-only queries. Never count a failed probe as zero GPUs."""
    if os.getenv("PML_CPU_ONLY") == "1":
        return []
    program = shutil.which("nvidia-smi")
    if not program or Path(program).resolve().parent == Path.cwd():
        return []
    try:
        result = subprocess.run(
            [program, "--query-gpu=" + fields, "--format=csv,noheader,nounits"],
            capture_output=True, check=True, text=True, timeout=2,
        )
        rows = []
        for row in csv.reader(result.stdout.splitlines(), skipinitialspace=True):
            if len(row) != fields.count(",") + 1 or not row[0].isdigit():
                return []
            rows.append([item.strip() for item in row])
        return rows
    except (OSError, subprocess.SubprocessError, csv.Error, UnicodeError):
        return []


def inspect_hardware() -> dict:
    """Return visible NVIDIA inventory, not a claim that a CUDA kernel ran."""
    devices = [
        {"index": int(index), "model": model or NA, "vram_mib": number(total),
         "driver": driver or NA}
        for index, model, total, driver in gpu_query("index,name,memory.total,driver_version")
    ]
    try:
        memory = psutil.virtual_memory()
        total, available = memory.total, memory.available
    except (psutil.Error, OSError, NotImplementedError):
        total = available = NA

    def cores(logical):
        try:
            return psutil.cpu_count(logical=logical) or NA
        except (psutil.Error, OSError, NotImplementedError):
            return NA

    return {
        "os": f"{platform.system()} {platform.release()}".strip() or NA,
        "cpu_model": _cpu_model(),
        "architecture": platform.machine() or NA,
        "physical_cores": cores(False),
        "logical_cores": cores(True),
        "ram_bytes": total,
        "available_ram_bytes": available,
        "gpu_count": len(devices) or NA,
        "gpus": devices or NA,
        "backends": ["cpu"] + (["nvidia-smi"] if devices else []),
        "backend_scope": "Discovery and resource telemetry, not kernel execution",
        "gpu_probe": "NOT_RUN" if os.getenv("PML_CPU_ONLY") == "1" else (
            "MEASURED" if devices else NA
        ),
        "gpu_scope": "NVIDIA inventory only; accelerator runtime capability NOT_RUN",
        "python": platform.python_version(),
        "frameworks": {name: _version(name) for name in (
            "psutil", "torch", "tensorflow", "jax", "vllm", "sglang", "numpy"
        )},
    }
