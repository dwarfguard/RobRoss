# Stored Calibration Records

These files are retained at their original paths because scripts use default
filenames and mounts/resolutions cannot be inferred from a cleanup.

| Files | Role | What must be reconfirmed |
| --- | --- | --- |
| `camera_calib.json`, `camera_calib_d405.json`, `camera_calib_d435.json` | Intrinsic-camera records | Camera model/serial, capture resolution and calibration method |
| `eye_in_hand_calib.txt` | Stored `T_ee_cam` transform | Same camera/flange mount and convention; revalidate after mount changes |
| `eye_in_hand_calib_data.npz` | Original calibration samples | Session identity and sampling assumptions; preserve with the transform |
| `canvas_calibration_eih_1.yaml` through `_3.yaml` | Stored taught/detected canvas examples | Actual current canvas pose/dimensions and TCP; not reusable generically |
| `markers/`, `chessboard.png` | Printable calibration targets | Print scale and measured black-border marker size |

The [August 6 note](../docs/history/2026-08-06-hand-eye-calibration.md) reports
mean translation consistency of 2.23 mm and mean rotation consistency of 0.74
degrees for the original setup. Those reported values were not remeasured here.

For a new session, record UTC time, robot/camera serials, source revisions,
image resolution, target dimensions, tool geometry, calibration command, raw
samples, output hashes, and review result together. Use session-local output
paths rather than overwriting reference records.
