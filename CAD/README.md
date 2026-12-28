# CAD Assets

SOLIDWORKS sources were created with **2025 SP5.0**. Preserve the complete
directory layout: assemblies can refer to sibling, parent and COTS part files.
Duplicate-looking parts have not been consolidated or renamed.

| Group | Entry points / revisions | Interpretation |
| --- | --- | --- |
| Canvas holders | `prototypes/canvas_Holder/version_1/Canvas_V1.SLDASM`, `version_2/Canvas_V2.SLDASM`, `version_3/Tray_Assembly.SLDASM` | Three retained designs; highest number does not establish which is installed |
| Paint holder | `prototypes/paint_Holder/version_1/Paint_Holder.SLDASM` | Earlier paint hardware |
| Marker holder | `prototypes/paint_Holder/Marker ver/Full_Assembly.SLDASM`, `1_Unit.SLDASM` and `Marker ver.zip` | Source plus bundled archive; archive may contain distinct references, so retained |
| Claw | `prototypes/robo_Claw/Claw_Assembly.SLDASM`, `V2+V3/Claw_Assembly_V2.SLDASM`, `_V3.SLDASM`, `_V4.SLDASM`, `V5/Claw_Assembly_V5.SLDASM` | Several generations; installed design needs owner identification |
| Camera holder | `prototypes/camera_holder/angle-120/`, `angle-135/`, `robot_cam_holder.SLDPRT` | Angle variants plus the two additive camera-holder files recovered from `main` commit `6237aa0` |
| Easel | `prototypes/easel_Holder/` | SOLIDWORKS, DWG, STEP and STL material |
| Purchased parts | `COTS/` | Preserve part copies used by assembly references |
| Print exports | `STL/` | `Testing_Marker`, two angle variants and `robot_cam_holder`; check revision/units before printing |

Shared `prototypes/canvas_Holder/Canvas.SLDPRT` must remain accessible to the
versioned assemblies. The owner must confirm the installed revision, missing
references, print orientation and mechanical fit in SOLIDWORKS/on the hardware.
No CAD assembly was opened or declared mechanically validated during cleanup.
