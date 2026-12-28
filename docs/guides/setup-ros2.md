# ROS 2 Workspace Setup


The supported baseline is Ubuntu 22.04 with ROS 2 Humble. Install ROS 2 first,
then install the workspace tools and MoveIt packages:

```bash
sudo apt update
sudo apt install \
  python3-colcon-common-extensions \
  python3-rosdep \
  python3-vcstool \
  ros-humble-moveit \
  ros-humble-ros2-control \
  ros-humble-ros2-controllers
sudo rosdep init 2>/dev/null || true
rosdep update
```

## Simulation workspace

Start in the RobRoss checkout you intend to test. This example clones its
exact committed revision into a new workspace. Uncommitted changes are excluded.
The [manifest](../../ros2/robross_aubo.repos) pins the driver, which pins the
description submodule. For simulation this uses the installed Humble controller
packages. It does not reproduce a custom controller build.

```bash
set -e
revision=$(git rev-parse HEAD)
mkdir -p ~/robross_aubo_ws/src
git clone --no-local "$(git rev-parse --show-toplevel)" ~/robross_aubo_ws/src/RobRoss
git -C ~/robross_aubo_ws/src/RobRoss checkout --detach "$revision"
vcs import ~/robross_aubo_ws/src < ~/robross_aubo_ws/src/RobRoss/ros2/robross_aubo.repos
git -C ~/robross_aubo_ws/src/aubo_ros2_driver submodule update --init --recursive
source /opt/ros/humble/setup.bash
cd ~/robross_aubo_ws
rosdep install --from-paths src --ignore-src --rosdistro humble -r -y
colcon build \
  --packages-select \
    aubo_dashboard_msgs aubo_description aubo_msgs \
    aubo_ros2_driver aubo_moveit_config robross_painter \
  --event-handlers console_direct+
source install/setup.bash
```

Record the three workspace revisions and the installed controller version.
Use the same revisions on every computer; do not assume a moving branch still contains
the approved build:

```bash
git -C src/RobRoss rev-parse HEAD
git -C src/aubo_ros2_driver rev-parse HEAD
git -C src/aubo_ros2_driver/aubo_description rev-parse HEAD
dpkg-query -W ros-humble-joint-trajectory-controller
ros2 pkg prefix joint_trajectory_controller
```

On a reproduction computer, set `ROBROSS_SHA`, `DRIVER_SHA` and `DESCRIPTION_SHA` from the recorded revisions. Check out the recorded RobRoss and driver SHAs,
then run `git submodule update --init --recursive` again so the recorded driver
selects its matching description SHA. Network access is required during the
first driver build to download Aubo SDK `0.24.1-rc.3+318754d`. Do not copy an
existing `build/` or `install/` directory to another computer.

```bash
git -C src/RobRoss checkout "${ROBROSS_SHA:?Set recorded RobRoss SHA}"
git -C src/aubo_ros2_driver checkout "${DRIVER_SHA:?Set recorded driver SHA}"
git -C src/aubo_ros2_driver submodule update --init --recursive
test "$(git -C src/aubo_ros2_driver/aubo_description rev-parse HEAD
dpkg-query -W ros-humble-joint-trajectory-controller
ros2 pkg prefix joint_trajectory_controller)" = \
  "${DESCRIPTION_SHA:?Set recorded description SHA}"
```

Run the tests before using the workspace:

```bash
colcon test --packages-select \
  aubo_description aubo_moveit_config aubo_msgs aubo_ros2_driver \
  robross_painter
colcon test-result --verbose
```

Continue with the [painter guide](../../ros2/robross_painter/README.md) for the
fake-hardware and RViz launch sequence.

## Physical build is pending controller selection

The [hardware procedure](hardware-run.md) assumes a source overlay with
`joint_trajectory_controller` and `ros2_controllers_test_nodes`. Neither is
imported by this manifest. **Stop before physical qualification** until the
maintainer identifies and pins the reviewed controller repository and commit
alongside the driver. Use a separate clean workspace. Verify both packages with
`colcon list` before building and check the resolved controller prefix after
sourcing the overlay. Archive the controller SHA, source patches and build
results with the other revisions. See [open decisions](../maintenance/OWNER_REVIEW.md).

> **Real hardware:** Never rely on the painter's default calibration; it is an
> RViz-only virtual wall. A real-arm launch must explicitly provide a reviewed
> hardware profile and a freshly taught canvas pose. Complete the
> [hardware run guide](hardware-run.md) before enabling motion.

Physical stack commands must run through `start_hardware_stack.sh`, which
requires slew-only Chrony synchronization, starts the realtime/monotonic clock
monitor, and exports one session identity and evidence paths to child launches.
`start_painting.sh` delegates to the maintained eye-in-hand flow and enables the
strict `paint.launch.py` qualification/provenance gate. Fake hardware and direct
simulation launches remain available without this host gate. Deployment policy:
[`deployment/chrony/README.md`](../../deployment/chrony/README.md).
