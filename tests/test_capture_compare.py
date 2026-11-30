from pathlib import Path
import struct
import tempfile
import unittest
from tools.capture_compare import compare


def bmp(color):
    data = bytearray(58)
    data[:2] = b"BM"
    struct.pack_into("<I",data,2,58)
    struct.pack_into("<IIiiHHI",data,10,54,40,1,1,1,24,0)
    data[54:57] = color
    return data


class CaptureTests(unittest.TestCase):
    def test_diff(self):
        with tempfile.TemporaryDirectory() as tmp:
            a,b = Path(tmp)/"a.bmp",Path(tmp)/"b.bmp"
            a.write_bytes(bmp(b"\0\0\0"))
            b.write_bytes(bmp(b"\xff\0\0"))
            self.assertEqual(compare(a,a)["changed_pixel_fraction"],0)
            report = compare(a,b)
            self.assertEqual(report["changed_pixel_fraction"],1)
            self.assertEqual(report["mean_absolute_channel_difference"],85)
            self.assertFalse(report["visual_quality_verified"])

    def test_truncated(self):
        with tempfile.TemporaryDirectory() as tmp:
            a=Path(tmp)/"a.bmp"
            a.write_bytes(bmp(b"\0\0\0")[:-1])
            with self.assertRaises(ValueError):
                compare(a,a)
