"""Check locally configured research tools; no downloads or execution."""
import argparse
import json
import os
from pathlib import Path
import shutil
import sys

TOOLS = {
    "git": ("git",),
    "ghidra": ("analyzeHeadless.bat", "analyzeHeadless"),
    "java": ("java",),
    "blender": ("blender",),
    "apitrace": ("apitrace",),
    "presentmon": ("PresentMon", "presentmon"),
    "texconv": ("texconv",),
    "x32dbg": ("x32dbg",),
    "renderdoc": ("qrenderdoc",),
    "ffmpeg": ("ffmpeg",),
}


def discover(config=None):
    config = config or {}
    unknown = set(config) - set(TOOLS)
    if unknown:
        raise ValueError("unknown tool names: " + ", ".join(sorted(unknown)))
    result = {}
    for key, candidates in TOOLS.items():
        configured = config.get(key) or os.environ.get("PON_" + key.upper())
        if configured:
            p = Path(configured).expanduser()
            path = str(p.resolve()) if p.is_file() else None
            source = "configured"
        else:
            path = next((p for name in candidates if (p := shutil.which(name))), None)
            source = "PATH"
        result[key] = {"path": path, "source": source, "found": bool(path),
                       "execution_verified": False}
    return {"python": sys.version.split()[0], "python_supported": sys.version_info >= (3, 11),
            "tools": result}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path)
    parser.add_argument("--require", nargs="*", choices=sorted(TOOLS), default=["git"])
    args = parser.parse_args(argv)
    try:
        config = json.loads(args.config.read_text(encoding="utf-8")) if args.config else {}
        if not isinstance(config, dict) or not all(isinstance(v, str) for v in config.values()):
            raise ValueError("configuration must be an object of tool name to path")
        report = discover(config)
        print(json.dumps(report, indent=2))
        return int(not report["python_supported"] or
                   any(not report["tools"][name]["found"] for name in args.require))
    except (OSError, ValueError) as exc:
        print(f"Tool check failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
