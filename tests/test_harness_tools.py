from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.doctor import discover
from tools.frame_benchmark import compare, summarize


class DoctorTests(unittest.TestCase):
    def test_explicit_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "blender.exe"
            exe.touch()
            with patch("tools.doctor.shutil.which", return_value=None):
                result = discover({"blender": str(exe), "ghidra": str(exe)+".missing"})
            self.assertTrue(result["tools"]["blender"]["found"])
            self.assertFalse(result["tools"]["blender"]["execution_verified"])
            self.assertFalse(result["tools"]["ghidra"]["found"])

    def test_unknown_config(self):
        with self.assertRaises(ValueError):
            discover({"unknown": "somewhere"})


class BenchmarkTests(unittest.TestCase):
    def test_comparison(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp)/"a.csv", Path(tmp)/"b.csv"
            a.write_text("ms\n10\n20\n", encoding="utf-8")
            b.write_text("ms\n10\n10\n", encoding="utf-8")
            report = compare(a, b, "ms")
            self.assertEqual(report["modified"]["average_fps"], 100)
            self.assertEqual(report["p95_change_pct"], -50)
            self.assertFalse(report["matched_workload_verified"])

    def test_invalid_numbers(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"bad.csv"
            for value in ("nan", "inf", "0", "-2", ""):
                path.write_text("ms\n10\n"+value+"\n1\n", encoding="utf-8")
                if value:
                    with self.assertRaises(ValueError):
                        summarize(path, "ms")

    def test_missing_column(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"bad.csv"
            path.write_text("other\n10\n20\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                summarize(path, "ms")
