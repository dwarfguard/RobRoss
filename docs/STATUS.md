# Project Status

**Repository assessment: 2026-12-09.** Base: `sai` at
`dcfe1e93a7962aa47826d6ae50072e164ff495fe` (September 20, 2026).
This date describes the code review, not a new hardware test.

## What is established

| Area | Evidence | Interpretation |
| --- | --- | --- |
| Demo baseline | [Prototype specification](requirements/prototype-v1.md) | A4, monochrome, pre-generated pen paths on Aubo i5 |
| July 31 hardware session | [Recovered historical report](history/2026-07-31-hardware-status.md) | A supervised contact artwork was reported successful for that setup; this is not approval of the current build |
| August 11-12 sessions | [Root-cause findings](history/2026-08-11-12-root-cause-findings.md) | RTDE watchdog faults, stale state acceptance with checks disabled, and wall-clock discontinuities were documented |
| Later `sai` source | ROS executor/launch checks, driver-health handling, Chrony host gate, pinned Aubo driver manifest | Implemented controls exist; deployment and end-to-end physical qualification still need evidence |
| Camera calibration | [August 6 calibration note](history/2026-08-06-hand-eye-calibration.md) and [stored records](../eye_in_hand/CALIBRATION_RECORDS.md) | Measurements are specific to the original physical setup; revalidation is required after mount/tool changes |
| Other routes and 525 x 375 mm canvas | Code, configs, and generated experiments | Available software paths; no general hardware approval is inferred |

## Before the next physical session

1. Establish the actual current arm, tool, camera mount, paper size, controller,
   and deployment host. Reconfirm TCP and canvas teaching for that setup.
2. Review [the remediation plan](plans/hardware-remediation.md) against the
   installed driver and trajectory controller. The RobRoss manifest pins an Aubo
   driver, but does not itself import the controller fork described by the plan.
3. Resolve driver/controller identity differences in the preserved Baoshan
   instructions. Use [workspace setup](guides/setup-ros2.md), record exact SHAs,
   and retain the evidence required by the hardware gate.
4. Complete ROS builds, package tests, fake-hardware checks, host timing checks,
   and staged supervised hover/contact qualification. Preserve run artifacts
   outside the tracked reference samples.

The [hardware guide](guides/hardware-run.md) retains the staged procedure. Its
July success narrative must be read in the context of the later August failure
report. No robot motion was performed for this organization work. Unattended
contact is not approved by this assessment.

See [OWNER_REVIEW](maintenance/OWNER_REVIEW.md) for the specific unresolved decisions.
