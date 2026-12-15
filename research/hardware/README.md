# Compute is a research variable

![Hardware and software computing stack](../../docs/figures/hardware.svg)

**Question:** for a fixed matrix shape and precision, is throughput bounded by arithmetic or movement? Compare a CPU baseline with an explicitly authorized accelerator. Keep three columns separate: published peaks with source and date, an analytical bound, and measurements with uncertainty.

- Record CPU cache and core topology or GPU execution units and memory hierarchy. Tag vendor and SKU (NVIDIA, AMD, TPU or specialized accelerator); a study target does not imply backend support.
- Estimate a ceiling as min(peak FLOP/s, bytes/s × FLOP/byte). State whether bytes cross RAM, HBM, PCIe or NVLink. Do not mix device bandwidth with host transfer rates. Separate VRAM capacity from bandwidth.
- Compare CUDA and Triton kernels only with a numerical oracle, the same layout, precision, shape and data, synchronization, compilation policy and clock controls. Report device time separately from end-to-end time.
- Record utilization, useful work per joule, measured power span and any explicit cost basis. Heterogeneous scheduling should be compared at fixed quality and load, not advertised FLOPS.

Status: UNMEASURED. [Instrumentation](../../infra/) · [Experiment protocol](../../benchmarks/protocols/).
