# P-ML 0.1.0 · The first systems lab release

Install from this checkout in a Python 3.10+ virtual environment with `python -m pip install -e .`. Run `pml infra benchmark --workload cpu-matmul` and `pml inference benchmark --backend mock`. Add `--output runs/example.json` for JSON, CSV, Markdown and SVG.

- Infra: inventory, sampled root and host resources, explicit workloads, timeouts and optional NVIDIA counters.
- Inference: five workload mixes, client-side latency, usage, throughput and SLO goodput. Local contracts for OpenAI-compatible chat, vLLM and SGLang.
- Evidence: five successful CPU trials and two synthetic windows. No trained model, GPU execution, server certification or cost estimate. No PyPI publication.
- Limitations: sampled peaks can miss spikes; transport timing depends on chunking. Missing counters remain unavailable. HTTP requires a compatible, credential-free endpoint.

[Full evidence and limitations](https://github.com/pengpengyi92/P-ML/tree/v0.1.0/benchmarks) · [Roadmap](https://github.com/pengpengyi92/P-ML/blob/v0.1.0/ROADMAP.md).
