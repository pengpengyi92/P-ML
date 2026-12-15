"""Reconcile the public receipts without replaying somebody else's timings."""

import csv
import json
import re
import statistics
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote, urlsplit

from pml.inference.metrics import summarize
from pml.records import validate

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "benchmarks/results"


class Publication(unittest.TestCase):
    def test_links_and_drawings(self):
        pages = [ROOT / name for name in ("README.md", "CONTRIBUTING.md", "AGENTS.md",
                 "TODO.md", "BENCHMARK_CARD.md", "ROADMAP.md", "CHANGELOG.md", "update/pre-lab.md")]
        for folder in ("infra", "inference", "benchmarks", "docs", "research"):
            pages.extend((ROOT / folder).rglob("*.md"))
        for page in pages:
            content = page.read_text(encoding="utf-8")
            for link in re.findall(r'(?:\]\(|(?:href|src)=")([^)"\s]+)', content):
                url = urlsplit(link)
                if url.scheme:
                    self.assertIn(url.scheme, ("http", "https"), link)
                    continue
                target = (page.parent / unquote(url.path)).resolve()
                self.assertTrue(target.is_relative_to(ROOT) and target.exists(), f"{page}: {link}")
        drawings = list((ROOT / "docs/figures").glob("*.svg"))
        self.assertGreaterEqual(len(drawings), 6)
        for figure in drawings + list((ROOT / "benchmarks").rglob("*.svg")):
            doc = ET.parse(figure).getroot()
            self.assertTrue(doc.tag.endswith("svg"))
            self.assertIn("viewBox", doc.attrib)
            self.assertIsNotNone(doc.find("{*}title"))
            self.assertIsNone(doc.find(".//{*}script"))

    def test_frozen_observations(self):
        ids = set()
        for name in ("infra/cpu", "inference/c1", "inference/c4"):
            path = RESULTS / (name + ".json")
            raw = path.read_text(encoding="utf-8")
            run = validate(json.loads(raw))
            self.assertFalse(run["software"]["source_dirty"])
            self.assertRegex(run["software"]["commit"], r"^[0-9a-f]{40}$")
            self.assertNotIn(run["run_id"], ids)
            ids.add(run["run_id"])
            self.assertEqual(run["hardware"]["gpu_probe"], "NOT_RUN")
            with path.with_suffix(".csv").open(encoding="utf-8", newline="") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual({row["run_id"] for row in rows}, {run["run_id"]})
            self.assertEqual({row["config_sha256"] for row in rows}, {run["config_sha256"]})
            self.assertTrue(all(row["status"] == "ok" for row in rows))
            if name == "infra/cpu":
                self.assertEqual(len(rows), 6)
                times = [float(r["elapsed_s"]) for r in rows if r["warmup"] == "False"]
                self.assertEqual(len(times), 5)
                self.assertEqual(statistics.median(times), run["metrics"]["median_s"])
            else:
                self.assertEqual(len(rows), 18)
                self.assertEqual(summarize(run["requests"], run["metrics"]["elapsed_s"],
                                           run["config"]["slo_ms"]), run["metrics"])
                usage = [(r["input_tokens"], r["output_tokens"]) for r in run["requests"]]
                if name == "inference/c1":
                    control = usage
                else:
                    self.assertEqual(control, usage)
