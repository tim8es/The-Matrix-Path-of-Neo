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


## Local harness commands (Windows)
From the repository root, using a trusted local checkout. Use Windows PowerShell 5.1 for screen capture. Review all tools and scripts before running.
~~~powershell
.\scripts\bootstrap.ps1
# Optional, explicitly installs common packages using winget; not run by CI.
.\scripts\bootstrap.ps1 -InstallCommon
# Restart terminal after installation if required.
Copy-Item config/tools.example.json local/tools.json
# Edit local/tools.json to actual installed paths; delete uninstalled entries.
python -m tools.doctor --config local/tools.json --require git ghidra blender
~~~
Create local/ before copying. Bootstrap does not install specialist tools, Ghidra JDK, drivers, MCP or the game. Package availability and install behavior must be verified on the local machine. Doctor discovers paths, not versions or working integrations.

~~~powershell
.\scripts\ghidra-headless.ps1 -Headless C:\tools\ghidra\support\analyzeHeadless.bat -Executable 'D:\Games\Path of Neo\Matrix3.exe' -ProjectDirectory local/ghidra -ProjectName matrix3
.\scripts\blender-headless.ps1 -Blender 'C:\path\blender.exe' -Script 'local\reviewed_asset_script.py'
~~~
The Blender launcher requires an explicitly supplied, reviewed script; no asset conversion script exists until formats are established. Ghidra writes a project, not the imported executable. Keep projects outside the entire original game tree; provide the exact version of the game and required Ghidra/JDK combination. Neither launcher has been executed against real external tools in CI.

## Staged overlay and rollback
Use a trusted, static original tree and payload, no concurrent writers or untrusted filesystem entries. Do not include personal files. Build a manifest using SHA-256 of each exact original and payload file; null original hash means a new file. See config/overlay.example.json for schema only (placeholder hashes, not a real package).
~~~powershell
python -m tools.stage_overlay 'D:\Games\Path of Neo' local/payload local/overlay.json 'D:\Games\PoN-stage-001'
.\scripts\launch-stage.ps1 -Stage 'D:\Games\PoN-stage-001' -Executable Matrix3.exe
~~~
Output parent must exist; destination must not exist. ASCII Windows-safe relative paths only, no links/junctions, no deletion operations. A failed copy is not launchable while its incomplete marker exists. Rollback means switching to an untouched original or previous verified stage, not editing files in place. Stage tool validates manifest targets, not the entire baseline against a known retail release; it cannot prevent external save/config writes by the running game or concurrent filesystem mutation. Verify save paths and back up save data before launching. The launcher checks the marker, not provenance of arbitrary directories; use only stages created by this tool.

## Visual and performance checks
~~~powershell
.\scripts\capture-screen.ps1 -Output local/baseline.bmp -DelaySeconds 5
.\scripts\capture-screen.ps1 -Output local/modified.bmp -DelaySeconds 5
python -m tools.capture_compare local/baseline.bmp local/modified.bmp
python -m tools.frame_benchmark local/baseline.csv local/modified.csv --column MsBetweenPresents
~~~
Capture the primary screen only, with the game in foreground and no sensitive content visible; use a matched checkpoint and identical display settings. Keep BMP files local. Exclusive fullscreen capture may fail or show black; switch to windowed mode if possible. Pixel difference is not a quality score: an agent must inspect both images and compare composition, materials, edge artifacts, UI, animation and lighting. For motion, collect matched clips and check hit events and timings. Record VRAM with compatible monitoring tools.
Export a single game process/swap chain frame-interval CSV from PresentMon using the installed version's help; verify units and column name (MsBetweenPresents is an example, not a universal schema). No auto filtering, warmup removal or workload validation is performed; collect equivalent runs before comparing. A p95 threshold alone is not proof of 60 FPS. Manual playthrough and target-device profiling remain required.
