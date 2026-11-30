"""Compare matched 24-bit uncompressed BMP captures; difference is not quality."""
import argparse
import json
from pathlib import Path
import struct
import sys


def load(path):
    with Path(path).open("rb") as stream:
        data = stream.read(128 * 1024 * 1024 + 1)
    if len(data) > 128 * 1024 * 1024 or len(data) < 54 or data[:2] != b"BM":
        raise ValueError("unsupported BMP size or signature")
    offset, dib, width, height, planes, bits, compression = struct.unpack_from("<IIiiHHI", data, 10)
    if dib < 40 or offset < 14+dib or planes != 1 or bits != 24 or compression:
        raise ValueError("expected uncompressed 24-bit BMP")
    if not (1 <= width <= 8192 and 1 <= abs(height) <= 8192):
        raise ValueError("invalid dimensions")
    stride = (width*3+3)//4*4
    rows = abs(height)
    if offset+stride*rows > len(data):
        raise ValueError("truncated pixels")
    pixels = [data[offset+i*stride:offset+i*stride+width*3] for i in range(rows)]
    if height > 0:
        pixels.reverse()
    return width, rows, pixels


def compare(a, b):
    w, h, left = load(a)
    w2, h2, right = load(b)
    if (w,h) != (w2,h2):
        raise ValueError("capture dimensions differ")
    changed, total = 0, 0
    for row_a, row_b in zip(left,right):
        for i in range(0,len(row_a),3):
            delta = sum(abs(row_a[i+j]-row_b[i+j]) for j in range(3))
            total += delta
            changed += bool(delta)
    return {"width":w,"height":h,"changed_pixel_fraction":changed/(w*h),
            "mean_absolute_channel_difference":total/(w*h*3),
            "visual_quality_verified":False}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("baseline",type=Path)
    p.add_argument("modified",type=Path)
    args = p.parse_args(argv)
    try:
        print(json.dumps(compare(args.baseline,args.modified),indent=2))
        return 0
    except (OSError,ValueError) as exc:
        print(f"Capture comparison failed: {exc}",file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
