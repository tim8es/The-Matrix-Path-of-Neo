import hashlib
from pathlib import Path
import tempfile
import unittest

from tools.stage_overlay import stage, relative


def digest(data):
    return hashlib.sha256(data).hexdigest()


class OverlayTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.original, self.payload, self.output = [root / p for p in ("original", "payload", "stage")]
        self.original.mkdir()
        self.payload.mkdir()
        (self.original / "texture.bin").write_bytes(b"old")
        (self.payload / "texture.bin").write_bytes(b"new")
        self.manifest = {"schema_version": 1, "files": [{
            "path": "texture.bin", "original_sha256": digest(b"old"), "payload_sha256": digest(b"new")}]}

    def run_stage(self):
        return stage(self.original, self.payload, self.output, self.manifest)

    def test_replacement_and_rollback(self):
        self.assertEqual(self.run_stage()["files_applied"], 1)
        self.assertEqual((self.output / "texture.bin").read_bytes(), b"new")
        self.assertEqual((self.original / "texture.bin").read_bytes(), b"old")
        with self.assertRaises(FileExistsError):
            self.run_stage()

    def test_wrong_baseline(self):
        self.manifest["files"][0]["original_sha256"] = digest(b"other")
        with self.assertRaises(ValueError):
            self.run_stage()
        self.assertFalse(self.output.exists())

    def test_wrong_payload(self):
        (self.payload / "texture.bin").write_bytes(b"changed")
        with self.assertRaises(ValueError):
            self.run_stage()
        self.assertFalse(self.output.exists())

    def test_unsafe_paths(self):
        for name in ("../x", "/x", "C:/x", "a\\b", "a//b", "NUL.txt", "x."):
            with self.subTest(name=name), self.assertRaises(ValueError):
                relative(name)

    def test_new_file(self):
        (self.payload / "extra.txt").write_bytes(b"extra")
        self.manifest["files"].append({"path": "extra.txt", "original_sha256": None,
                                       "payload_sha256": digest(b"extra")})
        self.assertEqual(self.run_stage()["files_applied"], 2)
        self.assertFalse((self.original / "extra.txt").exists())

    def test_case_alias(self):
        self.manifest["files"][0]["path"] = "Texture.bin"
        with self.assertRaises(ValueError):
            self.run_stage()

    def test_overlap(self):
        with self.assertRaises(ValueError):
            stage(self.original, self.payload, self.original / "stage", self.manifest)
