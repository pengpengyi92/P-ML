# Serving contract

All real adapters require an explicitly supplied, authorized, credential-free HTTP(S) base ending in /v1 and an advertised model. The client does not follow redirects, inject credentials, use environment proxies or retry failed generations. Only use local test servers you control. No paid endpoint is needed.

| Adapter | Preflight in addition to GET /v1/models | Evidence |
| --- | --- | --- |
| openai | No vendor version assumed | Loopback HTTP |
| vllm | GET /version | Loopback HTTP |
| sglang | GET /server_info | Loopback HTTP |
| mock | No network | Local synthetic |

Engine routes require a parseable version. A version string alone is not a compatibility test. Every real generation requests one chat completion with streaming and usage. The parser checks JSON or single-line SSE, rejects incomplete streams, and records the response style and usage coverage it actually sees. An older server can fail this contract. Scheduler ceilings are not realized batch size.

[Interface and implementation](../../src/pml/inference/adapters.py) · [Contract tests](../../tests/test_inference.py). A new engine must produce observations, not inferred text lengths. Transformers, llama.cpp and TensorRT-LLM are extension ideas only.
