# Owner Review Required

These are evidence gaps or product decisions, not requests to repeat this cleanup.
The repository is organized around the documented A4 baseline while they remain open.

| Priority | Decision / missing evidence | What was done | Owner action |
| --- | --- | --- | --- |
| 1 | Attribution and media | Linked robotics contributions and credited mechanical design separately | Confirm collaborator names, image rights and internship publication terms before adding session photos or recordings |
| 1 | Current physical qualification | Preserved later safety/timing code, separated dated success and failure reports, made hardware templates dry-run | Identify the current host/build and provide post-remediation test results; repeat supervised qualification if absent |
| 1 | Driver/controller provenance | Kept manifest pinned at `cfd70d5`; flagged Baoshan variant's `71996f8` driver and upstream `81284e1` controller expectations | Choose the tested driver/controller pair, controller fork and immutable revision; update manifest/provenance together after tests |
| 1 | Tool/canvas/camera state | Preserved measurements and file paths; added calibration provenance | Confirm physical mount and TCP, camera resolution, marker sizes and canvas; re-teach/recalibrate on changes |
| 2 | Canonical development branch | Used `sai` as requested; left protected branches intact; catalogued all branch heads | Review this PR into `sai`; later decide whether `main` should catch up or the default branch should change |
| 2 | Unmerged AI/sketch/webapp work | Linked `AI-Powered-Sketch-Generation` at `ad870c5`; did not overwrite newer safety work | Decide which features to retain; integrate with a dedicated conflict review and route/web tests |
| 2 | Demo scope | Kept A4 monochrome as baseline and labeled 525 x 375 mm/color/AI as extensions | Confirm whether the next milestone is A4, larger-canvas sketching, or a different demo |
| 2 | Experimental path provenance | Moved 12 ad hoc JSON paths under `output/experiments/`, preserved bytes and SHA-256 values | Identify generating configs, seeds, source-image rights, intended canvas and any real run evidence before promoting a path |
| 2 | CAD revision actually installed | Indexed v1-v3 canvas designs, claw versions and exports without moving assembly dependencies | Identify the installed assembly and export revision; open/resolve assemblies in SOLIDWORKS, verify print fit |
| 2 | Image/dependency licensing | Preserved existing samples; no repository-wide license invented | Confirm rights for sample images and project code/CAD/firmware. `package.xml` says MIT, but a root license grant is absent |
| 3 | Calibration record policy | Kept original files in place and documented their limited scope | Choose a home for future immutable session data; record serials, timestamps, revision and hashes |
| 3 | Force-control proposal | Moved to plans and labeled unimplemented/unqualified | Decide whether KWR75D work is needed; qualify controller capabilities and hardware before implementing contact control |
| 3 | Firmware wiring and servo model | Kept operational and diagnostic sketches separate | Confirm deployed board/servo/RS485 wiring, compile and bench-test before flashing |
| 3 | Old contributor/backup branches | Recorded unique commits and preserved every branch | Review unique work and collaborator intent before deleting or merging branches |

## Suggested review order

Review [the change report](ORGANIZATION_REVIEW.md), inspect the two dry-run
default changes, approve the path migration, then resolve the first three
hardware rows before any physical run. No auto-merge or branch deletion is
part of the default completion path.
