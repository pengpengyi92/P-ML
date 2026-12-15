# P-ML | Benchmark report

Each row is a separate run, not an estimate of production capacity. Compare like workloads, machines, version pins and deadlines only. SIMULATED means local mock traffic, never measured model speed.

## R1 · inference · SIMULATED

Run: 22ef99f37fea4307ba8b11f8e9ce08c0 · 2026-12-15T14:47:05.838930+00:00

| Metric | Value |
| :-- | --: |
| elapsed_s | 0.0025122 |
| requests_per_s | 6368.9 |
| goodput_per_s | 6368.9 |
| success_rate | 1 |
| error_rate | 0 |
| timeout_rate | 0 |
| p50_ms | 0.0352 |
| p95_ms | 0.1519 |
| p99_ms | 0.1519 |
| ttft_count | 16 |
| ttft_ms | 0.041112 |
| tpot_count | 16 |
| tpot_ms | 0.00012909 |
| input_tokens | 21588 |
| output_tokens | 428 |
| tokens_per_s | 1.7037e+05 |

### Conditions and observations

~~~json
{
  "config": {
    "backend": "mock",
    "model": "mock",
    "workload": "mixed",
    "requests": 16,
    "concurrency": 1,
    "rate": 0,
    "seed": 42,
    "timeout": 30,
    "warmup": 2,
    "slo_ms": 1.0,
    "interval": 0.01,
    "repetitions": 1
  },
  "software": {
    "pml": "0.1.0",
    "psutil": "7.2.2",
    "commit": "89096aecda85637360370f844d74a7f6cabe6141",
    "source_dirty": false
  },
  "hardware": {
    "os": "Windows 10",
    "cpu_model": "13th Gen Intel(R) Core(TM) i7-13700KF",
    "architecture": "AMD64",
    "physical_cores": 16,
    "logical_cores": 24,
    "ram_bytes": 34138894336,
    "available_ram_bytes": 7223844864,
    "gpu_count": "UNAVAILABLE",
    "gpus": "UNAVAILABLE",
    "backends": [
      "cpu"
    ],
    "backend_scope": "Discovery and resource telemetry, not kernel execution",
    "gpu_probe": "NOT_RUN",
    "gpu_scope": "NVIDIA inventory only; accelerator runtime capability NOT_RUN",
    "python": "3.11.3",
    "frameworks": {
      "psutil": "7.2.2",
      "torch": "UNAVAILABLE",
      "tensorflow": "UNAVAILABLE",
      "jax": "UNAVAILABLE",
      "vllm": "UNAVAILABLE",
      "sglang": "UNAVAILABLE",
      "numpy": "UNAVAILABLE"
    }
  },
  "backend_version": "mock-v1",
  "capabilities": {
    "model_list_checked": false,
    "scheduler_limits": "UNAVAILABLE",
    "observed_protocols": [
      "mock"
    ],
    "usage_complete": true
  },
  "batch_size": "UNAVAILABLE",
  "resources": {
    "elapsed_s": 0.003569599997717887,
    "interval_s": 0.01,
    "samples": 1,
    "process_cpu_pct": "UNAVAILABLE",
    "system_cpu_pct": "UNAVAILABLE",
    "rss_bytes": 27533312,
    "peak_rss_bytes": 27533312,
    "peak_ram_bytes": 26918105088,
    "gpus": "UNAVAILABLE",
    "scope": "Sampled root process RSS and CPU; host RAM = total - available; device-wide GPU; energy ESTIMATED only over sampled spans."
  },
  "method": {
    "wall": "Monotonic seconds; separate warmups excluded from scored rows.",
    "resources": "Sampled RSS (root process), system RAM and device-wide GPU signals; short peaks may be missed.",
    "energy": "ESTIMATED over sampled power span only. UNAVAILABLE is never zero.",
    "scope": "Client resources include discovery of serving capabilities and warmup, NOT remote server attribution.",
    "limitations": "Synthetic tokens and local mock timing; not model performance."
  },
  "failures_including_warmups": {}
}
~~~

## R2 · inference · SIMULATED

Run: a7c6a05ef6a84f2290e052614577689b · 2026-12-15T14:47:10.777797+00:00

