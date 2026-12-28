# robross_painter

ROS 2 and MoveIt adapter for RobRoss path files. It supports Aubo i5
fake-hardware testing in RViz and calibrated real-arm operation.

## Documentation

| Document | Purpose |
| --- | --- |
| This README | Build context, RViz workflow, and canvas teaching |
| [Configuration reference](REFERENCE.md) | Profiles, parameters, collision model, and motion checks |
| [Hardware run guide](../../docs/guides/hardware-run.md) | Required real-arm procedure and abort rules |
| [Path format](../../docs/reference/painting-paths-format.md) | Canvas coordinates and command schema |

Follow the [ROS workspace guide](../../docs/guides/setup-ros2.md) for import and build instructions. This package is built from
`RobRoss/ros2/robross_painter` as a normal colcon package alongside the Aubo
driver and MoveIt configuration.

## Path Execution

The executor converts canvas-space commands into pen-tip poses:

| Command | Behavior |
| --- | --- |
| `select_tool`, `dip_paint` | Logged no-op for the pen prototype. |
| `move_to` | Pen-up travel; the first move uses nearby joint-space IK. |
| `lower_tool` | Straight motion along the canvas normal to contact. |
| `paint_stroke` | Straight contact motion. |
| `paint_path` | One continuous contact trajectory through every polyline point. |
| `lift_tool` | Straight retreat along the canvas normal. |

Canvas coordinates are in millimeters from the paper's top-left, with `x`
right and `y` down. The canvas may be horizontal, vertical, or slanted. Its
calibrated frame maps those coordinates into `base_link`; tool-offset settings
then convert pen-tip targets into `ee_link` targets.

## Safety Model

Before any motion, the node preflights the whole `painting_paths.json`: it
checks every command's structure **and** simulates the pen-state machine over
the command list (`move_to` only with the pen up, `lower_tool`/`lift_tool` only
after a `move_to` has positioned the pen, `paint_stroke`/`paint_path` only with
the pen down, and the file must end with the pen up). A malformed sequence is
rejected up front instead of aborting partway through — after the arm has
already moved and lowered the pen. Unknown command types are forward-compatible:
they pass preflight and are skipped with a warning during execution (the file is
not rejected), matching the path-format validator.

Before execution, the node adds the configured ground, canvas backing, and claw
collision geometry. It then applies these fail-closed checks:

- fresh measured joint state before motion and after execution;
- current-state-seeded IK for a nearby first approach;
- configured elbow-family limits at startup and along every trajectory;
- bounded goal displacement, total travel, and sample steps for guarded joints;
- tighter guarded-joint travel while lowering, painting, or lifting;
- Cartesian jump detection and, when enabled, post-retiming pen-tip path
  validation, with independently configurable tangential, canvas-normal, and
  orientation checks;
- Cartesian trajectories sent position-only at the controller period
  (`controller_sample_dt`), so the controller's linear interpolation matches
  exactly what the validator checked;
- MoveIt bounds and collision checks at interpolated trajectory samples;
- optional endpoint settling after execution (below), then a mandatory one-shot
  collision check on the fresh measured pose.

### Endpoint settling

MoveIt reporting a trajectory "complete" only means the command stream finished;
the measured `/joint_states` feedback trails the commanded setpoint by roughly
88–120 ms on this arm, so the first post-completion sample can still show the arm
moving toward the target. When endpoint settling is enabled, every move (pen-up
and pen-down alike, in the single `executeTrajectory` path) waits for the arm to
reach **and hold** the planned endpoint at rest before it is accepted.

On every fresh feedback sample the executor checks, together: the measured
endpoint is within tolerance (joint angle, pen-tip position and orientation),
the maximum joint speed is below `endpoint_settle_velocity_tolerance`, and the
feedback is fresh (finite position **and** velocity, no larger than
`endpoint_settle_sample_max_age` old). The move settles only when all three hold
continuously for `endpoint_settle_dwell` and across at least the derived minimum
number of samples (`ceil(dwell / controller_sample_dt) + 1`). A stop at the wrong
location (stationary but out of tolerance) and a right-location fly-through (in
tolerance but still moving) therefore both fail to settle. Missing velocity
feedback fails closed.

