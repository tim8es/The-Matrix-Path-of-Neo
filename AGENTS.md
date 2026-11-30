# Agent instructions

- Remaster, never remake. Preserve gameplay behavior and original timing, including animation events, root motion, hit windows, collision, AI, scripts and save compatibility.
- Treat unknown resource formats as unknown; record byte offsets, version evidence and reproducible experiments before implementing writers.
- Default to read-only analysis. Never mutate the original installation. Use a staged copy, explicit version checks, backups and rollback before runtime patches.
- Keep proprietary game data and local reports out of Git. Use synthetic fixtures in tests. Track provenance and license of third-party code/assets.
- Prefer Python stdlib for tooling; native runtime code only after the executable architecture and graphics API are verified.
- Run unit tests before committing; report tests that were not run. A successful build does not establish visual quality or FPS.
- Capture matched baseline and modified scenes; compare timing, inputs, save/load and performance before accepting any visual change.
- GTX 1050 2 GB is provisional conservative baseline; no mandatory ray tracing. Measure on actual hardware.
- Bootstrap commits on main are allowed for the empty repository. Subsequent experimental changes should use branches and reviewed pull requests.

- For reverse engineering, read `.agents/skills/path-of-neo-research/SKILL.md` and `docs/development.md` before choosing tools.
