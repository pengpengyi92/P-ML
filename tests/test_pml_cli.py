import csv
import io
import json
import os
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from pml.cli import main
from pml.records import validate


class LabCLI(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.output = self.root / "result.json"
        cpu = patch.dict(os.environ, {"PML_CPU_ONLY": "1"})
        cpu.start()
        self.addCleanup(cpu.stop)

    def run_cli(self, *args, status=0):
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(out):
            code = main(list(map(str, args)))
        self.assertEqual(code, status, out.getvalue())
        return out.getvalue()

    def read_result(self, target=None):
        return json.loads((target or self.output).read_text(encoding="utf8"))

    def test_inspect_and_benchmark(self):
        self.run_cli("infra", "inspect", "--output", self.output)
        self.assertEqual(self.read_result()["gpus"], "UNAVAILABLE")
        self.run_cli("infra", "benchmark", "--workload", "cpu-matmul",
                     "--warmup", 1, "--repetitions", 2, "--output", self.output)
        run = validate(self.read_result(), "infra")
        self.assertEqual(run["metrics"]["successes"], 2)
        self.assertEqual(len(run["runs"]), 3)
        self.assertIn(run["run_id"], self.run_cli("infra", "report", "--input", self.output))

    def test_explicit_workload_failure_has_receipt_not_arguments(self):
        self.run_cli("infra", "profile", "--output", self.output, "--", sys.executable,
                     "-c", "print('private-marker'); raise SystemExit(4)", status=1)
        self.assertEqual(self.read_result()["runs"][0]["exit_code"], 4)
        for output in self.root.iterdir():
            self.assertNotIn("private-marker", output.read_text(encoding="utf8"))
        self.run_cli("infra", "profile", "--output", self.output,
                     "--timeout", 0.05, "--", sys.executable, "-c", "import time; time.sleep(2)", status=1)
        self.assertEqual(self.read_result()["metrics"]["timeouts"], 1)

    def test_inference_compare_and_csv(self):
        for concurrency in (1, 2):
            path = self.root / f"c{concurrency}.json"
            self.run_cli("inference", "benchmark", "--backend", "mock", "--workload", "mixed",
                         "--requests", 4, "--warmup", 2, "--concurrency", concurrency, "--output", path)
            run = validate(self.read_result(path), "inference")
            self.assertEqual(run["evidence"], "SIMULATED")
            self.assertEqual(run["metrics"]["success_rate"], 1)
            self.assertIn("peak_rss_bytes", run["resources"])
            with path.with_suffix(".csv").open(encoding="utf8", newline="") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(len(rows), 6)
            self.assertEqual({r["run_id"] for r in rows}, {run["run_id"]})
            self.assertEqual(sum(r["warmup"] == "True" for r in rows), 2)
        self.assertIn("SIMULATED", self.run_cli("inference", "report", "--input", path))
        report = self.root / "comparison.md"
        self.run_cli("inference", "compare", "--input", self.root, "--output", report)
        self.assertIn("## R2", report.read_text(encoding="utf8"))
        figures = list(self.root.glob("comparison-*.svg"))
        self.assertEqual(len(figures), 7)
        for figure in figures:
            self.assertIn("SIMULATED", figure.read_text(encoding="utf8"))
            self.assertTrue(ET.parse(figure).getroot().tag.endswith("svg"))
        gpu = self.root / "comparison-gpu.svg"
        self.assertIn("UNAVAILABLE", gpu.read_text(encoding="utf8"))

    def test_malformed_inputs(self):
        self.run_cli("infra", "profile", status=2)
        self.run_cli("inference", "compare", "--input", self.root, status=2)
        self.run_cli("inference", "benchmark", "--backend", "vllm", status=2)
        self.run_cli("inference", "benchmark", "--interval", "nan", status=2)
        self.run_cli("inference", "benchmark", "--output", self.output)
        valid = self.read_result()
        self.run_cli("infra", "report", "--input", self.output, status=2)
        for invalid in (None, {}, {**valid, "evidence": "MEASURED"},
                        {**valid, "requests": []}, {**valid, "warmups": [None]},
                        {**valid, "resources": {"gpus": [None]}},
                        {**valid, "metrics": {**valid["metrics"], "error_rate": 2}},
                        {**valid, "metrics": {"elapsed_s": float("inf")}}):
            with self.assertRaises(ValueError):
                validate(invalid)
