"""Read static PE imports and report graphics API candidates, not runtime proof."""
import argparse
import json
from pathlib import Path
import struct
import sys

GRAPHICS = {"d3d8.dll": "Direct3D 8", "d3d9.dll": "Direct3D 9",
            "d3d10.dll": "Direct3D 10", "d3d10_1.dll": "Direct3D 10.1",
            "d3d11.dll": "Direct3D 11", "d3d12.dll": "Direct3D 12",
            "opengl32.dll": "OpenGL", "vulkan-1.dll": "Vulkan",
            "ddraw.dll": "DirectDraw"}


def inspect_pe(data):
    def unpack(fmt, offset):
        if offset < 0 or offset + struct.calcsize(fmt) > len(data):
            raise ValueError("truncated PE structure")
        return struct.unpack_from(fmt, data, offset)

    if data[:2] != b"MZ":
        raise ValueError("not an MZ executable")
    pe, = unpack("<I", 60)
    if pe < 64 or data[pe:pe+4] != b"PE\x00\x00":
        raise ValueError("invalid PE signature")
    machine, count, _, _, _, opt_size, _ = unpack("<HHIIIHH", pe+4)
    opt = pe+24
    magic, = unpack("<H", opt)
    if magic not in (0x10b, 0x20b):
        raise ValueError("unsupported optional header")
    dir_start = 96 if magic == 0x10b else 112
    if opt_size < dir_start or opt+opt_size+40*count > len(data) or count > 96:
        raise ValueError("invalid optional header or section table")
    headers_size, = unpack("<I", opt+60)
    directories, = unpack("<I", opt+dir_start-4)
    sections = []
    for i in range(count):
        pos = opt+opt_size+40*i
        virtual_size, va, raw_size, raw = unpack("<IIII", pos+8)
        if raw_size and raw+raw_size > len(data):
            raise ValueError("section extends beyond file")
        sections.append((va, raw_size, raw))

    def rva_span(rva):
        matches = []
        if 0 < rva < min(headers_size, len(data)):
            matches.append((rva, min(headers_size, len(data))))
        for va, length, raw in sections:
            if va <= rva < va+length:
                matches.append((raw+rva-va, raw+length))
        if len(matches) != 1:
            raise ValueError("unmapped or ambiguous RVA")
        return matches[0]

    imports = []
    if directories >= 2:
        if opt_size < dir_start+16:
            raise ValueError("missing import directory")
        rva, size = unpack("<II", opt+dir_start+8)
        if rva or size:
            if not rva or size < 20:
                raise ValueError("invalid import directory")
            pos, end = rva_span(rva)
            if size > end-pos or size//20 > 8192:
                raise ValueError("import table exceeds bounds")
            for offset in range(pos, pos+size-19, 20):
                descriptor = unpack("<IIIII", offset)
                if not any(descriptor):
                    break
                name, limit = rva_span(descriptor[3])
                stop = data.find(b"\0", name, min(limit, name+260))
                if stop <= name:
                    raise ValueError("invalid import name")
                try:
                    imports.append(data[name:stop].decode("ascii").lower())
                except UnicodeDecodeError as exc:
                    raise ValueError("non-ASCII import name") from exc
            else:
                raise ValueError("unterminated import table")
    imports = sorted(set(imports))
    return {"machine": f"0x{machine:04x}", "pe_type": "PE32" if magic == 0x10b else "PE32+",
            "static_imports": imports,
            "graphics_candidates": [GRAPHICS[name] for name in imports if name in GRAPHICS],
            "runtime_confirmed": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    args = parser.parse_args(argv)
    try:
        with args.executable.open("rb") as stream:
            data = stream.read(128 * 1024 * 1024 + 1)
        if len(data) > 128 * 1024 * 1024:
            raise ValueError("file exceeds analysis limit (128 MiB)")
        print(json.dumps(inspect_pe(data), indent=2))
        return 0
    except (ValueError, OSError) as exc:
        print(f"PE inspection failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