Every conformance criterion has an independent switch:
`cartesian_deviation_check_enabled`,
`cartesian_normal_deviation_check_enabled`,
`cartesian_orientation_deviation_check_enabled`,
`execution_joint_error_check_enabled`, `execution_tip_error_check_enabled`, and
`execution_tip_orientation_error_check_enabled`. Disabled Cartesian criteria do
not reject a retimed path. Disabled execution criteria do not participate in
endpoint qualification. All six criteria and `endpoint_settle_enabled` default
to `true` in the executor and every shipped profile. The per-joint endpoint limit is
`max_execution_joint_error_deg`.

`endpoint_settle_enabled=false` removes the stationary-velocity and continuous
dwell wait. The executor instead obtains one fresh sample after MoveIt reports
completion and applies each enabled execution error check once. Model bounds,
elbow posture, fresh position feedback, and the final collision check remain
mandatory. Thus execution error switches remain independent of settling.

On physical hardware, the AUBO driver also checks the underlying 200 Hz RTDE
source rather than ROS publication time alone. If no new RTDE state packet
arrives within `rtde_state_max_age` (driver launch default `0.05` s), it latches
a hardware fault, invalidates velocity feedback, and disables further ServoJ
writes until the driver is restarted. This prevents ros2_control from
republishing cached state as qualifying settle samples. Keep this driver limit
at or below `endpoint_settle_sample_max_age`.

When settling is enabled, the motion kind selects its budget and recovery:
contact moves (lowering, painting) use the shorter
`endpoint_settle_contact_timeout`. If the arm does not settle within the budget
the move **fails closed** (an endpoint-validation failure — the motion itself
already completed): the executor commands a hold, logs the last and best
measured samples, and stops the sequence. For a contact move it then attempts a
bounded straight retreat, but only after a short recovery-stabilization wait
confirms fresh, low-speed feedback; if the arm is still moving or feedback is
stale it refuses the autonomous retreat and escalates (operator / protective
stop required). Pen-up failures hold and require operator recovery.

The executor does not move through an automatic home pose, leave the configured
elbow band, or retry an unconstrained IK goal. A pre-submission
`jump_limited` failure on a `paint_path` is the only exception to immediate
abort: after a verified straight retreat, the executor may move pen-up to a
bounded, collision-checked IK posture whose lowering and complete stroke both
pass the normal jump filter. It retries once, preferring the original direction
and optionally drawing the identical polyline in reverse. Execution or
post-execution failures, failed retreats, and every other failure
classification remain non-recoverable.

### Cartesian failure diagnostics

Set `cartesian_failure_artifact_dir` to an existing writable session directory.
When a Cartesian request is partial, the executor captures the exact start
state and EE waypoints in memory. A failed pen-up travel is classified before
the executor attempts its existing collision-checked joint-space fallback. All
other failures abort the command and perform the normal retreat first. Only
after a successful retreat (or when no retreat is needed) does the executor
submit two additional planning-only requests: one with the relative joint-jump
filter disabled, and one with both jump and collision checks disabled. Those
trajectories are summarized and discarded; they are never retimed or passed to
an execution API. If retreat fails, the probes are skipped.

The resulting JSON records the normal/no-jump/no-jump-no-collision fractions,
classification, exact request, and owned planning-scene boxes. The
classification distinguishes jump-limited, collision-limited, mixed, and
IK/kinematic evidence; it is diagnostic evidence rather than permission to
weaken a safety limit. Automatic recovery never executes either no-jump probe;
it generates new candidates that must pass the configured nonzero jump limit.

For an offline request template, run the executor with fake hardware and a
`dry_run: true` profile, then request one command index:

```bash
mkdir -p /tmp/robross_cartesian_probe
ros2 launch robross_painter paint.launch.py \
  paths_file:=$ROBROSS_REPO/output/robot_path.json \
  calibration_file:=<dry-run-profile.yaml> \
  canvas_file:=$HOME/canvas_hover_20mm.yaml \
  cartesian_failure_artifact_dir:=/tmp/robross_cartesian_probe \
  cartesian_capture_command_index:=157
```

