import json
from pathlib import Path
import tempfile
import unittest

from tools.preflight import collect, main
from test_pe_imports import fixture


class PreflightTests(unittest.TestCase):
    def test_static_report(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            exe = root / "Matrix3.exe"
            exe.write_bytes(fixture())
            (root / "data.bin").write_bytes(b"abc")
            result = collect(root)
            self.assertEqual(result["game_executable_candidates"], ["Matrix3.exe"])
            self.assertEqual(result["graphics_candidates"], ["Direct3D 9"])
            self.assertFalse(result["runtime_confirmed"])
            self.assertEqual(exe.read_bytes(), fixture())

    def test_invalid_exe_is_reported(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "Matrix3.exe").write_bytes(b"invalid")
            result = collect(root)
            self.assertIn("error", result["binaries"][0])
            self.assertEqual(result["game_executable_candidates"], [])

    def test_cli_exclusive_and_outside(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "game"
            root.mkdir()
            (root / "Matrix3.exe").write_bytes(fixture())
            self.assertEqual(main([str(root), "--output", str(root / "report.json")]), 2)
            output = root.parent / "report.json"
            self.assertEqual(main([str(root), "--output", str(output)]), 0)
            self.assertFalse(json.loads(output.read_text())["runtime_confirmed"])
            self.assertEqual(main([str(root), "--output", str(output)]), 2)

    def test_empty_installation_not_ready(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "game"
            root.mkdir()
            self.assertEqual(main([str(root), "--output", str(root.parent / "report.json")]), 1)
