# Install from source

Use an activated Python 3.10+ virtual environment. The lab uses psutil; no framework is installed. The older Kaggle Matcher and catalog checks use Python 3.11+. From the checkout root:

```sh
python -m pip install -e .
pml --version
pml infra inspect
pml infra profile -- python examples/workload.py
pml inference benchmark --backend mock --output runs/mock/check.json
pml inference report --input runs/mock/check.json
```

Use `python -m pml` if console scripts are not on PATH. Set `export PML_CPU_ONLY=1` (PowerShell: `$env:PML_CPU_ONLY='1'`) to skip GPU probes. An offline install requires locally cached build requirements and psutil. Benchmarks need no internet after installation.

Exit 0: completed; 1: an attempt failed or timed out, including warmups; 2: invalid input, preflight or reporting failure. Inspect the JSON for details. No automatic paid fallback. See [reproduction commands](../../benchmarks/workloads/) and [CLI source](../../src/pml/cli.py).