Extract the joint samples bracketing command 157 from an existing bag. These
samples are explicitly marked approximate because a bag cannot identify the
exact sample consumed internally by the executor:

```bash
ros2 run robross_painter extract_cartesian_probe_seeds.py \
  <bag-directory> /tmp/robross_cartesian_probe/seeds \
  --command-index 157 --sample-radius 2
```

With `move_group` running, replay the captured request repeatedly without a
driver or trajectory controller:

```bash
ros2 launch robross_painter cartesian_path_probe.launch.py \
  recorded_request_file:=<cartesian_request_...json> \
  start_state_file:=<command_157_seed_...json> \
  confirm_isolated_move_group:=true \
  repetitions:=100
```

The probe contains no MoveIt execution/action client. Exit status is `0` only
when every normal request completes, `1` for consistently partial normal
results, `2` for invalid setup/artifacts, and `3` when classifications vary.
Run it only against a dedicated `move_group` with no hardware executor or other
planning clients. It restores the owned ground/backing/claw objects before
exiting, but the isolation requirement prevents concurrent scene races.

See [REFERENCE.md](REFERENCE.md) for the exact controls. Do not weaken a safety
limit merely to make a rejected trajectory execute.

## Calibration Profiles

| Profile | Use |
| --- | --- |
| `config/rviz_wall_a4.yaml` | Default fake-hardware A4 wall. Simulation only. |
| `config/rviz_taught_a4.yaml` | Fake-hardware tests with a taught canvas on any plane (slanted, ground). No ground collision plane, auto-sized backing patch, relaxed base-axis guards. Simulation only. |
| `config/demo_v1_rviz.yaml` | Fake-hardware horizontal-paper setup. Carries the same tool/claw geometry as `hardware_a4.yaml`. |
| `config/hardware_a4.yaml` | Dry-run real-arm template for any taught surface. Its seed geometry must be measured before contact; copy measured tool geometry to all three RViz profiles above so the four stay identical. |
| `config/hardware_4k_landscape.yaml` | Dry-run real-arm template for a taught 525 x 375 mm landscape sheet. Uses auto-sized backing and the same conservative motion guards as the A4 hardware profile. |

`paint.launch.py` defaults to `rviz_wall_a4.yaml`. Never use that default on a
real arm. A real-arm launch must explicitly pass both `calibration_file` and a
taught `canvas_file`. The launch fails before starting the executor if any
supplied file is missing or if the calibration/canvas YAML has the wrong role.

## Run In RViz

Generate the path files first by following the
[Mondrian pipeline guide](../../Image_Process/mondrian/README.md). From the
colcon workspace root:

```bash
colcon build --packages-select robross_painter
```

Each terminal below is opened at the workspace root. Source the workspace in
every terminal, and export `ROBROSS_REPO` in each terminal that references it
(Terminal 3 and the real-arm dry run):

```bash
source install/setup.bash
export ROBROSS_REPO=$PWD/src/RobRoss
```

Terminal 1, start fake controllers. The `aubo_ros2_driver` and
`aubo_moveit_config` packages come from the Aubo fork imported through
`ros2/robross_aubo.repos` during the [workspace setup](../../README.md):

```bash
ros2 launch aubo_ros2_driver aubo_control.launch.py \
  aubo_type:=aubo_i5 \
  use_fake_hardware:=true
```

Terminal 2, start MoveIt and RViz:

```bash
ros2 launch aubo_moveit_config aubo_moveit.launch.py aubo_type:=aubo_i5
```

Terminal 3, run the full artwork with the default virtual wall
(`config/rviz_wall_a4.yaml`):

```bash
ros2 launch robross_painter paint.launch.py \
  aubo_type:=aubo_i5 \
  paths_file:=$ROBROSS_REPO/output/demo_v1_a4_pen/painting_paths.json
```

