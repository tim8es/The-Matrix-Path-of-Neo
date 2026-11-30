# Roadmap and exit gates

| Milestone | Deliverable | Exit gate |
| --- | --- | --- |
| M0 | Read-only inventory and synthetic tests | Deterministic JSON; no game writes; tests pass |
| M1 | Reference installation fingerprint and graphics API identification | Executable hash and PE architecture; runtime capture confirms graphics API; baseline capture |
| M2 | Texture replacement proof | One reproducible replacement with rollback and unchanged gameplay |
| M3 | Environment/model research | Verified geometry format or interception route; collision and scripts unchanged |
| M4 | Animation research | Verified skeleton/clip/events; visual replacement preserving timing and root motion |
| M5 | One complete mission visual slice | A/B comparison; successful mission completion; original save/load; GTX 1050 performance measurement |
| M6 | Campaign rollout | All mission regressions, installer and rollback, hardware profiles |

## Quality protocol
Capture the same checkpoint, camera, resolution and settings before/after. Save frame-time traces (median, p95, p99), VRAM usage and screenshots. Test combat, input, hit timing, scripted encounters, checkpoint reload and mission transitions. Aim for 1080p/60 FPS; retain a 30 FPS fallback only if pacing is correct. No unconditional uncapping of the original game until timing is checked.

## Current blocker
No game installation or runtime capture available. M1-M6 remain unverified.
