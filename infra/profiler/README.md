# Reading a sample

The [profiler](../../src/pml/infra/profiler.py) uses monotonic time. CPU percentages omit the first reading; a multithreaded process may exceed 100%. RSS and VRAM include last and high-water **observations**, not allocator peaks. Requested sampling cadence is not guaranteed. A 10 ms job can end before the second sample.

Process CPU and RSS cover the root PID only. Inference profiles the client during discovery, warmup and traffic. Access `profile.result` after leaving the context; see the [example](../../examples/profile.py).