Use `output/demo_v1_a4_pen/test_line_paths.json` instead for the 50 mm line, or
`output/demo_v1_a4_pen/curve_test_paths.json` for the post-contact curves and corners test.
Add an RViz `Marker` display on `robross_markers` to see the paper outline and
completed strokes.

For the horizontal-paper simulation, pass the legacy profile as an extra
argument to the Terminal 3 launch:

```bash
ros2 launch robross_painter paint.launch.py \
  aubo_type:=aubo_i5 \
  paths_file:=$ROBROSS_REPO/output/demo_v1_a4_pen/painting_paths.json \
  calibration_file:=$(ros2 pkg prefix robross_painter)/share/robross_painter/config/demo_v1_rviz.yaml
```

## Teach The Pen-Tip TCP (Pin Calibration)

The `tool_offset_xyz` / `tool_offset_rpy` in the calibration profiles set where
the pen tip is relative to `ee_link`. A hand-measured value is only good to a
millimetre or two; `teach_tcp.py` measures it properly with a **sharp
calibration pin** using the classic pivot ("N-point") method, and every taught
canvas and stroke depends on it — so do this **before** teaching the canvas, and
redo it after any pen or claw change.

Bring up the real stack and release the position controller exactly as in *Teach
A Real Canvas* below (the node only needs live `base_link -> ee_link` TF; it
needs no tool offset and no `move_group`). Then, with a sharp pin clamped
rigidly and pointing up inside the arm's reach:

```bash
ros2 run robross_painter teach_tcp.py --ros-args \
  -p output_file:=$HOME/tcp_calibration.yaml

# Second terminal: the same sub-millimeter nudge helper used for the canvas.
ros2 launch robross_painter teach_nudge.launch.py aubo_type:=$AUBO_TYPE
```

**Part A — tip position.** Touch the pen tip to the pin tip from **four or more
widely varied wrist orientations** (freedrive to hover, then `~/nudge_in` to
just-touch — same doctrine as the canvas). Record each, and reorient the wrist a
lot between touches (near-identical orientations make the solve ill-conditioned):

```bash
ros2 service call /teach_tcp/record_tip std_srvs/srv/Trigger
ros2 service call /teach_tcp/solve std_srvs/srv/Trigger   # check the tip scatter
```

`~/solve` prints the tip-scatter RMS; keep adding varied touches until it is
below `residual_warn_mm` (default 0.7 mm).

**Part B — pen axis** (`tool_offset_rpy`), optional but recommended if the pen
sits angled in the claw. Primary method: with the tip on the pin, hold the pen
**plumb** (a claw/barrel flat against a small bubble level) and call
`~/record_axis_vertical` a few times. Higher-accuracy alternative if you have a
second identifiable point on the pen centerline: run a second pivot on it with
`~/record_axis_point` (beware touching the side of a bare barrel — that offsets
by its radius). With neither, the axis stays `[0, 0, 0]` (pen parallel to ee +Z).

```bash
ros2 service call /teach_tcp/record_axis_vertical std_srvs/srv/Trigger
ros2 service call /teach_tcp/save std_srvs/srv/Trigger
```

`~/save` writes a `painting_executor` parameter fragment with the measured
`tool_offset_xyz` / `tool_offset_rpy` and a report (touch count, scatter, pin
point, axis tilt). Then:

1. Copy both values into all four calibration profiles (`hardware_a4.yaml`,
   `rviz_wall_a4.yaml`, `rviz_taught_a4.yaml`, and `demo_v1_rviz.yaml`) so they
   stay identical — every profile shares the one measured tool geometry.
2. **Re-pick `tool_spin_deg`** by eye for claw/cable clearance (it is a separate
   clearance choice, not calibrated here).
3. **Re-teach the canvas** — any existing `canvas_calibration.yaml` was recorded
   with the old offset and is now stale.

Other services: `~/record_axis_point`, `~/clear` (reset all touches).

## Teach A Real Canvas

Complete the [hardware run guide](../../docs/guides/hardware-run.md) in order; this section only
documents the teaching tool.

1. Calibrate the robot model as described by the maintained Aubo driver.
2. Create a working copy of `hardware_a4.yaml`, re-verify the measured values, and keep
   `dry_run: true` for the initial full-artwork plan:

