import struct
import unittest
from tools.pe_imports import inspect_pe


def fixture(name=b"d3d9.dll", plus=False):
    data = bytearray(1024)
    data[:2] = b"MZ"
    struct.pack_into("<I", data, 60, 64)
    data[64:68] = b"PE\0\0"
    opt_size = 240 if plus else 224
    struct.pack_into("<HHIIIHH", data, 68, 0x8664 if plus else 0x14c, 1, 0, 0, 0, opt_size, 0)
    opt = 88
    struct.pack_into("<H", data, opt, 0x20b if plus else 0x10b)
    struct.pack_into("<I", data, opt+60, 512)
    dirs = opt+(112 if plus else 96)
    struct.pack_into("<I", data, dirs-4, 16)
    struct.pack_into("<II", data, dirs+8, 0x1000, 40)
    struct.pack_into("<IIII", data, opt+opt_size+8, 512, 0x1000, 512, 512)
    struct.pack_into("<IIIII", data, 512, 0, 0, 0, 0x1050, 0)
    data[592:592+len(name)] = name
    return data


class PETests(unittest.TestCase):
    def test_d3d9(self):
        result = inspect_pe(fixture())
        self.assertEqual(result["graphics_candidates"], ["Direct3D 9"])
        self.assertFalse(result["runtime_confirmed"])

    def test_pe32_plus(self):
        result = inspect_pe(fixture(b"D3D11.DLL", plus=True))
        self.assertEqual(result["pe_type"], "PE32+")
        self.assertEqual(result["static_imports"], ["d3d11.dll"])

    def test_no_graphics_import(self):
        self.assertEqual(inspect_pe(fixture(b"kernel32.dll"))["graphics_candidates"], [])

    def test_truncated(self):
        with self.assertRaises(ValueError):
            inspect_pe(fixture()[:100])

    def test_invalid_rva(self):
        data = fixture()
        struct.pack_into("<I", data, 524, 0xffffffff)
        with self.assertRaises(ValueError):
            inspect_pe(data)

    def test_unterminated_import_table(self):
        data = fixture()
        struct.pack_into("<I", data, 532+12, 0x1050)
        with self.assertRaises(ValueError):
            inspect_pe(data)
