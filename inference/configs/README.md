# A controlled comparison

Choose one of short, long-short, long-context, repeated-prefix and mixed. Freeze model, seed, warmup count, request count, deadline and timeout. Change just concurrency. Defaults: eight scored requests, one serial warmup, one worker, seed 42, unpaced, timeout 30 s, SLO 1000 ms.

With a positive `--rate` in requests per second, latency starts at scheduled arrival and includes client queueing. Zero rate keeps available workers busy and measures from dispatch. The per-generation timeout begins at dispatch; it does not bound an entire run or OS name resolution. See the [reference sweep](../../benchmarks/workloads/).
