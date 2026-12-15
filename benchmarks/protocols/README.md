# What the numbers mean

1. Freeze code revision, seed, workload, warmup, concurrency, arrival policy, sampling interval and timeout. Keep failures. Use multiple independent windows before comparing systems.
2. Infra: monotonic spawn-to-exit duration per invocation, including imports, with median across successful non-warmups. Read timeout/failure counts beside it. Sampling begins after launch. RSS and device peaks are lower bounds on peaks during sampled execution, not exact allocation maxima.
3. Inference: the scored window starts before scheduling and ends when all requests finish. Warmups and preflight are excluded from request metrics but included in client resource sampling. Nearest-rank P50, P95 and P99 use successes; success, timeout and other error rates use all scored attempts. See [pacing](../../inference/configs/).
4. Throughput = successes / window seconds. Goodput = successes at or below the end-to-end deadline / the same seconds. Output tokens/s requires complete usage on successes. A mock token is one whitespace-separated input item or one synthetic output ID; it is **not** a model tokenizer.
5. TTFT ends at first nonempty content arrival. TPOT = first-to-last content span / (reported output tokens − 1), requiring multiple content chunks and at least two tokens. Chunking can bias this proxy. Buffered responses lack streaming times. Means use available observations only; check coverage counts. Missing data is never a zero.
6. No price is inferred. No remote GPU attribution. Read [sampling boundaries](../../infra/profiler/) and [hardware controls](../../infra/hardware/). See [results](../README.md).

**Evidence vocabulary:** MEASURED = observed locally; SIMULATED = synthetic service, even if the clock is real; ESTIMATED = derived quantity such as integrated power; NOT_RUN = no execution; UNAVAILABLE = unknown field. Planned comparisons remain UNMEASURED.
