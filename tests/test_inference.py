"""No model, credentials or external infrastructure needed."""

import json
import math
import threading
import time
import unittest
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch

from pml.inference import benchmark, summarize
from pml.inference.adapters import Observation
from pml.inference.metrics import UNAVAILABLE
from pml.inference.workloads import prompt_for


class InferenceTests(unittest.TestCase):
    def test_seeded_matrix(self):
        rows = [prompt_for("mixed", 42, i) for i in range(4)]
        self.assertEqual([r.workload for r in rows], ["short", "long-short", "long-context", "repeated-prefix"])
        self.assertGreater(len(rows[2].text), len(rows[1].text))
        self.assertGreater(len(rows[1].text), len(rows[0].text))
        other = prompt_for("repeated-prefix", 20, 5)
        self.assertEqual(rows[3].text[:2000], other.text[:2000])
        self.assertNotEqual(rows[3].text, other.text)
        self.assertEqual(rows[2], prompt_for("long-context", 42, 2))

    @patch("socket.socket", side_effect=AssertionError("mock must be offline"))
    def test_offline_reproducibility(self, _):
        first = benchmark(concurrency=3, workload="mixed", requests=9, warmup=2)
        second = benchmark(concurrency=1, workload="mixed", requests=9, warmup=0)
        self.assertEqual(len(first["warmups"]), 2)
        self.assertEqual(len(first["requests"]), 9)
        self.assertEqual(first["metrics"]["success_rate"], 1)
        self.assertEqual(first["metrics"]["ttft_count"], 9)
        self.assertEqual(first["metrics"]["tpot_count"], 9)
        for name in ("input_tokens", "output_tokens", "workload", "index"):
            self.assertEqual([r[name] for r in first["requests"]], [r[name] for r in second["requests"]])
        json.dumps(first, allow_nan=False)

    def test_negative_controls_before_io(self):
        for values in (
            dict(requests=-1), dict(concurrency=0), dict(concurrency=129),
            dict(requests=True), dict(seed=0.5), dict(rate=-1), dict(timeout=math.nan),
            dict(slo_ms=math.inf), dict(rate=1e-8), dict(warmup=-1),
            dict(workload="unregistered"), dict(backend="unknown"),
            dict(backend="mock", base_url="http://127.0.0.1/v1"),
            dict(backend="mock", model="should-not-be-identified-as-real"),
            dict(backend="openai", model="x", base_url=None),
            dict(backend="vllm", model="x", base_url="http://user:password@host/v1"),
            dict(backend="sglang", model="x", base_url="http://host/v1?token=secret"),
            dict(backend="openai", model="x", base_url="file:///local"),
        ):
            with self.subTest(values=values), self.assertRaises(ValueError):
                benchmark(**values)

    def test_malformed_port_is_not_logged(self):
        with self.assertRaises(ValueError) as error:
            benchmark(backend="sglang", base_url="http://localhost:REDACT/v1", model="fixture")
        self.assertNotIn("REDACT", str(error.exception))

    def test_metric_boundaries(self):
        rows = [{"status": "ok", "latency_ms": i, "ttft_ms": i / 2, "tpot_ms": 2,
                 "input_tokens": 9, "output_tokens": 10} for i in range(1, 101)]
        rows.extend([{"status": "timeout"}, {"status": "error"}])
        metrics = summarize(rows, 2, 40)
        self.assertEqual(metrics["p50_ms"], 50)
        self.assertEqual(metrics["p95_ms"], 95)
        self.assertEqual(metrics["p99_ms"], 99)
        self.assertEqual(metrics["ttft_ms"], 25.25)
        self.assertEqual(metrics["requests_per_s"], 50)
        self.assertEqual(metrics["tokens_per_s"], 500)
        self.assertEqual(metrics["goodput_per_s"], 20)
        self.assertEqual(metrics["success_rate"], 100 / 102)
        self.assertEqual(metrics["error_rate"], 1 / 102)
        self.assertEqual(metrics["timeout_rate"], 1 / 102)
        rows[0].update(ttft_ms=UNAVAILABLE, output_tokens=UNAVAILABLE)
        partial = summarize(rows, 2, 40)
        self.assertEqual(partial["tokens_per_s"], UNAVAILABLE)
        self.assertEqual(partial["ttft_count"], 99)
        self.assertEqual(partial["input_tokens"], 900)
        with self.assertRaises(ValueError):
            summarize([], 0, 40)
        with self.assertRaises(ValueError):
            summarize(rows, math.nan, 40)
        with self.assertRaises(ValueError):
            summarize([{"status": "unknown"}], 2, 40)

    def test_pacing_and_deadline(self):
        started = threading.Barrier(2, timeout=3)

        def serve(prompt, timeout):
            started.wait()
            return Observation(None, None, 1, 2, "json")

        with patch("pml.inference.MockAdapter.generate", side_effect=serve):
            metrics = benchmark(concurrency=2, rate=50, requests=2, warmup=0)["metrics"]
        self.assertGreaterEqual(metrics["elapsed_s"], 0.019)
        self.assertEqual(metrics["ttft_ms"], UNAVAILABLE)
        self.assertEqual(metrics["tpot_ms"], UNAVAILABLE)
        with patch("pml.inference.MockAdapter.generate", side_effect=TimeoutError):
            metrics = benchmark(requests=2, warmup=1)["metrics"]
        self.assertEqual(metrics["success_rate"], 0)
        self.assertEqual(metrics["timeout_rate"], 1)
        self.assertEqual(metrics["goodput_per_s"], 0)
        self.assertEqual(metrics["p50_ms"], UNAVAILABLE)


