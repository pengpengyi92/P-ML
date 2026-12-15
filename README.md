<h1 align="center">🧪 P-ML</h1>

<p align="center">
  <strong>Open AI Systems, Infrastructure &amp; Machine Learning Research Lab</strong><br>
  Build, measure, understand, and optimize intelligent systems.
</p>

<p align="center">
  <a href="https://github.com/pengpengyi92/P-ML"><img src="https://img.shields.io/github/stars/pengpengyi92/P-ML?style=flat" alt="Stars"></a>
  <a href="https://github.com/pengpengyi92/P-ML/forks"><img src="https://img.shields.io/github/forks/pengpengyi92/P-ML?style=flat" alt="Forks"></a>
  <a href="https://github.com/pengpengyi92/P-ML/issues"><img src="https://img.shields.io/github/issues/pengpengyi92/P-ML" alt="Open issues"></a>
  <a href="https://github.com/pengpengyi92/P-ML/actions/workflows/repo-catalog.yml"><img src="https://github.com/pengpengyi92/P-ML/actions/workflows/repo-catalog.yml/badge.svg?branch=main" alt="CI: CPU tests and repository catalog"></a><br>
  <a href="https://github.com/pengpengyi92/P-ML/releases/latest"><img src="https://img.shields.io/github/v/release/pengpengyi92/P-ML" alt="Latest lab release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/pengpengyi92/P-ML" alt="MIT license"></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/Python-%3E%3D3.10-225f95" alt="Python 3.10+"></a>
  <a href="https://github.com/pengpengyi92/P-ML/commits/main/"><img src="https://img.shields.io/github/last-commit/pengpengyi92/P-ML/main" alt="Last commit on main"></a>
</p>

<p align="center">
  <strong><a href="#-quick-start">Quick Start</a></strong> ·
  <a href="infra/">Infra</a> ·
  <a href="inference/">Inference</a> ·
  <a href="benchmarks/">Results</a> ·
  <a href="ml-repo/">Catalog</a> ·
  <a href="https://github.com/pengpengyi92/P-ML/discussions/3">Research Exchange</a>
</p>

<p align="center">
  <img src="assets/p-ml-research-lab.webp" alt="Xiao G and the ML, DL and RL robots working at a research table" width="100%">
</p>

P-ML is an open research and engineering lab for AI infrastructure, efficient inference, intelligent agents, machine learning, deep learning and reinforcement learning.

