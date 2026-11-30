"""Build a fresh staged game copy with a verified overlay. Never edit the original."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import sys

HEX = re.compile(r"[0-9a-f]{64}\Z")
COMPONENT = re.compile(r"[A-Za-z0-9_. -]+\Z")
RESERVED = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)),
            *(f"LPT{i}" for i in range(1, 10))}
MARKER = ".pon-stage-incomplete"


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024*1024), b""):
            h.update(block)
    return h.hexdigest()


def unsafe(path):
    info = path.lstat()
    return (stat.S_ISLNK(info.st_mode) or
            bool(getattr(info, "st_file_attributes", 0) & 0x400))


def relative(value):
    if not isinstance(value, str) or "\\" in value:
        raise ValueError("invalid relative path")
    p = PurePosixPath(value)
    if not p.parts or p.is_absolute() or str(p) != value:
        raise ValueError("non-canonical path")
    for part in p.parts:
        if (part in (".", "..") or not COMPONENT.fullmatch(part)
                or part.endswith((" ", ".")) or part.split(".")[0].upper() in RESERVED):
            raise ValueError("unsafe path component")
    if p.parts[0].casefold() == MARKER.casefold():
        raise ValueError("reserved stage marker")
    return Path(*p.parts)


def validate_tree(root):
    if not root.is_dir() or unsafe(root):
        raise ValueError("unsafe source directory")
    for current, dirs, files in os.walk(root, followlinks=False):
        names = dirs + files
        if len(set(n.casefold() for n in names)) != len(names):
            raise ValueError("case-colliding source entries")
        for name in names:
            p = Path(current) / name
            relative(p.relative_to(root).as_posix())
            if unsafe(p) or not (p.is_file() or p.is_dir()):
                raise ValueError("unsupported source entry")


def overlap(a, b):
    return a.is_relative_to(b) or b.is_relative_to(a)


def stage(original, payload, output, manifest):
    # Resolve only after rejecting links at the explicitly supplied source roots.
    original, payload = Path(original).absolute(), Path(payload).absolute()
    for source in (original, payload):
        if unsafe(source):
            raise ValueError("linked source root")
    original, payload, output = original.resolve(), payload.resolve(), Path(output).resolve()
    if any(overlap(a, b) for a, b in ((original, payload), (original, output), (payload, output))):
        raise ValueError("source and output roots must be disjoint")
    validate_tree(original)
    validate_tree(payload)
    if not isinstance(manifest, dict) or manifest.get("schema_version") != 1:
        raise ValueError("unsupported manifest schema")
    entries = manifest.get("files")
    if not isinstance(entries, list) or not entries:
        raise ValueError("manifest must contain files")
    plan, seen = [], set()
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("invalid manifest entry")
        rel = relative(entry.get("path"))
        key = rel.as_posix().casefold()
        if key in seen:
            raise ValueError("duplicate target path")
        seen.add(key)
        old, new = entry.get("original_sha256"), entry.get("payload_sha256")
        if not isinstance(new, str) or not HEX.fullmatch(new):
            raise ValueError("invalid payload hash")
        if "original_sha256" not in entry or (old is not None and
                (not isinstance(old, str) or not HEX.fullmatch(old))):
            raise ValueError("invalid original hash")
        # Refuse case-only aliases on every platform, including Linux CI.
        cursor = original
        for part in rel.parts:
            if cursor.is_dir():
                names = [p.name for p in cursor.iterdir() if p.name.casefold() == part.casefold()]
                if names and names != [part]:
                    raise ValueError("case mismatch with baseline")
            cursor = cursor / part
        source, target = payload / rel, original / rel
        if not source.is_file() or sha(source) != new:
            raise ValueError(f"payload mismatch: {rel}")
        if old is None:
            if target.exists():
                raise ValueError(f"expected absent target: {rel}")
        elif not target.is_file() or sha(target) != old:
            raise ValueError(f"baseline mismatch: {rel}")
        plan.append((rel, old, new))
    # Exclusive output; on failure keep the incomplete marker, never auto-delete data.
    output.mkdir(parents=False, exist_ok=False)
    marker = output / MARKER
    marker.touch(exist_ok=False)
    shutil.copytree(original, output, dirs_exist_ok=True)
    for rel, old, new in plan:
        target = output / rel
        if old is None and target.exists():
            raise ValueError(f"unexpected staged target: {rel}")
        if old is not None and sha(target) != old:
            raise ValueError(f"baseline changed during staging: {rel}")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(payload / rel, target)
        if sha(target) != new:
            raise ValueError(f"staged payload mismatch: {rel}")
    marker.unlink()
    return {"output": str(output), "files_applied": len(plan),
            "rollback": "Launch the untouched original or a previous verified stage."}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("payload", type=Path)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    try:
        print(json.dumps(stage(args.original, args.payload, args.output,
                               json.loads(args.manifest.read_text(encoding="utf-8"))), indent=2))
        return 0
    except (OSError, ValueError) as exc:
        print(f"Staging failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
