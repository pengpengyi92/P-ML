"""Concurrent-safe adapters for synthetic tokens and an explicit HTTP endpoint."""

import hashlib
import http.client
import json
import re
import socket
import threading
import time
from contextlib import contextmanager, suppress
from dataclasses import dataclass
from typing import Protocol
from urllib.parse import urlsplit

from .metrics import UNAVAILABLE
from .workloads import Prompt


@dataclass(frozen=True)
class Observation:
    # Monotonic seconds on the client clock, not server timestamps.
    first: float | None
    last: float | None
    input_tokens: int | str
    output_tokens: int | str
    protocol: str


class Adapter(Protocol):
    version: str

    def generate(self, prompt: Prompt, timeout: float) -> Observation:
        """Return observations only. Never export model text or prompts."""
        ...


class MockAdapter:
    """A synthetic whitespace tokenizer and deterministic byte-token generator."""

    version = "mock-v1"

    def generate(self, prompt: Prompt, timeout: float) -> Observation:
        if prompt.max_tokens < 1:
            raise ValueError("expected a positive generation budget")
        words = prompt.text.split()
        ids = hashlib.shake_128(prompt.text.encode()).digest(prompt.max_tokens)
        count = 2 + ids[0] % (len(ids) - 1) if len(ids) > 1 else 1
        # Exercise the streaming measurement path without artificial delays.
        first = time.perf_counter()
        last = None
        for _ in ids[1:count]:
            last = time.perf_counter()
        return Observation(first, last, len(words), count, "mock")


class ContractError(ValueError):
    """Messages in this class are restricted to fixed, non-sensitive labels."""


def _object(value):
    if not isinstance(value, dict) or value.get("error") is not None:
        raise ContractError("invalid_object")
    return value


def _usage(data):
    usage = data.get("usage")
    if usage is None:
        return UNAVAILABLE, UNAVAILABLE
    counts = []
    for key in ("prompt_tokens", "completion_tokens"):
        count = _object(usage).get(key)
        if count is not None and (type(count) is not int or not 0 <= count <= 2**31):
            raise ContractError("invalid_usage")
        counts.append(UNAVAILABLE if count is None else count)
    return tuple(counts)


def _choice(data, field):
    choices = data.get("choices")
    if not isinstance(choices, list) or len(choices) != 1:
        raise ContractError("expected_one_choice")
    choice = _object(choices[0])
    if choice.get("finish_reason") in ("error", "content_filter"):
        raise ContractError("generation_failed")
    content = _object(choice.get(field)).get("content")
    if content is not None and not isinstance(content, str):
        raise ContractError("invalid_content")
    return content


_LIMIT = 2 * 1024 * 1024


def _json(response):
    if response.headers.get_content_type() != "application/json":
        raise ContractError("expected_json")
    body = response.read(_LIMIT + 1)
    if len(body) > _LIMIT or response.length:
        raise ContractError("invalid_response_length")
    return _object(json.loads(body))


def _stream(response):
    """OpenAI single-line SSE. Ignore role, keepalive and empty finish deltas."""
    first = last = None
    counts = UNAVAILABLE, UNAVAILABLE
    remaining = _LIMIT
    while True:
        line = response.readline(remaining + 1)
        arrived = time.perf_counter()
        remaining -= len(line)
        if not line or remaining < 0:
            raise ContractError("oversized_or_incomplete_stream")
        if not line.strip() or line.startswith(b":"):
            continue
        if not line.startswith(b"data:"):
            raise ContractError("invalid_sse")
        payload = line[5:].strip()
        if payload == b"[DONE]":
            if first is None:
                raise ContractError("no_content")
            return Observation(first, last, *counts, "sse")
        data = _object(json.loads(payload))
        if data.get("usage") is not None:
            counts = _usage(data)
            if data.get("choices") == []:
                continue
        if _choice(data, "delta"):
            if first is None:
                first = arrived
            else:
                last = arrived