@contextmanager
def endpoint():
    """Loopback only; reject mismatched discovery, route or request shape."""
    calls = []

    class Handler(BaseHTTPRequestHandler):
        version = "0.7.0"
        mode = "stream"

        def log_message(self, *args):
            pass

        def send_payload(self, payload, mime="application/json"):
            body = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            calls.append(self.path)
            if self.path in ("/version", "/server_info"):
                self.send_payload({"version": self.version, "launch_command": "REDACT",
                                   "max_running_requests": 32, "max_num_seqs": "REDACT"})
            elif self.path == "/v1/models":
                self.send_payload({"data": [{"id": "fixture"}]})
            else:
                self.send_error(404)

        def do_POST(self):
            calls.append(self.path)
            payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            if not (self.path == "/v1/chat/completions" and payload["model"] == "fixture"
                    and payload["messages"][0]["role"] == "user" and payload["stream"]
                    and payload["stream_options"]["include_usage"] and payload["max_tokens"]):
                self.send_error(400)
                return
            if self.mode == "redirect":
                self.send_response(307)
                self.send_header("Location", "/unexpected")
                self.end_headers()
                return
            if self.mode == "timeout":
                time.sleep(0.6)
                return
            if self.mode == "bad":
                self.send_payload(b"not JSON REDACT")
                return
            usage = {"prompt_tokens": 42, "completion_tokens": 4}
            if self.mode == "json":
                self.send_payload({"choices": [{"message": {"content": "REDACT"}}], "usage": usage})
                return
            if self.mode == "invalid":
                usage["completion_tokens"] = True
            deltas = [{"role": "assistant"}, {"content": ""}, {"content": "REDACT"}]
            if self.mode != "one":
                deltas.append({"content": "more"})
            frames = [{"choices": [{"delta": d}]} for d in deltas]
            if self.mode != "no_usage":
                frames.append({"choices": [], "usage": usage})
            body = ": keepalive\n\n" + "".join("data: " + json.dumps(x) + "\n\n" for x in frames)
            if self.mode != "truncated":
                body += "data: [DONE]\n\n"
            self.send_payload(body.encode(), "text/event-stream; charset=utf-8")

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        worker = threading.Thread(target=server.serve_forever, args=(0.01,), daemon=True)
        worker.start()
        try:
            yield Handler, calls, {"base_url": f"http://127.0.0.1:{server.server_port}/v1",
                                   "requests": 1, "warmup": 0, "model": "fixture"}
        finally:
            server.shutdown()
            worker.join()


class ContractTests(unittest.TestCase):
    def test_adapters_and_content_timing(self):
        with endpoint() as (handler, calls, args):
            for engine, probe in (("openai", []), ("vllm", ["/version"]), ("sglang", ["/server_info"])):
                with self.subTest(engine=engine):
                    calls.clear()
                    data = benchmark(backend=engine, **args)
                    self.assertEqual(calls, ["/v1/models", *probe, "/v1/chat/completions"])
                    self.assertEqual(data["backend_version"], handler.version if probe else UNAVAILABLE)
                    self.assertEqual(data["batch_size"], UNAVAILABLE)
                    self.assertEqual(data["capabilities"]["scheduler_limits"],
                                     {"max_running_requests": 32} if probe else UNAVAILABLE)
                    self.assertNotIn("REDACT", json.dumps(data))
                    row = data["requests"][0]
                    self.assertEqual(row["status"], "ok")
                    self.assertEqual(row["input_tokens"], 42)
                    self.assertEqual(row["output_tokens"], 4)
                    self.assertGreaterEqual(row["tpot_ms"], 0)
                    self.assertLessEqual(row["ttft_ms"] + 3 * row["tpot_ms"], row["latency_ms"] + 1e-6)

    def test_unobservable_metrics(self):
        with endpoint() as (handler, _, args):
            for mode in ("json", "no_usage", "one"):
                handler.mode = mode
                row = benchmark(backend="openai", **args)["requests"][0]
                self.assertEqual(row["status"], "ok")
                self.assertEqual(row["tpot_ms"], UNAVAILABLE)
                self.assertEqual(row["ttft_ms"] == UNAVAILABLE, mode == "json")
                self.assertEqual(row["output_tokens"] == UNAVAILABLE, mode == "no_usage")

    def test_invalid_server_metadata_stops_before_generating(self):
        with endpoint() as (handler, calls, args):
            handler.version = "not-a-version"
            with self.assertRaisesRegex(ValueError, "invalid_engine_version"):
                benchmark(backend="vllm", **args)
            with self.assertRaisesRegex(ValueError, "model_not_advertised"):
                benchmark(backend="openai", **dict(args, model="missing"))
            self.assertNotIn("/v1/chat/completions", calls)

    def test_bad_stream_failure_redirect_and_timeout(self):
        with endpoint() as (handler, calls, args):
            for mode in ("bad", "truncated", "redirect", "invalid", "timeout"):
                with self.subTest(mode=mode):
                    handler.mode = mode
                    data = benchmark(backend="vllm", timeout=0.3, **args)
                    self.assertNotIn("REDACT", json.dumps(data))
                    self.assertEqual(data["metrics"]["success_rate"], 0)
                    self.assertEqual(data["metrics"]["timeout_rate"], float(mode == "timeout"))
                    self.assertEqual(data["metrics"]["error_rate"], float(mode != "timeout"))
            self.assertNotIn("/unexpected", calls)


if __name__ == "__main__":
    unittest.main()
