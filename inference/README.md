# P-ML Inference

![From prompt to goodput](../docs/figures/inference.svg)

Run the [offline exercise](examples/) first. The mock measures the local harness on **synthetic** traffic. It has no trained model. The [HTTP contract](adapters/) is tested against loopback fixtures, not a hosting compatibility promise.

```sh
pml inference benchmark --backend mock --workload mixed --output runs/mock/one.json
pml inference report --input runs/mock/one.json --output runs/review.md
pml inference compare --input runs/mock --output runs/summary.md
```

A comparison consumes distinct inference receipts, not arbitrary JSON. Keep one evidence class per directory. Compare only controlled changes. All reports use the same [run envelope](../docs/architecture/) and [method](../benchmarks/protocols/).

[Workload settings](configs/) · [Runner](../src/pml/inference/runner.py) · [Metrics](../src/pml/inference/metrics.py)