| Metric | Value |
| :-- | --: |
| elapsed_s | 0.0042827 |
| requests_per_s | 3736 |
| goodput_per_s | 3736 |
| success_rate | 1 |
| error_rate | 0 |
| timeout_rate | 0 |
| p50_ms | 0.3321 |
| p95_ms | 0.9413 |
| p99_ms | 0.9413 |
| ttft_count | 16 |
| ttft_ms | 0.34759 |
| tpot_count | 16 |
| tpot_ms | 0.00019969 |
| input_tokens | 21588 |
| output_tokens | 428 |
| tokens_per_s | 99937 |

### Conditions and observations

~~~json
{
  "config": {
    "backend": "mock",
    "model": "mock",
    "workload": "mixed",
    "requests": 16,
    "concurrency": 4,
    "rate": 0,
    "seed": 42,
    "timeout": 30,
    "warmup": 2,
    "slo_ms": 1.0,
    "interval": 0.01,
    "repetitions": 1
  },
  "software": {
    "pml": "0.1.0",
    "psutil": "7.2.2",
    "commit": "89096aecda85637360370f844d74a7f6cabe6141",
    "source_dirty": false
  },
  "hardware": {
    "os": "Windows 10",
    "cpu_model": "13th Gen Intel(R) Core(TM) i7-13700KF",
    "architecture": "AMD64",
    "physical_cores": 16,
    "logical_cores": 24,
    "ram_bytes": 34138894336,
    "available_ram_bytes": 7347879936,
    "gpu_count": "UNAVAILABLE",
    "gpus": "UNAVAILABLE",
    "backends": [
      "cpu"
    ],
    "backend_scope": "Discovery and resource telemetry, not kernel execution",
    "gpu_probe": "NOT_RUN",
    "gpu_scope": "NVIDIA inventory only; accelerator runtime capability NOT_RUN",
    "python": "3.11.3",
    "frameworks": {
      "psutil": "7.2.2",
      "torch": "UNAVAILABLE",
      "tensorflow": "UNAVAILABLE",
      "jax": "UNAVAILABLE",
      "vllm": "UNAVAILABLE",
      "sglang": "UNAVAILABLE",
      "numpy": "UNAVAILABLE"
    }
  },
  "backend_version": "mock-v1",
  "capabilities": {
    "model_list_checked": false,
    "scheduler_limits": "UNAVAILABLE",
    "observed_protocols": [
      "mock"
    ],
    "usage_complete": true
  },
  "batch_size": "UNAVAILABLE",
  "resources": {
    "elapsed_s": 0.006028200004948303,
    "interval_s": 0.01,
    "samples": 1,
    "process_cpu_pct": "UNAVAILABLE",
    "system_cpu_pct": "UNAVAILABLE",
    "rss_bytes": 27492352,
    "peak_rss_bytes": 27492352,
    "peak_ram_bytes": 26801709056,
    "gpus": "UNAVAILABLE",
    "scope": "Sampled root process RSS and CPU; host RAM = total - available; device-wide GPU; energy ESTIMATED only over sampled spans."
  },
  "method": {
    "wall": "Monotonic seconds; separate warmups excluded from scored rows.",
    "resources": "Sampled RSS (root process), system RAM and device-wide GPU signals; short peaks may be missed.",
    "energy": "ESTIMATED over sampled power span only. UNAVAILABLE is never zero.",
    "scope": "Client resources include discovery of serving capabilities and warmup, NOT remote server attribution.",
    "limitations": "Synthetic tokens and local mock timing; not model performance."
  },
  "failures_including_warmups": {}
}
~~~

## Figures

Each plot uses its own scale. R numbers refer to runs above.

![SIMULATED | Successful latency distribution](mock-latency.svg)

![SIMULATED | Throughput by concurrency](mock-throughput.svg)

![SIMULATED | Mean TTFT and TPOT](mock-stream.svg)

![SIMULATED | Errors and timeouts](mock-errors.svg)

![SIMULATED | Throughput vs goodput](mock-qos.svg)

![SIMULATED | Sampled peak RSS and device VRAM](mock-memory.svg)

![SIMULATED | Device-wide GPU utilization](mock-gpu.svg)
