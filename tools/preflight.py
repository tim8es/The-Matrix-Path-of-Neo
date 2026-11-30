"""Produce a local, read-only installation research report; never launch the game."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

from tools.inventory import inventory
from tools.pe_imports import inspect_pe

MAX_PE_BYTES = 128 * 1024 * 1024


def collect(root):
    root = Path(root).resolve(strict=True)
    report = inventory(root)
    binaries = []
    for record in report["files"]:
        if Path(record["path"]).suffix.lower() not in (".exe", ".dll"):
            continue
        row = {"path": record["path"], "sha256": record["sha256"]}
        try:
            path = root / record["path"]
            if path.is_symlink() or not path.resolve(strict=True).is_relative_to(root):
                raise ValueError("unsafe path")
            with path.open("rb") as stream:
                data = stream.read(MAX_PE_BYTES + 1)
            if len(data) > MAX_PE_BYTES:
                raise ValueError("PE exceeds analysis limit")
            if hashlib.sha256(data).hexdigest() != record["sha256"]:
                raise ValueError("file changed after inventory")
            row.update(inspect_pe(data))
        except (OSError, ValueError) as exc:
            row["error"] = str(exc)
        binaries.append(row)
    return {"schema_version": 1, "inventory": report, "binaries": binaries,
            "graphics_candidates": sorted({g for b in binaries for g in b.get("graphics_candidates", [])}),
            "runtime_confirmed": False,
            "game_executable_candidates": [b["path"] for b in binaries
                if Path(b["path"]).name.lower() in ("matrix3.exe", "matrix3-10.exe") and "error" not in b]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game_root", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        root = args.game_root.resolve(strict=True)
        output = args.output.resolve()
        if output.is_relative_to(root):
            raise ValueError("output must be outside the installation")
        report = collect(root)
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(report, stream, ensure_ascii=True, indent=2)
            stream.write("\n")
        return int(not report["game_executable_candidates"] or
                   bool(report["inventory"]["errors"]) or
                   any("error" in row for row in report["binaries"]))
    except (OSError, ValueError) as exc:
        print(f"Preflight failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