```bash
test -f "$HOME/hardware_a4.yaml" || \
  cp "$(ros2 pkg prefix robross_painter)/share/robross_painter/config/hardware_a4.yaml" \
  "$HOME/hardware_a4.yaml"
grep -n "dry_run: true" "$HOME/hardware_a4.yaml"
```

The calibration command creates `aubo_i5_calibrated.urdf`. Rebuild
`aubo_description`, then use the corresponding model name in every launch:

```bash
cd ~/robross_aubo_ws
python3 src/aubo_ros2_driver/aubo_description/scripts/calibrate_urdf_dh.py \
  --robot-model aubo_i5 \
  --robot-ip <robot-ip>
colcon build --packages-select aubo_description
source install/setup.bash
export AUBO_TYPE=aubo_i5_calibrated
```

Using `aubo_i5` after calibration silently selects the stock, uncalibrated
model. The control, MoveIt, and painter launches must all receive the same
`aubo_type:=$AUBO_TYPE` value.

Start the real stack in separate terminals before teaching or painting:

```bash
# Terminal 1
source ~/robross_aubo_ws/install/setup.bash
export AUBO_TYPE=aubo_i5_calibrated
ros2 launch aubo_ros2_driver aubo_control.launch.py \
  aubo_type:=$AUBO_TYPE robot_ip:=<robot-ip> use_fake_hardware:=false \
  controllers_file:=aubo_controllers_125hz.yaml servoj_time:=0.008
# controllers_file/servoj_time now default to this 125 Hz / 0.008 s pair, so
# the two args above are optional. The 200 Hz / 0.005 s pair is disqualified.

# Terminal 2
source ~/robross_aubo_ws/install/setup.bash
export AUBO_TYPE=aubo_i5_calibrated
ros2 launch aubo_moveit_config aubo_moveit.launch.py aubo_type:=$AUBO_TYPE
```

3. Start the real driver with `aubo_type:=$AUBO_TYPE`, then release its
   position controller before enabling pendant freedrive. This keeps the
   joint-state broadcaster and TF active while stopping servo-position
   commands:

```bash
ros2 control switch_controllers \
  --deactivate joint_trajectory_controller --strict
ros2 control list_controllers
```

Confirm that `joint_trajectory_controller` is `inactive` and
`joint_state_broadcaster` remains `active`. Then run the teaching node with
the exact measured tool offset from that hardware profile and the intended
pen preload as `plane_bias_mm`, plus the nudge helper in another terminal
(it needs the Terminal 2 `move_group` and reports "ready" once connected):

```bash
ros2 run robross_painter teach_canvas.py --ros-args \
  -p tool_offset_xyz:="[<x>, <y>, <z>]" \
  -p canvas_width_mm:=210.0 \
  -p canvas_height_mm:=297.0 \
  -p plane_bias_mm:=1.0 \
  -p output_file:=$HOME/canvas_calibration.yaml

# Second terminal: sub-millimeter approach steps along the pen axis. Launch
# (not `ros2 run`) so its MoveGroupInterface gets the robot_description/SRDF;
# aubo_type must match the running stack.
ros2 launch robross_painter teach_nudge.launch.py \
  aubo_type:=$AUBO_TYPE \
  tool_offset_rpy:="[<r>, <p>, <y>]"
```

Teach at **just-touch**: the recorded point is the free-length virtual pen
tip, so any spring compression at record time pushes the taught plane that
far behind the paper — the drawing preload is applied in software by
`plane_bias_mm` instead (see the hardware run guide, Step 4). Touch the **physical
paper corners**, not the artwork-margin corners. Keep the current 1.0 mm bias
for the demonstrated supervised setup; do not increase preload to hide tracking
error. For each corner:

1. Enable pendant freedrive and bring the pen tip to hover a few mm off
   the corner, roughly perpendicular to the paper — the i5's freedrive
   breakaway force is too high for accurate millimeter motions, so stop
   there.
