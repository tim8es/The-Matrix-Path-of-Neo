import hashlib
import io
from pathlib import Path
import struct
import tempfile
import unittest

from tools.inventory import inventory, main, pe_machine


class InventoryTests(unittest.TestCase):
    def test_deterministic_and_hash(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "b.bin").write_bytes(b"xyz")
            (root / "a.bin").write_bytes(b"abc")
            report = inventory(root)
            self.assertEqual(report, inventory(root))
            self.assertEqual(report["file_count"], 2)
            self.assertEqual(report["total_bytes"], 6)
            self.assertEqual(report["files"][0]["path"], "a.bin")
            self.assertEqual(report["files"][0]["sha256"], hashlib.sha256(b"abc").hexdigest())

    def test_pe_candidate(self):
        data = bytearray(70)
        data[:2] = b"MZ"
        struct.pack_into("<I", data, 60, 64)
        data[64:68] = b"PE\x00\x00"
        struct.pack_into("<H", data, 68, 0x14c)
        self.assertEqual(pe_machine(io.BytesIO(data)), "x86")
        self.assertIsNone(pe_machine(io.BytesIO(b"MZ")))

    def test_output_inside_game_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            output = root / "report.json"
            self.assertEqual(main([str(root), "--output", str(output)]), 2)
            self.assertFalse(output.exists())

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            root = base / "game"
            root.mkdir()
            output = base / "report.json"
            self.assertEqual(main([str(root), "--output", str(output)]), 0)
            original = output.read_bytes()
            self.assertEqual(main([str(root), "--output", str(output)]), 2)
            self.assertEqual(output.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
