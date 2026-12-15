"""Seeded smoke tests, not peak FLOPS measurements."""

import os
import random
import sys


def cpu_matmul(seed: int):
    n = 128
    rng = random.Random(seed)
    left = [[rng.random() for _ in range(n)] for _ in range(n)]
    right = [[rng.random() for _ in range(n)] for _ in range(n)]
    columns = list(zip(*right))
    return [[sum(a * b for a, b in zip(row, col)) for col in columns] for row in left]


def gpu_matmul(seed: int):
    if os.getenv("PML_CPU_ONLY") == "1":
        raise SystemExit("GPU benchmark disabled in CPU-only mode")
    try:
        import torch
    except ImportError:
        raise SystemExit("gpu-matmul requires an existing PyTorch installation") from None
    if not torch.cuda.is_available():
        raise SystemExit("PyTorch GPU runtime unavailable")
    torch.manual_seed(seed)
    left, right = (torch.rand((1024, 1024), device="cuda") for _ in range(2))
    result = left @ right
    torch.cuda.synchronize()
    return result


if __name__ == "__main__":
    workloads = {"cpu-matmul": cpu_matmul, "gpu-matmul": gpu_matmul}
    if len(sys.argv) != 3 or sys.argv[1] not in workloads:
        raise SystemExit("expected [cpu-matmul|gpu-matmul] SEED")
    workloads[sys.argv[1]](int(sys.argv[2]))