2. Disable freedrive and reactivate the controller
   (`ros2 control switch_controllers --activate joint_trajectory_controller
   --strict`). Before the first corner only, verify the nudge direction
   well clear of the paper: `~/nudge_out` must move the pen away from it.
3. Step the pen in until the pen body **first visibly moves** relative to
   the claw — that is the paper surface at zero compression; stop there:

   ```bash
   ros2 service call /teach_nudge/nudge_in std_srvs/srv/Trigger
   ros2 param set /teach_nudge nudge_step_mm 0.2   # finer steps for the last mm
   ```

4. Record the corner (hands are already off the arm; each record averages
   the pen tip over the last second and is rejected if the arm was still
   moving — wait and call it again).
5. `~/nudge_out` a few steps to clear the paper, deactivate the controller
   again, and freedrive to the next corner.

Record all four corners, then ~5-9 interior sample points (same just-touch
procedure) spread across the paper — a rough 3×3 (center, mid-edges, quarter
points):

```bash
ros2 service call /teach_canvas/record_top_left std_srvs/srv/Trigger
ros2 service call /teach_canvas/record_top_right std_srvs/srv/Trigger
ros2 service call /teach_canvas/record_bottom_left std_srvs/srv/Trigger
ros2 service call /teach_canvas/record_bottom_right std_srvs/srv/Trigger
ros2 service call /teach_canvas/record_sample std_srvs/srv/Trigger   # repeat x5-9
ros2 service call /teach_canvas/save std_srvs/srv/Trigger
```

`save` writes `canvas_origin_xyz` (the top-left corner pushed `plane_bias_mm`
behind the paper along the canvas normal), `canvas_quat_xyzw`, measured
`taught_canvas_width_mm` / `taught_canvas_height_mm`, and
`canvas_z_correction_coeffs`. All four corners feed the least-squares plane fit
(so no single noisy corner tips the plane); the interior samples fit a smooth
quadratic Z-correction surface that is **recorded as a flatness diagnostic
only — the executor does NOT apply it during motion**
([the current status](../../docs/history/2026-07-31-hardware-status.md) retains the decision not to
apply position-dependent Z compensation; the executor always uses the flat
taught plane). The fit measures the reach-dependent, non-planar contact error a
single plane cannot represent. `save` reports the out-of-plane error before
and after the fitted surface,
warns above `flatness_warn_mm` (0.3 mm), and **refuses** above
`flatness_refuse_mm` (0.6 mm — add interior samples or re-teach). It still warns
when bottom-right lies more than 2 mm from where the other three predict it.
Re-teach if the reported dimensions differ materially from A4 or any warning
appears.

For the 525 x 375 mm landscape sheet, use the physical top-left corner and
teach x across the 525 mm edge and y down the 375 mm edge:

```bash
ros2 run robross_painter teach_canvas.py --ros-args \
  -p tool_offset_xyz:="[<x>, <y>, <z>]" \
  -p canvas_width_mm:=525.0 \
  -p canvas_height_mm:=375.0 \
  -p plane_bias_mm:=1.0 \
  -p output_file:=$HOME/canvas_4k_landscape.yaml
```

When `canvas_file` contains measured dimensions, `paint.launch.py` compares
them with the path JSON and warns when either differs by more than 5 mm. The
warning is intentionally non-blocking; investigate and re-teach rather than
ignoring it. Existing canvas files without measured dimensions remain valid.

Disable freedrive on the pendant before returning control to ROS, then
reactivate the trajectory controller. The driver resumes from the measured
joint pose rather than the pre-teach command pose:

```bash
ros2 control switch_controllers \
  --activate joint_trajectory_controller --strict
```

The driver rejects controller activation while freedrive is still enabled.
Never attempt to use freedrive while `joint_trajectory_controller` is active.

First dry-run the **complete artwork** with the reviewed hardware profile and
taught canvas:

```bash
ros2 launch robross_painter paint.launch.py \
  aubo_type:=$AUBO_TYPE \
  calibration_file:=$HOME/hardware_a4.yaml \
  canvas_file:=$HOME/canvas_calibration.yaml \
  paths_file:=$ROBROSS_REPO/output/demo_v1_a4_pen/painting_paths.json
```

