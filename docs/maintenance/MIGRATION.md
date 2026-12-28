# Path Migration Map

## Documentation

In-repository links and source references were updated. External bookmarks and
local notes may need the following replacements. The July report was recovered
from `main`; the rest were moved from `sai`.

| Previous path under `docs/` | Current path under `docs/` |
| --- | --- |
| `Rob_Ross_Prototype_v1.md` | [requirements/prototype-v1.md](../requirements/prototype-v1.md) |
| `hardware_run_guide.md` | [guides/hardware-run.md](../guides/hardware-run.md) |
| `painting-workflow-after-calibration.md` | [guides/painting-after-calibration.md](../guides/painting-after-calibration.md) |
| `painting-paths-format.md` | [reference/painting-paths-format.md](../reference/painting-paths-format.md) |
| `painting-executor-motion-translation.md` | [reference/motion-translation.md](../reference/motion-translation.md) |
| `8-11-bag-root-cause-findings.md` | [history/2026-08-11-12-root-cause-findings.md](../history/2026-08-11-12-root-cause-findings.md) |
| `8-11-8-12-remediation-plan.md` | [plans/hardware-remediation.md](../plans/hardware-remediation.md) |
| `kwr75d-force-control-plan.md` | [plans/force-control.md](../plans/force-control.md) |
| `hand-eye-calibration-status.md` | [history/2026-08-06-hand-eye-calibration.md](../history/2026-08-06-hand-eye-calibration.md) |
| `baoshan-hover-run-guide.md` | [experiments/baoshan-hover.md](../experiments/baoshan-hover.md) |
| `baoshan-hover-run-guide_sai.md` | [experiments/baoshan-hover-qualified.md](../experiments/baoshan-hover-qualified.md) |
| `aubo-painting-current-status-2026-07-31.md` | [history/2026-07-31-hardware-status.md](../history/2026-07-31-hardware-status.md) |

## Generated experiments

All twelve files listed in [the manifest](../../output/experiments/manifest.json)
moved from `output/<filename>` to `output/experiments/<filename>`. The JSON bytes
and therefore command indices, geometry, validation metadata and hashes are
unchanged. Update external `paths_file` arguments explicitly; no runtime fallback
or symlink silently selects a moved path.

`robot_path.json`, tracking test fixtures, root curve fixtures and the line-39
reproduction remain at their existing paths. Active instructions now use
profile-local curve outputs when invoking `generate_curve_test.py`.

## Redundant assets and invalid note

| Previous path | Retained equivalent |
| --- | --- |
| `Image_Process/sketch/assets/apple.png` | `Image_Process/assets/apple.png` |
| `Image_Process/sketch/assets/lenna.png` | `Image_Process/assets/lenna.png` |
| `Image_Process/image_to_mondrian/assets/minions.jpg` | `Image_Process/assets/minions.jpg` |
| `Image_Process/image_to_mondrian/assets/sample.jpg` | `Image_Process/assets/sample.jpg` |
| Root file named a single space | `docs/history/archive/notes/performance.txt` |

The four image copies were byte-identical and had no remaining code/config
consumers. CAD duplicates were retained because assembly references can depend
on their locations. Camera calibration defaults and launcher entry points were
also retained.

## Navigation updates

The branch inventory, owner review, organization review and this migration
map moved from the top level of `docs/` to [maintenance](README.md).
The former root `archive/` is now under [history](../history/archive/README.md).
Regenerate the ignored local gallery with `python generate_output_gallery.py`.
