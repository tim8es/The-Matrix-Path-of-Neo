# Research log

Status: candidate references, not validated integrations.

- https://github.com/SwatGetmann/MPON_RE — investigate formats, license, and supported operations before reuse.
- https://fusionfix.io/games/thematrixpathofneo/ — inspect compatibility fixes and source/license.
- https://github.com/NVIDIAGameWorks/rtx-remix — investigate compatibility only; ray-traced rendering is not a GTX 1050 baseline.
- https://reshade.me/ — candidate for optional lightweight post-processing; verify API and compatibility.

## Next experiments
1. Inventory a clean PC installation: relative paths, sizes, SHA-256, magic prefixes and candidate PE machine type.
2. Identify version and graphics backend through imports/runtime observation; do not infer it merely from extension or year.
3. Evaluate existing tools against that version. Prefer a lightweight raster path. Keep an unmodified reference installation.
4. Identify one texture and reversible replacement route. Do not touch collision, animation events or simulation.
5. Log evidence, uncertainties, exact commands and reproducibility limits for every experiment.

No original source code, game data, format samples or measurements have been examined in this bootstrap.
