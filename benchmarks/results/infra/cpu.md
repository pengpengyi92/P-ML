# P-ML | Benchmark report

Each row is a separate run, not an estimate of production capacity. Compare like workloads, machines, version pins and deadlines only. SIMULATED means local mock traffic, never measured model speed.

## R1 · infra · MEASURED

Run: 2462852de6bc4616913e575c910b2078 · 2026-12-15T14:46:57.096634+00:00

| Metric | Value |
| :-- | --: |
| successes | 5 |
| attempts | 5 |
| timeouts | 0 |
| failures | 0 |
| median_s | 0.29659 |

### Conditions and observations

~~~json
{
  "config": {
    "warmup": 1,
    "repetitions": 5,
    "timeout": 30,
    "interval": 0.01,
    "seed": 42,
    "workload": "cpu-matmul"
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
    "available_ram_bytes": 7259623424,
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
  "method": {
    "wall": "Monotonic seconds; separate warmups excluded from scored rows.",
    "resources": "Sampled RSS (root process), system RAM and device-wide GPU signals; short peaks may be missed.",
    "energy": "ESTIMATED over sampled power span only. UNAVAILABLE is never zero.",
    "scope": "Child process wall clock includes startup. No process-tree attribution.",
    "limitations": "Local observations; neither costs nor production capacity inferred."
  },
  "runs": [
    {
      "workload_id": "85505d72617ec2ce2927b6fe0705c4802370374207eeaddadabfbbadfa04572e",
      "warmup": true,
      "iteration": 0,
      "status": "ok",
      "exit_code": 0,
      "elapsed_s": 0.3003065000011702,
      "resources": {
        "elapsed_s": 0.29667239999980666,
        "interval_s": 0.01,
        "samples": 19,
        "process_cpu_pct": 5.427777777777778,
        "system_cpu_pct": 19.93888888888889,
        "rss_bytes": 4472832,
        "peak_rss_bytes": 4472832,
        "peak_ram_bytes": 26881933312,
        "gpus": "UNAVAILABLE",
        "scope": "Sampled root process RSS and CPU; host RAM = total - available; device-wide GPU; energy ESTIMATED only over sampled spans."
      },
      "error": null
    },
    {
      "workload_id": "85505d72617ec2ce2927b6fe0705c4802370374207eeaddadabfbbadfa04572e",
      "warmup": false,
      "iteration": 1,
      "status": "ok",
      "exit_code": 0,
      "elapsed_s": 0.3203136000011,
      "resources": {
        "elapsed_s": 0.31759360000432935,
        "interval_s": 0.01,
        "samples": 19,
        "process_cpu_pct": 0.0,
        "system_cpu_pct": 22.533333333333335,
        "rss_bytes": 4460544,
        "peak_rss_bytes": 4460544,
        "peak_ram_bytes": 26924224512,
        "gpus": "UNAVAILABLE",
        "scope": "Sampled root process RSS and CPU; host RAM = total - available; device-wide GPU; energy ESTIMATED only over sampled spans."
      },
      "error": null
    },
    {
      "workload_id": "85505d72617ec2ce2927b6fe0705c4802370374207eeaddadabfbbadfa04572e",
      "warmup": false,
      "iteration": 2,
      "status": "ok",
      "exit_code": 0,
      "elapsed_s": 0.2914583000019775,
      "resources": {
        "elapsed_s": 0.28922590000001946,
        "interval_s": 0.01,
        "samples": 19,
        "process_cpu_pct": 0.0,
        "system_cpu_pct": 23.083333333333332,
        "rss_bytes": 4472832,
        "peak_rss_bytes": 4472832,
        "peak_ram_bytes": 26901204992,
        "gpus": "UNAVAILABLE",
        "scope": "Sampled root process RSS and CPU; host RAM = total - available; device-wide GPU; energy ESTIMATED only over sampled spans."
      },
      "error": null
    },
    {
      "workload_id": "85505d72617ec2ce2927b6fe0705c4802370374207eeaddadabfbbadfa04572e",
      "warmup": false,
      "iteration": 3,
      "status": "ok",
      "exit_code": 0,
      "elapsed_s": 0.2903790000054869,
      "resources": {
        "elapsed_s": 0.28787870000087423,
        "interval_s": 0.01,
        "samples": 19,
        "process_cpu_pct": 0.0,
        "system_cpu_pct": 21.2,
        "rss_bytes": 4476928,
        "peak_rss_bytes": 4476928,
        "peak_ram_bytes": 26932670464,
        "gpus": "UNAVAILABLE",
        "scope": "Sampled root process RSS and CPU; host RAM = total - available; device-wide GPU; energy ESTIMATED only over sampled spans."
      },
      "error": null
    },
    {
      "workload_id": "85505d72617ec2ce2927b6fe0705c4802370374207eeaddadabfbbadfa04572e",
      "warmup": false,
      "iteration": 4,
      "status": "ok",
      "exit_code": 0,
      "elapsed_s": 0.296591600003012,
      "resources": {
        "elapsed_s": 0.2943502999987686,
        "interval_s": 0.01,
        "samples": 19,
        "process_cpu_pct": 2.711111111111111,
        "system_cpu_pct": 18.561111111111117,
        "rss_bytes": 4481024,
        "peak_rss_bytes": 4481024,
        "peak_ram_bytes": 26987094016,
        "gpus": "UNAVAILABLE",
        "scope": "Sampled root process RSS and CPU; host RAM = total - available; device-wide GPU; energy ESTIMATED only over sampled spans."
      },
      "error": null
    },
    {
      "workload_id": "85505d72617ec2ce2927b6fe0705c4802370374207eeaddadabfbbadfa04572e",
      "warmup": false,
      "iteration": 5,
      "status": "ok",
      "exit_code": 0,
      "elapsed_s": 0.3235004000016488,
      "resources": {
        "elapsed_s": 0.32165150000219,
        "interval_s": 0.01,
        "samples": 21,
        "process_cpu_pct": 9.765,
        "system_cpu_pct": 10.16,
        "rss_bytes": 4481024,
        "peak_rss_bytes": 4481024,
        "peak_ram_bytes": 26937393152,
        "gpus": "UNAVAILABLE",
        "scope": "Sampled root process RSS and CPU; host RAM = total - available; device-wide GPU; energy ESTIMATED only over sampled spans."
      },
      "error": null
    }
  ],
  "failures_including_warmups": {}
}
~~~

## Figures

Each plot uses its own scale. R numbers refer to runs above.

![MEASURED | Sampled peak RSS and device VRAM](cpu-memory.svg)

![MEASURED | Device-wide GPU utilization](cpu-gpu.svg)