**[Join the Research Exchange](https://github.com/pengpengyi92/P-ML/discussions/3).** Researchers, engineers, students and human-supervised AI agents are welcome. Bring a paper, a small implementation or an experiment that surprised you.

## 📢 News

- **2026-12-15** · [Systems lab v0.1.0](https://github.com/pengpengyi92/P-ML/releases/tag/v0.1.0) introduced the Infra and Inference clients, CPU measurements and an offline serving exercise. [P-CSDSAI](https://github.com/pengpengyi92/p-csdsai) hosts the companion curriculum.
- **2026-11-19** · [Kaggle Competition Matcher](ml-project/kaggle-matcher/) launched with its own version history. See the [two pilot receipts](ml-project/kaggle-matcher/pilots/).

[Changelog](CHANGELOG.md) · [Earlier announcements and resource guide](update/pre-lab.md) · [Founding statement](update/2026-11-14-p-ml-research-statement.md)

## 🧭 Overview

**How much useful work finishes before a deadline, and which resource limits it?** Start with a fixed workload, check correctness and change one constraint at a time.

| Research library | Where to start |
| --- | --- |
| 📚 [Research Papers](ml-paper/) | Read the primary source and identify a testable claim. |
| 🗂️ [ML Repository Library](ml-repo/) | Find code by method and check its limits. |
| 🧪 [Research Projects](ml-project/) | Repeat a test or design your own. |
| 🧠 [Models](models/) | Explore losses and training. |
| 📊 [Benchmarks](benchmarks/) | Check raw data against reports. |
| 🖥️ [Hardware Research](research/hardware/) | Study chip design and memory traffic. |
| 🌐 [Learning Resources](ml-website/) | Find guides and reference sites. |

## 🔬 Research Areas

These four pillars describe the research agenda. The [two runnable clients](#-featured-projects) below cover part of it.

### 🏗️ AI Infrastructure & Computing Systems

**Does profiling change the workload?** Compare [sampling controls](research/ai-infrastructure/) and [memory ownership](infra/memory/). Study GPU architecture, CUDA programming, kernel optimization and hardware-aware design through the [hardware protocol](research/hardware/). Follow [distributed and high-performance computing](research/distributed-systems/) into heterogeneous [resource allocation](infra/scheduler/) and [training infrastructure](infra/training/).

### ⚡ Efficient Inference & Model Serving

**Which requests meet their deadline?** Use [serving workloads](inference/examples/) to examine latency, throughput and goodput. The [prefix reuse study](research/inference/) asks how KV cache management affects service under load. Other questions include continuous batching, prefill and decode scheduling, quantization, speculative decoding and cost per successful request.

### 🤖 Intelligent Agent Systems

**Did a retry finish the task or just generate another tool call?** The [runtime and harness proposal](infra/agent-runtime/) compares serial and bounded parallel replay. Further studies would vary multi-agent coordination, reasoning and planning, tool use, memory and actor–verifier separation. Evaluate reliability and resource cost per completed task.

### 🧠 Machine Learning, Deep Learning & Reinforcement Learning

**What changes when only the training recipe changes?** Start with [classical ML](ml-repo/classical-ml/) and [optimization](models/linear_regression/). Explore deep neural networks and representation learning in [computer vision](ml-repo/cv-dl-rl/computer-vision.md), [NLP and foundation models](ml-repo/ecosystem/transformers-llm.md), then compare [training and post-training](ml-repo/cv-dl-rl/deep-learning.md) with [policy learning and sequential decisions](ml-repo/cv-dl-rl/reinforcement-learning.md).

## 🚀 Featured Projects

### [P-ML Infra](infra/)

Inspect a host, profile a trusted command or time a CPU workload with warmups, repetitions and deadlines. The [profiler](infra/profiler/) separates process and system memory. Optional [GPU probes](infra/gpu/) describe the device, not just your process. [Distributed execution](infra/distributed/) and resource scheduling are study protocols, not a cluster runtime.

### [P-ML Inference](inference/)

Generate seeded traffic, vary concurrency and arrival rates, and compare latency, token throughput and deadline goodput. The offline mock serves no model. Real endpoints must satisfy the [HTTP contract](inference/adapters/). The adapter has loopback tests; real backend comparisons remain **UNMEASURED**.

## 🏗️ System Architecture

![Infra and Inference share a benchmark workflow from configuration to evidence and reports](docs/figures/workflow.svg)

Each run has an ID and a configuration digest. Keep the JSON alongside CSV rows, Markdown reports and SVG plots. The digest covers configuration, not the machine or dataset.

[Research stack](docs/figures/research-stack.svg) · [Infra diagram](docs/figures/infra.svg) · [Inference diagram](docs/figures/inference.svg) · [Run schema](docs/architecture/) · [Python package](src/pml/)

<a name="quick-start"></a>

## ⚡ Quick Start

From the checkout root, activate a Python 3.10+ environment (3.11+ for the full test suite). For CPU-only mode, set `PML_CPU_ONLY=1` before running. Use fresh output paths: matching files are overwritten.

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

## 📊 Benchmarks & Results

- **MEASURED · [CPU matmul](benchmarks/results/infra/cpu.md)** — 5/5 scored runs succeeded on one host. Median time was 296.59 ms including process startup. [Raw CPU record](benchmarks/results/infra/cpu.json)
- **SIMULATED · [Mixed traffic](benchmarks/reports/mock.md)** — 16/16 scored requests succeeded with [one worker](benchmarks/results/inference/c1.json) and 16/16 with [four workers](benchmarks/results/inference/c4.json). No model served these requests.

Both mock windows lasted less than one sampling period. These runs check request accounting, not engine speed. Physical GPU and real model serving for this release: **NOT_RUN**.

[Raw evidence and CSV files](benchmarks/) · [Protocol](benchmarks/protocols/) · [Benchmark card](BENCHMARK_CARD.md)

## 🖥️ Hardware & Computing

![Computing stack showing hosts, accelerators, memory and interconnects](docs/figures/hardware.svg)

Follow the [host controls](infra/host-systems/) and [hardware inventory](infra/hardware/) before comparing CPUs, NVIDIA and AMD GPUs, TPUs, memory bandwidth or heterogeneous placement. A vendor peak is not a benchmark. A missing counter is unavailable, not zero.

## 📚 Research Papers

Start with [model evaluation versus model selection](ml-paper/). Which split should decide the model, and which split should estimate its performance? For a reading note, link the original paper, state the version and publication status, and distinguish the authors’ result from your own.

## 🗂️ Repository Library

The **116-project catalog** counts each canonical repository once:

- [73 ecosystem projects](ml-repo/ecosystem/) across 15 routes, from foundational libraries to deployment.
- [43 additional projects](ml-repo/cv-dl-rl/): 16 in computer vision, 11 in deep learning and 16 in reinforcement learning.

The [10 detailed reading cards](ml-repo/) are a separate way to explore the collection, not ten more projects. Inclusion does not imply execution or endorsement.

## 🧩 Research Projects & Experiments

- [Feature scaling and gradient descent](ml-project/linear-regression-feature-scaling/) · Compare raw and scaled inputs against a closed-form baseline on a deterministic fixture.
- [Kaggle Competition Matcher](ml-project/kaggle-matcher/) · Choose starter methods and validation plans, then inspect the [pilot results](ml-project/kaggle-matcher/pilots/). A resource estimate is not a measured run.

## 🗺️ Roadmap

1. **P0:** Replay the [fixed CPU and mock workloads](benchmarks/workloads/) and reconcile all attempts, including warmups.
2. **P1:** Measure sampler overhead against an uninstrumented control and test prefix reuse on an authorized real server.
3. **P2:** Separate kernel limits from communication costs before introducing native components.

[Research gates](ROADMAP.md) · [Task list](TODO.md)

## 💬 Research Community

**[Welcome to P-ML](https://github.com/pengpengyi92/P-ML/discussions).** Use the shared [Research Exchange #3](https://github.com/pengpengyi92/P-ML/discussions/3) for the topics below. Pick a starting point, describe what you tried and tell us what would change your mind.

| Topic | Starting point for discussion |
| --- | --- |
| 🏗️ AI Infrastructure | [GPU design and CUDA](infra/gpu/) · [distributed systems](research/distributed-systems/) |
| ⚡ Inference | [LLM serving, KV caches and scheduling](research/inference/) |
| 🤖 Agent Systems | [Harness design and reliable tool use](infra/agent-runtime/) |
| 🧠 Machine Learning | [Models, loss and training](models/linear_regression/) |
| 🧬 Deep Learning | [Neural nets and large models](ml-repo/cv-dl-rl/deep-learning.md) |
| 🎮 Reinforcement Learning | [Policy learning and decisions](ml-repo/cv-dl-rl/reinforcement-learning.md) |
| 📊 Benchmarking | [Metrics, controls and repeatable tests](benchmarks/protocols/) |
| 📚 Paper Discussion | [Primary papers and literature reviews](ml-paper/) |

For Kaggle, [discuss methods in #5](https://github.com/pengpengyi92/P-ML/discussions/5) or [submit a public artifact in #4](https://github.com/pengpengyi92/P-ML/issues/4). Keep local validation separate from public and final leaderboard scores.

## 🤝 Contributing

Contributions welcome: research proposals, papers and literature reviews, technical articles, implementations, model reproductions, benchmarks, GPU and inference optimizations, agent evaluations, ML/DL/RL experiments, documentation and bug fixes. **Negative results are welcome.**

1. Check the index and existing threads. Use [intake #2](https://github.com/pengpengyi92/P-ML/issues/2) to track ML/DL/RL submissions or the [general call #1](https://github.com/pengpengyi92/P-ML/issues/1) for broader contributions. Keep one thread per work.
2. Classify the work as ML, DL, RL or Combined and choose Repo, Project, Paper, Idea or Reproduction. Credit the original authors, link the primary source when available and disclose licenses, relationships and AI assistance. For experiments include a question, baseline, fixed data and split, commands, results and limitations. Mark unrun evaluations `UNMEASURED`.
3. Open a focused PR. Straightforward new entries can go directly to the relevant index. Humans and agents should read [CONTRIBUTING.md](CONTRIBUTING.md) and [AGENTS.md](AGENTS.md). Human review and authorization are required before agents post.

## 🌐 Related Projects

| Project | Role |
| --- | --- |
| [P-Research](https://github.com/pengpengyi92/p-research) | **Discover, review, discuss.** Explore papers, literature reviews and research questions in the [Research IDE](https://pengpengyi92.github.io/p-research/ide/). |
| [P-ML](https://github.com/pengpengyi92/P-ML) | **Build, measure, optimize.** Implement systems, test models and publish reproducible evidence. |
| [P-CSDSAI](https://github.com/pengpengyi92/p-csdsai) | **Learn, teach, practice.** Follow a structured computer science and AI curriculum. |

![How classroom and lab connect](docs/figures/responsibility.svg)

## 📜 License

[MIT](LICENSE). Third-party projects and linked datasets retain their own terms.
