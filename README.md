<h1 align="center">P-ML</h1>
<p align="center"><strong>Open AI Systems &amp; Infrastructure Research Lab</strong><br>
Build, measure, and optimize efficient AI systems.</p>

<p align="center">
  <img src="assets/p-ml-research-lab.webp" alt="Xiao G and the ML, DL and RL robots working at a research table" width="100%">
</p>
<p align="center">
  <a href="https://github.com/pengpengyi92/P-ML/stargazers"><img src="https://img.shields.io/github/stars/pengpengyi92/P-ML?style=flat" alt="Stars"></a>
  <a href="https://github.com/pengpengyi92/P-ML/forks"><img src="https://img.shields.io/github/forks/pengpengyi92/P-ML?style=flat" alt="Forks"></a>
  <a href="https://github.com/pengpengyi92/P-ML/issues"><img src="https://img.shields.io/github/issues/pengpengyi92/P-ML" alt="Open issues"></a>
  <a href="https://github.com/pengpengyi92/P-ML/releases/latest"><img src="https://img.shields.io/github/v/release/pengpengyi92/P-ML" alt="Latest lab release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/pengpengyi92/P-ML" alt="MIT license"></a>
  <a href="https://github.com/pengpengyi92/P-ML/actions/workflows/repo-catalog.yml"><img src="https://github.com/pengpengyi92/P-ML/actions/workflows/repo-catalog.yml/badge.svg?branch=main" alt="CPU tests and catalog"></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/Python-%3E%3D3.10-225f95" alt="Python 3.10+"></a>
</p>
<p align="center">
  <a href="#quick-start">Quick start</a> · <a href="infra/">Infra</a> · <a href="inference/">Inference</a> · <a href="benchmarks/">Results</a> · <a href="ml-repo/">Catalog</a> · <a href="https://github.com/pengpengyi92/P-ML/discussions">Discussions</a>
</p>

## News

- **2026-12-15** · P-ML becomes an AI systems and infrastructure lab. The first [Infra and Inference package](CHANGELOG.md) ships with CPU receipts and an offline serving exercise. [P-CSDSAI](https://github.com/pengpengyi92/p-csdsai) is the companion curriculum.
- **2026-11-19** · [Kaggle Competition Matcher](ml-project/kaggle-matcher/) and [two pilot receipts](ml-project/kaggle-matcher/pilots/) remain available with independent versioning.

[Earlier announcements and original resource guide](update/pre-lab.md) · [Founding statement](update/2026-11-14-p-ml-research-statement.md)

## Overview

How much useful work finishes before a deadline, and which resource limits it? P-ML is an open research and engineering lab for hardware-aware computing, efficient inference, distributed execution and reproducible benchmarks. Start with a concrete workload, check correctness, then change one constraint at a time.

## Research areas

| Track | Question | Starting point |
| --- | --- | --- |
| AI infrastructure | Does the sampler perturb the workload? | [Control design](research/ai-infrastructure/) |
| Hardware & computing architecture | Where do bytes move? | [Host and accelerator inventory](infra/hardware/) |
| GPU programming & kernel optimization | Is the bottleneck arithmetic or memory? | [Kernel protocol](research/hardware/) |
| LLM inference & model serving | Which calls meet a deadline? | [Inference](inference/) |
| Distributed computing | Where is the slowest rank? | [Scaling protocol](research/distributed-systems/) |
| Training & post-training infrastructure | How much training is useful work? | [Training plan](infra/training/) |
| Reinforcement learning infrastructure | Where does a rollout wait? | [RL stages](infra/training/) |
| Agent runtime & harness | Do retries help the task succeed? | [Replay controls](infra/agent-runtime/) |
| Memory & resource management | Whose memory did we sample? | [Memory](infra/memory/) · [Scheduling](infra/scheduler/) |
| Benchmarking & performance engineering | Can another reader audit the result? | [Protocol](benchmarks/protocols/) |

## Architecture

![Shared benchmark workflow](docs/figures/workflow.svg)

[Research stack](docs/figures/research-stack.svg) · [Run schema](docs/architecture/) · [Python package](src/pml/)

## P-ML Infra

Inspect the host and time an explicit command with sampling, warmups, repetitions and deadlines. CPU-only installation is the baseline. Optional NVIDIA counters describe the device, not just your process. [Guide and limitations](infra/)

## P-ML Inference

Generate seeded traffic with controlled concurrency and arrival rates. Compare latency, token throughput and deadline goodput. The mock works offline; real endpoints must satisfy the [HTTP contract](inference/adapters/). [Workload examples](inference/examples/)

## Quick start

From this checkout in an activated Python 3.10+ environment:

```sh
python -m pip install -e .
pml infra inspect
pml infra profile -- python examples/workload.py
pml infra benchmark --workload cpu-matmul --output runs/cpu.json
pml infra report --input runs/cpu.json
pml inference benchmark --backend mock --workload mixed --output runs/mock/one.json
pml inference compare --input runs/mock --output runs/comparison.md
```

[Installation and CPU-only mode](docs/guides/) · [Exact reproduction](benchmarks/workloads/)

## Benchmark results

| Receipt | Observation | Scope |
| --- | --- | --- |
| [CPU matmul](benchmarks/results/infra/cpu.md) | 5/5 successful, 296.59 ms median | MEASURED · one host, process startup included |
| [Mixed traffic](benchmarks/reports/mock.md) | 16/16 successful at each of two concurrency levels | SIMULATED · no model served |

See [raw evidence](benchmarks/) and the [benchmark card](BENCHMARK_CARD.md). Real server performance and physical GPU execution for this package are **NOT_RUN**.

## Hardware research

![Computing stack](docs/figures/hardware.svg)

Study CPUs, NVIDIA and AMD GPUs, TPUs, memory bandwidth and heterogeneous placement. A vendor peak is not a benchmark. [Hardware research brief](research/hardware/) · [Host controls](infra/host-systems/)

## Research papers

[Paper notes](ml-paper/) · [Reproductions and original experiments](ml-project/) · [Model foundations](models/) · [Learning sites](ml-website/)

The **116-project catalog** combines [73 ecosystem projects](ml-repo/ecosystem/) and [43 CV, DL and RL projects](ml-repo/cv-dl-rl/). Begin with the [10 detailed reading cards](ml-repo/). Inclusion is not execution or endorsement.

## Roadmap

First measure sampler overhead and test prefix reuse against a real server with controlled inputs. [Research gates](ROADMAP.md) · [Task list](TODO.md)

## Community

[Share ML, DL or RL work](https://github.com/pengpengyi92/P-ML/issues/2) · [Research Exchange](https://github.com/pengpengyi92/P-ML/discussions/3) · [General call](https://github.com/pengpengyi92/P-ML/issues/1)

[Submit a public Kaggle artifact](https://github.com/pengpengyi92/P-ML/issues/4) · [Discuss methods](https://github.com/pengpengyi92/P-ML/discussions/5)

## Contributing

Bring a falsifiable question, code, fixed inputs and limitations. Negative results are welcome. [Contribution guide](CONTRIBUTING.md) · [Agent guidelines](AGENTS.md)

## Related projects

**P-ML** · Build, measure, optimize, research. For structured courses and educational materials visit **[P-CSDSAI](https://github.com/pengpengyi92/p-csdsai)** · Learn, teach, explain, practice.

![How classroom and lab connect](docs/figures/responsibility.svg)

## License

[MIT](LICENSE). Third-party projects and linked datasets retain their own terms.
