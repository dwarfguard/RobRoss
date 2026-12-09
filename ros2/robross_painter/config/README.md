# Robot Profiles

| File | Intended role | Default |
| --- | --- | --- |
| `demo_v1_rviz.yaml` | Virtual demo geometry | Motion enabled for simulation |
| `rviz_wall_a4.yaml` | Virtual wall A4 setup | Motion enabled for simulation |
| `rviz_taught_a4.yaml` | Taught RViz example | Motion enabled for simulation |
| `hardware_a4.yaml` | Real-arm A4 template | `dry_run: true` |
| `hardware_4k_landscape.yaml` | Real-arm 525 x 375 mm template | `dry_run: true` |

The organization change corrected the two hardware templates, which previously
said dry-run in prose but contained `dry_run: false`. All other numeric geometry,
limits, and safety switches are preserved. Simulation profiles remain separate.

Copy a hardware template to a session-local file, verify tool geometry, use a
freshly taught `canvas_file`, and pass the mandatory host/qualification gate.
Only the supervising operator enables execution after review. These files do
not certify a machine, tool, camera mount, or controller. See
[current status](../../../docs/STATUS.md) and the
[hardware guide](../../../docs/guides/hardware-run.md).
