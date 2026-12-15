# Fixed workloads · 2026-12-15

Install from the [source checkout](../../docs/guides/) and set `PML_CPU_ONLY=1`. Commands below write fresh files under runs/; they never overwrite the published receipts.

```sh
pml infra benchmark --workload cpu-matmul --interval 0.01 --seed 42 --warmup 1 --repetitions 5 --output runs/results/infra/cpu.json
pml inference benchmark --backend mock --workload mixed --seed 42 --requests 16 --warmup 2 --concurrency 1 --interval 0.01 --slo-ms 1 --output runs/results/inference/c1.json
pml inference benchmark --backend mock --workload mixed --seed 42 --requests 16 --warmup 2 --concurrency 4 --interval 0.01 --slo-ms 1 --output runs/results/inference/c4.json
pml inference compare --input runs/results/inference --output runs/reports/mock.md
```

CPU: two seeded 128 × 128 matrices with pure Python multiplication. Mock: [mixed prompt generator](../../src/pml/inference/workloads.py), two serial warmups and 16 scored requests. Short uses a single question; long-short and long-context use 512 or 4096 sampled words; repeated-prefix reuses 256 copies of one phrase. Mixed cycles through all four. Words describe input construction, not vendor token counts.

Historical pilots: use `pml infra profile -- python ml-project/kaggle-matcher/pilots/compare.py` to time the **receipt comparison**, not model training. The [original pilot](../../ml-project/kaggle-matcher/pilots/) needs its own authorized environment and inputs; it is not bundled into this CPU run.
