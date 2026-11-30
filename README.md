# The Matrix: Path of Neo — Remaster Research

Unofficial research project targeting a faithful visual remaster of the original 2005 PC game. Not a remake, not a replacement game engine, not affiliated with the original rights holders.

## Scope
- Preserve the original campaign, combat, input behavior, AI, collision, progression, scripted events and gameplay timing.
- Improve textures, models, environments, materials, lighting, effects and visual animation fidelity.
- Target Windows 11 and GTX 1050 (including the 2 GB variant as conservative baseline). 1080p / 60 FPS is a goal, not a measured result. No mandatory ray tracing.
- Prefer reversible modifications, documented formats and reproducible tooling.

## Start here
Python 3.11+; no third-party dependencies for the initial inventory tool.

```powershell
python tools/inventory.py "D:\Games\Path of Neo" --output local/inventory.json
python -m unittest discover -s tests -v
```

The inventory reads files and produces local metadata, not extracted assets. The original installation is not changed. Keep original game binaries, assets and machine-specific reports outside version control.

## Status
M0: research and tooling bootstrap. No compatibility, rendering, animation or performance claims until tested against a legally obtained installation. See docs/roadmap.md and docs/research.md.

## Developer workflow
See [development runbook](docs/development.md). Run `python -m tools.preflight <game_root> --output local/preflight.json` to combine inventory and static API evidence. The project-specific research skill is in `.agents/skills/path-of-neo-research/`.

The local harness includes tool discovery, explicit Windows launchers, staged hash-verified overlays, capture comparison and frame-time statistics. See [the runbook](docs/development.md) for commands and limitations. Real external tools and game execution require local validation.
