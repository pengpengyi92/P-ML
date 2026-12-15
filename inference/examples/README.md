# Two paths

Start offline: `pml inference benchmark --backend mock --requests 16 --workload mixed --concurrency 4`. Success exercises aggregation; it says nothing about a real model.

Only with a local server you already operate, replace MODEL_ID with an advertised identifier:

```sh
pml inference benchmark --backend vllm --base-url http://localhost:8000/v1 --model MODEL_ID
pml inference benchmark --backend sglang --base-url http://localhost:30000/v1 --model MODEL_ID
pml inference benchmark --backend openai --base-url http://localhost:8000/v1 --model MODEL_ID
```

These are client examples, not server installers. Check the [required routes](../adapters/) before use. The pinned model identifier is written to the receipt: use a public alias when sharing.
