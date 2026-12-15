# Measurement overhead · UNMEASURED

Run the same child in random order at 10 ms and 100 ms sampling, with a no-sampling monotonic timer as baseline. Use at least 30 matched trials. Report paired time deltas, missed short-lived allocations and sampler cost. A faster median does not validate a profiler that missed the spike. [Instrumentation](../../infra/profiler/).
