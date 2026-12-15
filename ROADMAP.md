# Research roadmap

| Priority | Hypothesis | Acceptance check |
| --- | --- | --- |
| P0 | The CPU harness can run without a model. | Replay [v0.1.0](benchmarks/) and verify all IDs, warmups and unavailable fields. |
| P1 | Sampling shifts short workloads. | [Matched profiler experiment](research/ai-infrastructure/) with uninstrumented controls. |
| P1 | Prefix sharing helps under load. | [Paired real-server runs](research/inference/) on explicitly authorized hardware with version pins. |
| P2 | Kernel or fabric limits dominate specific shapes. | [Hardware](research/hardware/) and [scale-out](research/distributed-systems/) oracles before adding native components. |

Training, RL and agent experiments need frozen fixtures first. See [backlog](TODO.md).