For the larger landscape sheet, substitute
`hardware_4k_landscape.yaml`, `canvas_4k_landscape.yaml`, and the preadjusted
525 x 375 mm path JSON. Every command must plan successfully. An unreachable
edge, partial Cartesian path, collision, or guarded-joint rejection means the
sheet must be repositioned; do not weaken a safety limit to make it pass.

Dry-run success alone does not authorize contact. The July 31 stationary, repeated-hover, and
supervised-contact evidence is recorded in
[the current status](../../docs/history/2026-07-31-hardware-status.md). Follow the
[hardware run guide](../../docs/guides/hardware-run.md), Step 5.5, on a new setup and after relevant
source, calibration, tool, or motion-profile changes. Only after that succeeds should a reviewed
profile set `dry_run: false` and run `output/demo_v1_a4_pen/test_line_paths.json` at the preflight
speeds with an operator on the e-stop. Unattended contact remains unapproved.

## Offline Tracking-Bag Analysis

`scripts/analyze_tracking_bag.py` is a read-only remediation and debugging tool.
It never initializes ROS, creates a node, publishes, or replays a bag. Its
default report inventories the available evidence and checks for driver faults,
RTDE source-health failures, malformed/non-finite or frozen feedback, commands
started after a fault, post-execution joint-space fallback, ServoJ failures, and
wall-clock discontinuities.

```bash
ros2 run robross_painter analyze_tracking_bag.py <bag_dir> \
  --servoj-calls-csv <full-rate-driver.csv> \
  --expected-rate-hz 125 \
  --expected-servoj-t-s 0.008 \
  --expected-rtde-rate-hz 500 \
  --rtde-state-max-age-s 0.05 \
  --json remediation-report.json \
  --events-csv remediation-events.csv
```

Checks report `PASS`, `FAIL`, `UNKNOWN`, or `NOT_APPLICABLE`. Later remediation
phases are capability-aware: their absence does not stop normal debugging.
Use `--gate stationary-soak`, `--gate hover`, `--gate deliberate-fault`,
`--gate contact`, or `--gate static-fault` only when applying that strict
remediation gate. A gate returns `0` when all required evidence passes, `1` on a
confirmed violation, and `3` when required evidence or capability is incomplete.
Debug mode returns `1` only for a confirmed violation; missing optional evidence
is still shown but does not fail the command.

The expected ServoJ profile defaults to `125 Hz` with `t=0.008 s`. Use the
explicit expectation arguments only when debugging a deliberately different
profile.

For new bags, record `/aubo_driver/health`, `/joint_states`, controller state,
`/rosout`, `/parameter_events`, and `/robot_description`, and preserve the
separate finalized full-rate ServoJ call CSV. Legacy bags without driver health
remain useful: direct RTDE fault logs, non-finite feedback, frozen state,
post-fault commands, fallback, and clock warnings are identified as legacy or
derived evidence rather than silently treated as healthy.

### Optional geometry diagnostics

Canvas-space tracking remains available as an optional diagnostic. Supplying
the canvas and calibration files appends the historical geometry report:

```bash
ros2 run robross_painter analyze_tracking_bag.py <bag_dir> \
  --canvas-file $HOME/canvas_calibration.yaml \
  --calibration-file $HOME/hardware_a4.yaml \
  --plane-bias-mm 1.0 \
  --csv tracking.csv \
  --servoj-csv servoj.csv   # optional; only meaningful for driver diagnostic bags
```

Geometry requires `/joint_trajectory_controller/controller_state` (reference
and feedback joints), `/rosout` (painting_executor command labels drive the
segmentation), and `/robot_description` (the runtime URDF used for forward
kinematics — the same calibrated chain MoveIt used; pass `--urdf` if the bag
lacks it). For each command segment it reports stroke direction, speed, signed
canvas-normal error (positive = into the paper), tangential error, estimated
spring compression (`plane_bias_mm + actual canvas z`), per-joint errors
(max/mean/RMS), and publication rate/jitter for controller state and joint
states. `--csv` exports per-sample rows for offline plotting.

