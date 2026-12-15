# Optional GPU path

With an already configured PyTorch CUDA environment and permission to run locally, unset the CPU-only flag and use `pml infra benchmark --workload gpu-matmul --repetitions 1 --warmup 0`. This launches a 1024² matmul and synchronizes before exit. Whole-process time includes imports, allocation and startup. It does not measure peak FLOPS.

[Sampling](../../src/pml/infra/profiler.py) queries NVIDIA device utilization, temperature, memory and power where present. Energy is a trapezoidal **estimate** over consecutive valid samples only; check the observation span. Utilization is not GB/s: bandwidth stays UNAVAILABLE. Physical GPU validation for this release: **NOT_RUN**.
