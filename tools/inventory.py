"""Read-only game inventory. Python 3.11+, standard library only."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import sys


def pe_machine(stream):
    stream.seek(0)
    header = stream.read(64)
    if len(header) != 64 or header[:2] != b"MZ":
        return None
    offset = struct.unpack_from("<I", header, 60)[0]
    if offset < 64 or offset > 16 * 1024 * 1024:
        return None
    stream.seek(offset)
    signature = stream.read(6)
    if len(signature) != 6 or signature[:4] != b"PE\x00\x00":
        return None
    machine = struct.unpack_from("<H", signature, 4)[0]
    return {"0x014c": "x86", "0x8664": "x86_64", "0xaa64": "arm64"}.get(
        f"0x{machine:04x}", f"unknown:0x{machine:04x}"
    )


def inspect_file(path, root):
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        magic = stream.read(16).hex()
        machine = pe_machine(stream)
        stream.seek(0)
        digest = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
        after = os.fstat(stream.fileno())
        if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
            raise OSError("file changed during scan")
    return {
        "path": path.relative_to(root).as_posix(),
        "size": before.st_size,
        "sha256": digest.hexdigest(),
        "magic_hex": magic,
        "pe_machine_candidate": machine,
    }


def inventory(root):
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("game root must be a directory")
    records, errors = [], []

    def walk_error(exc):
        name = Path(exc.filename) if exc.filename else root
        errors.append({"path": name.relative_to(root).as_posix(), "error": type(exc).__name__})

    for folder, dirs, names in os.walk(root, followlinks=False, onerror=walk_error):
        base = Path(folder)
        dirs[:] = sorted(d for d in dirs if not (base / d).is_symlink()
                         and not getattr(base / d, "is_junction", lambda: False)())
        for name in sorted(names):
            path = base / name
            try:
                if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(root):
                    continue
                records.append(inspect_file(path, root))
            except OSError as exc:
                errors.append({"path": path.relative_to(root).as_posix(), "error": type(exc).__name__})
    records.sort(key=lambda row: row["path"])
    errors.sort(key=lambda row: row["path"])
    return {"schema_version": 1, "files": records, "errors": errors,
            "file_count": len(records), "total_bytes": sum(r["size"] for r in records)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game_root", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        root = args.game_root.resolve(strict=True)
        output = args.output.resolve()
        if output.is_relative_to(root):
            raise ValueError("output must be outside the game installation")
        report = inventory(root)
        output.parent.mkdir(parents=True, exist_ok=True)
        # Exclusive creation prevents overwriting an existing report.
        with output.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(report, stream, indent=2, ensure_ascii=True)
            stream.write("\n")
        print(f"Inventoried {report['file_count']} files; errors: {len(report['errors'])}")
        return 1 if report["errors"] else 0
    except (OSError, ValueError) as exc:
        print(f"Inventory failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
