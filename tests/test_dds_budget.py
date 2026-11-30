from pathlib import Path
import struct
import tempfile
import unittest

from tools.dds_budget import inspect_dds


def fixture(width=8, height=8, mips=4, fourcc=b"DXT1", payload=56):
    h = bytearray(128)
    h[:4] = b"DDS "
    struct.pack_into("<7I", h, 4, 124, 0x20000, height, width, 0, 0, mips)
    struct.pack_into("<2I", h, 76, 32, 4)
    h[84:88] = fourcc
    return bytes(h) + bytes(payload)


class DDSTests(unittest.TestCase):
    def read(self, data):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "texture.dds"
            path.write_bytes(data)
            return inspect_dds(path)

    def test_bc1_full_chain(self):
        result = self.read(fixture())
        self.assertEqual(result["estimated_texture_bytes"], 56)
        self.assertTrue(result["full_mip_chain"])

    def test_bc3_full_chain(self):
        self.assertEqual(self.read(fixture(fourcc=b"DXT5", payload=112))["estimated_texture_bytes"], 112)

    def test_partial_chain(self):
        self.assertFalse(self.read(fixture(mips=1, payload=32))["full_mip_chain"])

    def test_non_multiple_of_four(self):
        self.assertEqual(self.read(fixture(width=5, height=3, mips=1, payload=16))["estimated_texture_bytes"], 16)

    def test_truncation(self):
        with self.assertRaises(ValueError):
            self.read(fixture()[:-1])

    def test_unsupported(self):
        with self.assertRaises(ValueError):
            self.read(fixture(fourcc=b"DX10"))

    def test_invalid_mips(self):
        with self.assertRaises(ValueError):
            self.read(fixture(mips=10))
