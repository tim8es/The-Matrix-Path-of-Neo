# Development runbook

## Scope and readiness
Repository readiness means agents can reproduce tests, perform read-only local inventory, classify PE binaries, validate DDS, follow research and review protocols. It does NOT mean a working graphics mod, proven game compatibility, or complete tools installed.

## Windows setup
Install Git and Python 3.11+ from trusted sources. From repository root:
```powershell
python -m unittest discover -s tests -v
python -m tools.preflight "D:\Games\Path of Neo" --output local/preflight.json
```
Use your actual game path. Output is exclusive (use a new filename for each run). Exit 0 means candidate executable found and no analysis errors; 1 means incomplete research; 2 means command or IO failure. No runtime confirmation. Reports contain filenames/hashes and stay local.

## Tool selection (install manually as needed)
- Ghidra + supported JDK: native static analysis. https://github.com/NationalSecurityAgency/ghidra/blob/master/Ghidra/RuntimeScripts/support/analyzeHeadlessREADME.md
- x32dbg/x64dbg: select matching executable architecture, only in staged game process. https://x64dbg.com/
- apitrace: candidate for D3D9; RenderDoc: supported modern APIs, not a D3D9 capture tool. Check actual backend. https://github.com/apitrace/apitrace https://renderdoc.org/
- PresentMon: frame timing; test actual game/hardware. https://github.com/GameTechDev/PresentMon
- Blender and DirectXTex: asset workflows after formats are confirmed. https://www.blender.org/ https://github.com/microsoft/DirectXTex
- Texture Toolkit / Fusion Fix: candidates only, verify license, version, game compatibility separately.

No automatic installation, third-party executable execution, or binary patching is performed by preflight. For local Codex, the project skill is in .agents/skills/path-of-neo-research/SKILL.md; AGENTS.md points to it.

## Research record
Use docs/templates/experiment.md for each experiment. Keep local captures and proprietary inputs ignored. Share only sanitized conclusions or permitted evidence.

## Definition of done for changes
- Link issue and dependency gates; include evidence and scope.
- Add synthetic negative tests for parsing and file operations; CI must pass on Windows and Linux.
- Runtime changes require staged-copy rollback, matching baseline and modified captures, mission regression and frame-time/VRAM measurements.
- Do not claim 60 FPS or improved animations until observed on target hardware.
