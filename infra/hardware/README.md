# Inventory before a claim

Record CPU model, architecture, physical and logical cores, total and available RAM and Python version with [discovery](../../src/pml/infra/discovery.py). Installed framework versions come from package metadata. They do not show that any kernel ran. Separate the device driver, framework build and application revision.

Visible NVIDIA devices can expose index, model, VRAM capacity and driver. A disabled or failed probe cannot establish how many GPUs physically exist. Other vendors are [study targets](../../research/hardware/), not tested telemetry backends.