### Historical phase delay and normal oscillation

The summary also reports a **Phase delay & normal oscillation** diagnostic
section computed from the bagged controller state:

- **Instantaneous-direction normal error** — each command's normal error split
  by the direction of motion *at each sample*, so a reversal or curve is
  resolved into its `+Y`/`-Y` (etc.) portions instead of being reduced to its
  net-displacement direction.
- **Command-to-feedback phase delay** — per moving joint, the lag by which
  feedback trails the reference, found by best-correlation search on the
  resampled joint signals. It is reported only for reversal/curved
  references; a monotonic stroke's delay is
  mathematically undefined and shows as `n/a`.
- **Per-cycle canvas-normal peak-to-peak** plus segment peak-to-peak and RMS,
  retained as a diagnostic for references with repeated reversals.

It also prints a **Historical global tracking screen**. Do not use that single line as the
current acceptance decision: it pools travel, approach, painting, and retreat, and it derives
delay from the approximately 62.5 Hz controller-state stream. Current review separates command
types, reports deliberate repetitions independently, and distinguishes simultaneous temporal
offset from time-aligned geometric error. See the
[July 31 historical status](../../docs/history/2026-07-31-hardware-status.md).

### ServoJ timing

When the bag also carries the Aubo driver's ServoJ diagnostics — the
`aubo_servoj_diag` `/rosout` lines emitted by the driver instrumentation
(`servoj_config` once at activation, one `servoj_stats` line per report window)
— the summary automatically gains a **ServoJ timing** section: the effective
control-loop rate (and its percentage of the configured rate), `servoJoint`
RPC and whole-`Servoj` durations, late-cycle runs, queue-full events/retries,
and the servoJoint return-code breakdown, aggregated across the whole bag. It
ends with a **ServoJ timing screen** line summarizing historical checks
(loop rate ≥ 95% of configured, no queue-full, no non-OK return
codes/exceptions, no latched timing fault). Like the historical tracking screen it reports
PASS / FAIL / **INCOMPLETE**: a bag lacking the `servoj_config` line cannot
prove which rate it ran at, so its rate check is unverifiable and the gate reads
INCOMPLETE rather than dropping the check and passing. Queue-full and non-OK
return-code *warnings* (including any in the trailing window after the last
`servoj_stats` report) are folded into the gate so a late fault still fails it.
`--servoj-csv` writes the per-window timing series. Use it to review the selected
`125 Hz / t=0.008` pair; the historical 200 Hz pair is rejected for painting because it
saturated the queue. Bags recorded before this instrumentation, or on fake hardware, carry
no such lines and the section is simply omitted.

Use [the current status](../../docs/history/2026-07-31-hardware-status.md)
for current analysis rules and the [hardware run guide](../../docs/guides/hardware-run.md),
Step 5.5, for the recording and review procedure.

## Troubleshooting

- Start from a collision-free, approved elbow-up posture. The executor will not
  reposition an invalid start automatically.
- `IK goal moves <joint> by N deg (limit M deg)`: the taught canvas sits
  outside the guarded base-swing range of the active profile. In simulation use
  `rviz_taught_a4.yaml`; on hardware, place the paper within the guarded range
  instead of raising the limits.
- `No bounded elbow-up joint-space plan found` with a ground-lying or low
  canvas: the ground collision plane is blocking the approach. Use a profile
  with `ground_enabled: false` so the auto-sized backing patch protects the
  surface under the paper instead. The executor removes its prior ground object
  when applying the disabled profile; a `Ground collision plane disabled and
  absent` log confirms the update.
- The executor logs only to its own file; after a silent exit check
  `~/.ros/log/painting_executor_<pid>_<stamp>.log`.
- Restart the whole simulation stack after stale DDS state or a planning-scene
  reset. Restart the painting rather than resuming midway.
- In MoveIt Humble, do not spin the executor node in a second external executor;
  `MoveGroupInterface` manages the passed node's action responses.
- The independent `/joint_states` monitor measures freshness at receipt time so
  fake controllers with zero message timestamps remain supported.
