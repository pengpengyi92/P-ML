"""Profile a Python call in the current interpreter."""

from pml.infra import Profiler

with Profiler(0.01) as profile:
    total = sum(i * i for i in range(1_000_000))

print(total, profile.result)
