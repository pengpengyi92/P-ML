"""Local CPU workloads and fake device queries. No GPU or credentials needed."""

import json
import os
import subprocess
import sys
import time
import unittest
from unittest.mock import patch

from pml.infra import Profiler, benchmark_command, inspect_hardware, run_workload
from pml.infra.discovery import NA, gpu_query
from pml.infra.profiler import _Device


class InfraDiscoveryTests(unittest.TestCase):
    @patch.dict(os.environ, PML_CPU_ONLY="1")
    @patch("pml.infra.discovery.shutil.which", side_effect=AssertionError("GPU probe"))
    def test_cpu_only(self, _):
        data = inspect_hardware()
        json.dumps(data, allow_nan=False)
        self.assertEqual(data["backends"], ["cpu"])
        self.assertEqual(data["gpu_count"], NA)
        self.assertEqual(data["gpus"], NA)
        self.assertEqual(data["gpu_probe"], "NOT_RUN")
        self.assertGreater(data["ram_bytes"], 0)
        self.assertIn("psutil", data["frameworks"])
        self.assertIn("cpu_model", data)
        self.assertIn("logical_cores", data)

    @patch.dict(os.environ, PML_CPU_ONLY="0")
    @patch("pml.infra.discovery.shutil.which", return_value="/usr/bin/nvidia-smi")
    @patch("pml.infra.discovery.subprocess.run")
    def test_nvidia_inventory(self, command, _):
        command.return_value.stdout = '0, "Test, GPU", 12, 550.8\n1, Second, [N/A], 550.8\n'
        data = inspect_hardware()
        self.assertEqual(data["gpu_count"], 2)
        self.assertEqual(data["gpu_probe"], "MEASURED")
        self.assertEqual(data["gpus"][0]["model"], "Test, GPU")
        self.assertEqual(data["gpus"][1]["vram_mib"], NA)
        self.assertEqual(data["gpus"][1]["driver"], "550.8")

    @patch.dict(os.environ, PML_CPU_ONLY="0")
    @patch("pml.infra.discovery.shutil.which", return_value="/usr/bin/nvidia-smi")
    @patch("pml.infra.discovery.subprocess.run")
    def test_invalid_or_stalled_device_query(self, command, _):
        command.return_value.stdout = "garbage\n"
        self.assertEqual(gpu_query("index,name"), [])
        command.side_effect = subprocess.TimeoutExpired("probe", 2)
        self.assertEqual(gpu_query("index,name"), [])


@patch.dict(os.environ, PML_CPU_ONLY="1")
class InfraProfileTests(unittest.TestCase):
    def test_one_snapshot_is_not_a_cpu_rate(self):
        with Profiler(60) as prof:
            pass
        self.assertEqual(prof.result["samples"], 1)
        self.assertGreater(prof.result["rss_bytes"], 0)
        self.assertEqual(prof.result["process_cpu_pct"], NA)
        self.assertEqual(prof.result["system_cpu_pct"], NA)

    def test_sample_and_cleanup_on_error(self):
        with self.assertRaisesRegex(ValueError, "workload"):
            with Profiler(0.01) as prof:
                time.sleep(0.15)
                raise ValueError("workload")
        data = prof.result
        self.assertGreaterEqual(data["samples"], 2)
        self.assertGreaterEqual(data["elapsed_s"], 0.1)
        self.assertGreaterEqual(data["peak_rss_bytes"], data["rss_bytes"])
        self.assertGreater(data["rss_bytes"], 0)
        self.assertGreaterEqual(data["process_cpu_pct"], 0)
        self.assertGreaterEqual(data["system_cpu_pct"], 0)
        self.assertEqual(data["gpus"], NA)
        self.assertFalse(any(thread.is_alive() for thread in prof.threads))
        json.dumps(data, allow_nan=False)
        with self.assertRaises(RuntimeError):
            with prof:
                pass

    def test_does_not_invent_energy_or_bandwidth(self):
        device = _Device()
        device.observe(1.0, ["0", "1234", "[N/A]", "10"])
        self.assertEqual(device.summary(0)["estimated_energy_j"], NA)
        device.observe(1.5, ["50", "1024", "60", "20"])
        device.observe(2.0, ["40", "1111", "55", "N/A"])
        device.observe(3.0, ["N/A", "999", "56", "15"])
        data = device.summary(0)
        self.assertEqual(data["peak_vram_mib"], 1234)
        self.assertEqual(data["vram_mib"], 999)
        self.assertEqual(data["estimated_energy_j"], 7.5)
        self.assertEqual(data["energy_observation_s"], 0.5)
        self.assertEqual(data["memory_bandwidth_gb_s"], NA)
        self.assertEqual(data["utilization_pct"], 30)

    @patch.dict(os.environ, PML_CPU_ONLY="0")
    def test_separate_device_metrics(self):
        rows = [["1", "50", "12", "[N/A]", "nan"], ["0", "20", "32", "65", "15"]]
        with patch("pml.infra.profiler.gpu_query", return_value=rows):
            with Profiler(0.01) as prof:
                time.sleep(0.1)
        first, second = prof.result["gpus"]
        self.assertEqual(first["index"], 0)
        self.assertEqual(first["utilization_pct"], 20)
        self.assertEqual(second["peak_vram_mib"], 12)
        self.assertEqual(second["power_w"], NA)

    def test_invalid_sampling(self):
        for value in [-1, 0, float("nan"), float("inf"), True, None, "1"]:
            with self.subTest(interval=value), self.assertRaises(ValueError):
                Profiler(value)


