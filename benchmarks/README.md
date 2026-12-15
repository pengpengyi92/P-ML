# First lab run · 2026-12-15

[Source 89096ae](https://github.com/pengpengyi92/P-ML/commit/89096aecda85637360370f844d74a7f6cabe6141) · [Frozen commands](workloads/) · [Protocol](protocols/)

**Question.** Can the same seeded prompts survive a change in worker count while preserving token accounting, failure denominators and hardware provenance? A time delta on a synthetic service does not establish a serving speedup.

| Run | Evidence | Attempts | Observations | Records |
| --- | --- | ---: | --- | --- |
| CPU matmul | MEASURED | 5/5 | Median 296.59 ms; range 290.38–323.50 ms | [JSON](results/infra/cpu.json) · [CSV](results/infra/cpu.csv) · [Report](results/infra/cpu.md) |
| Mock, c=1 | SIMULATED | 16/16 | P50 0.0352 ms; P95 0.1519 ms | [JSON](results/inference/c1.json) · [CSV](results/inference/c1.csv) |
| Mock, c=4 | SIMULATED | 16/16 | P50 0.3321 ms; P95 0.9413 ms | [JSON](results/inference/c4.json) · [CSV](results/inference/c4.csv) |

Both windows logged 21,588 synthetic input and 428 output tokens. All scored requests met the 1 ms mock deadline. [Compare all seven figures](reports/mock.md). At n=16, nearest-rank P95 and P99 both select the maximum. Each window lasted under 5 ms: shorter than one 10 ms sampling period. Do not rank engines or infer sustained load from these observations.

Host: i7-13700KF, Python 3.11.3, psutil 7.2.2, CPU-only probe policy. The OS label is what Python reported. Root process RSS may represent a launcher on Windows. No GPU, real model, cloud service or competition submission was run.
