# P-ML Infra

![A process and the observers outside it](../docs/figures/infra.svg)

Start with `pml infra inspect`. Set `PML_CPU_ONLY=1` in the shell to skip accelerator probes. A missing counter means **UNAVAILABLE**, not zero. Only the explicitly requested process runs. No datasets, frameworks or models are fetched.

```sh
pml infra benchmark --workload cpu-matmul --warmup 1 --repetitions 5 --output runs/cpu.json
pml infra profile --interval 0.05 --timeout 10 --output runs/job.json -- python examples/workload.py
pml infra report --input runs/cpu.json --output runs/cpu-review.md
```

The first command starts fresh processes. Profile runs once without a warmup by default. Use only trusted argv: this is **not** a sandbox. Child stdin, stdout and stderr are discarded. Failure categories and exit codes are recorded. The command hash identifies a recipe but does not archive code or arguments; retain your own reviewed reproduction instructions.

| Instrument | What to read |
| --- | --- |
| [Hardware](hardware/) · [Host](host-systems/) | Inventory, permission limits and software versions |
| [Profiler](profiler/) · [Memory](memory/) | Root PID vs system counters, sampling caveats |
| [GPU](gpu/) | Optional probe and compute exercise |
| [Scheduler](scheduler/) · [Distributed](distributed/) | Research protocols, not a cluster runtime |
| [Training](training/) · [Agent runtime](agent-runtime/) | Proposed experiments and controls, not training features |

[Implementation](../src/pml/infra/) · [Fixed workloads](../benchmarks/workloads/) · [Protocol](../benchmarks/protocols/)