@patch.dict(os.environ, PML_CPU_ONLY="1")
class InfraRunnerTests(unittest.TestCase):
    def test_explicit_argv_and_repetition(self):
        arg = "test-arg$HOME && do-not-expand"
        command = [sys.executable, "-c", f"import sys; assert sys.argv[1] == {arg!r}", arg]
        rows = run_workload(command, repetitions=2, warmup=1, timeout=10)
        self.assertEqual([r["warmup"] for r in rows], [True, False, False])
        self.assertEqual({r["status"] for r in rows}, {"ok"})
        self.assertEqual(len({r["workload_id"] for r in rows}), 1)
        self.assertNotIn(arg, json.dumps(rows, allow_nan=False))

    def test_builtin_cpu(self):
        row, = run_workload(benchmark_command("cpu-matmul", 42), timeout=20, interval=0.01)
        self.assertEqual(row["status"], "ok")
        self.assertEqual(row["exit_code"], 0)
        self.assertGreater(row["elapsed_s"], 0)
        self.assertGreater(row["resources"]["samples"], 0)

    def test_optional_gpu_guard(self):
        with self.assertRaisesRegex(ValueError, "CPU-only"):
            benchmark_command("gpu-matmul", 42)
        with patch.dict(os.environ, PML_CPU_ONLY="0"):
            self.assertEqual(benchmark_command("gpu-matmul", 42)[3:], ["gpu-matmul", "42"])

    def test_timeout_and_exit(self):
        row, = run_workload([sys.executable, "-c", "import time; time.sleep(20)"], timeout=0.1)
        self.assertEqual(row["status"], "timeout")
        self.assertTrue(row["error"])
        failed, = run_workload([sys.executable, "-c", "raise SystemExit(3)"])
        self.assertEqual(failed["status"], "error")
        self.assertEqual(failed["exit_code"], 3)
        self.assertNotEqual(failed["workload_id"], row["workload_id"])
        with patch("pml.infra.runner.subprocess.Popen", side_effect=FileNotFoundError):
            missing, = run_workload(["missing"])
        self.assertEqual(missing["status"], "error")
        self.assertEqual(missing["exit_code"], NA)
        self.assertIn("FileNotFoundError", missing["error"])

    def test_reject_invalid_input_before_launch(self):
        with patch("pml.infra.runner.subprocess.Popen") as launch:
            for command in ([], "shell string", ["x", 3], [" "], ["x\x00"]):
                with self.assertRaises(ValueError):
                    run_workload(command)
            for config in ({"warmup": -1}, {"repetitions": 0}, {"timeout": float("nan")},
                           {"interval": 0}, {"repetitions": 0.1}):
                with self.assertRaises(ValueError):
                    run_workload(["never-run"], **config)
            launch.assert_not_called()
        with self.assertRaises(ValueError):
            benchmark_command("arbitrary", 1)
        with self.assertRaises(ValueError):
            benchmark_command("cpu-matmul", -1)
