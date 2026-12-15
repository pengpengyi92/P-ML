# One record, two measurement planes

![Shared run workflow](../figures/workflow.svg)

[CLI](../../src/pml/cli.py) → [pml.run/1](../../src/pml/records.py) → [export](../../src/pml/report.py). One `run_id` binds software, hardware and configuration to the observations. The SHA-256 digest covers sorted JSON configuration, not the machine or data file. Record a dataset hash separately. Local editable checkouts include Git revision and source-dirty flag; a wheel outside its checkout reports UNAVAILABLE rather than guessing.

Infra stores invocation rows with resources. Inference stores serial warmups, scored requests, backend observations, actual measurement window and client resources. CSV rows carry the same run ID and config digest; keep the JSON sidecar. A requested output stem also gets Markdown and independent SVG. Use fresh names, as exports replace matching files.

![Research and teaching responsibilities](../figures/responsibility.svg)

[Research stack](../figures/research-stack.svg) · [Infra](../figures/infra.svg) · [Inference](../figures/inference.svg) · [Hardware](../figures/hardware.svg)
