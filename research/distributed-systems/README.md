# Scale-out · UNMEASURED

Freeze total work and compare a single worker to N workers. Estimate efficiency as T₁ / (N × Tₙ), retaining startup and synchronization. Repeat with a fixed amount per worker for weak scaling. Collect the slowest rank and communication fraction, not just average utilization. A [client trace](../../infra/distributed/) alone cannot attribute a bottleneck.