def _interrupt(sock):
    # A socket inactivity timeout alone cannot stop a slow stream of heartbeats.
    with suppress(OSError):
        sock.shutdown(socket.SHUT_RDWR)


class OpenAIAdapter:
    """Unauthenticated chat-completions contract; no redirects, retries or proxies."""

    version_path = None

    def __init__(self, base_url: str, model: str, timeout: float):
        if not isinstance(base_url, str) or not isinstance(model, str) or not model.strip():
            raise ValueError("HTTP benchmarks require a base URL and model")
        try:
            url = urlsplit(base_url)
            port = url.port
        except ValueError:
            # urllib's exception may contain the supplied URL or a credential.
            raise ValueError("invalid HTTP endpoint") from None
        if (
            url.scheme not in ("http", "https") or not url.hostname or port == 0
            or url.username is not None or url.query or url.fragment
            or not url.path.rstrip("/").endswith("/v1")
            or not base_url.isprintable() or any(c.isspace() for c in base_url)
        ):
            raise ValueError("use a credential-free HTTP(S) endpoint ending in /v1")
        self.url = url
        self.root = url.path.rstrip("/")[:-3]
        self.model = model
        self.version = UNAVAILABLE
        self.scheduler_limits = {}
        try:
            with self._request("/v1/models", timeout) as response:
                models = _json(response).get("data")
            if not isinstance(models, list) or not any(
                isinstance(item, dict) and item.get("id") == model for item in models
            ):
                raise ContractError("model_not_advertised")
            if self.version_path:
                with self._request(self.version_path, timeout) as response:
                    info = _json(response)
                version = info.get("version")
                if not isinstance(version, str) or not re.fullmatch(
                    r"v?\d+\.\d+\.\d+[a-zA-Z0-9.+_-]{0,64}", version
                ):
                    raise ContractError("invalid_engine_version")
                self.version = version
                # Expose only numeric scheduling ceilings, never raw server options.
                for field in ("max_running_requests", "max_prefill_tokens", "max_num_seqs"):
                    limit = info.get(field)
                    if type(limit) is int and limit > 0:
                        self.scheduler_limits[field] = limit
        except ContractError:
            raise
        except (OSError, http.client.HTTPException, ValueError, RecursionError):
            raise ValueError("model or version preflight failed") from None

    @contextmanager
    def _request(self, path, timeout, body=None):
        factory = http.client.HTTPSConnection if self.url.scheme == "https" else http.client.HTTPConnection
        conn = factory(self.url.hostname, self.url.port, timeout=timeout)
        deadline = time.perf_counter() + timeout
        try:
            conn.connect()
            timer = threading.Timer(max(0, deadline - time.perf_counter()), _interrupt, (conn.sock,))
            timer.daemon = True
            timer.start()
            try:
                conn.request("GET" if body is None else "POST", self.root + path,
                             body=body, headers={"Content-Type": "application/json"})
                with conn.getresponse() as response:
                    if response.status != 200:
                        raise ContractError(f"http_{response.status}")
                    yield response
            finally:
                timer.cancel()
                if time.perf_counter() >= deadline:
                    raise TimeoutError
        finally:
            conn.close()

    def generate(self, prompt: Prompt, timeout: float) -> Observation:
        body = json.dumps({
            "model": self.model,
            "messages": [{"role": "user", "content": prompt.text}],
            "max_tokens": prompt.max_tokens,
            "temperature": 0,
            "stream": True,
            "stream_options": {"include_usage": True},
        }).encode()
        with self._request("/v1/chat/completions", timeout, body) as response:
            if response.headers.get_content_type() == "text/event-stream":
                return _stream(response)
            data = _json(response)
            if not _choice(data, "message"):
                raise ContractError("no_content")
            return Observation(None, None, *_usage(data), "json")


class VLLMAdapter(OpenAIAdapter):
    version_path = "/version"


class SGLangAdapter(OpenAIAdapter):
    version_path = "/server_info"


HTTP_ADAPTERS = {"openai": OpenAIAdapter, "vllm": VLLMAdapter, "sglang": SGLangAdapter}
