"""Inspect legacy 2D DXT1/DXT3/DXT5 DDS textures without modifying them."""
import argparse
import json
from pathlib import Path
import struct
import sys


def inspect_dds(path):
    path = Path(path)
    with path.open("rb") as stream:
        header = stream.read(128)
        stream.seek(0, 2)
        size = stream.tell()
    if len(header) != 128 or header[:4] != b"DDS ":
        raise ValueError("missing DDS header")
    if struct.unpack_from("<I", header, 4)[0] != 124 or struct.unpack_from("<I", header, 76)[0] != 32:
        raise ValueError("invalid header size")
    flags, height, width, _, depth, mips = struct.unpack_from("<6I", header, 8)
    pf_flags = struct.unpack_from("<I", header, 80)[0]
    fourcc = header[84:88]
    caps2 = struct.unpack_from("<I", header, 112)[0]
    if not (pf_flags & 4) or fourcc not in (b"DXT1", b"DXT3", b"DXT5"):
        raise ValueError("unsupported format: only legacy DXT1/3/5")
    if caps2 or depth > 1 or flags & 0x800000:
        raise ValueError("unsupported non-2D texture")
    if not (1 <= width <= 16384 and 1 <= height <= 16384):
        raise ValueError("invalid dimensions")
    levels = mips if flags & 0x20000 else 1
    full_levels = max(width, height).bit_length()
    if not 1 <= levels <= full_levels:
        raise ValueError("invalid mip count")
    block_bytes = 8 if fourcc == b"DXT1" else 16
    payload = sum(
        ((max(1, width >> level) + 3) // 4)
        * ((max(1, height >> level) + 3) // 4) * block_bytes
        for level in range(levels)
    )
    if size != 128 + payload:
        raise ValueError("DDS payload size mismatch")
    return {"width": width, "height": height, "format": fourcc.decode(),
            "mips": levels, "full_mip_chain": levels == full_levels,
            "estimated_texture_bytes": payload}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--budget-mib", type=int, default=256)
    args = parser.parse_args(argv)
    if args.budget_mib <= 0:
        parser.error("budget must be positive")
    rows, errors = [], []
    for path in args.files:
        try:
            rows.append({"file": str(path), **inspect_dds(path)})
        except (ValueError, OSError) as exc:
            errors.append({"file": str(path), "error": str(exc)})
    total = sum(row["estimated_texture_bytes"] for row in rows)
    limit = args.budget_mib * 1024 * 1024
    print(json.dumps({"textures": rows, "errors": errors,
                      "estimated_texture_bytes": total, "budget_bytes": limit,
                      "within_budget": total <= limit}, indent=2))
    return int(bool(errors) or total > limit)


if __name__ == "__main__":
    sys.exit(main())
