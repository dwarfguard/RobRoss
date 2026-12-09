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

Create the workspace from the `sai` branch. The repository manifest imports the
RobRoss Aubo branch, and that repository pins the description submodule:

```bash
mkdir -p ~/robross_aubo_ws/src
git clone --branch sai https://github.com/dwarfguard/RobRoss.git \
  ~/robross_aubo_ws/src/RobRoss
vcs import ~/robross_aubo_ws/src < ~/robross_aubo_ws/src/RobRoss/ros2/robross_aubo.repos
git -C ~/robross_aubo_ws/src/aubo_ros2_driver submodule update --init --recursive
source /opt/ros/humble/setup.bash
cd ~/robross_aubo_ws
rosdep install --from-paths src --ignore-src --rosdistro humble -r -y
colcon build \
  --packages-select \
    aubo_dashboard_msgs aubo_description aubo_msgs \
    joint_trajectory_controller ros2_controllers_test_nodes \
    aubo_ros2_driver aubo_moveit_config robross_painter \
  --allow-overriding joint_trajectory_controller \
  --event-handlers console_direct+
source install/setup.bash
```

Do not use a bare `colcon build` with the qualification checkout. It would also
build every unrelated package in the upstream `ros2_controllers` monorepo,
including controllers with additional dependencies that RobRoss does not use.

Before approving a hardware build, record all three source revisions. Use the
same revisions on every computer; do not assume a moving branch still contains
the approved build:

```bash
git -C src/RobRoss rev-parse HEAD
git -C src/aubo_ros2_driver rev-parse HEAD
git -C src/aubo_ros2_driver/aubo_description rev-parse HEAD
```

On a reproduction computer, check out the recorded RobRoss and driver SHAs,
then run `git submodule update --init --recursive` again so the recorded driver
selects its matching description SHA. Network access is required during the
first driver build to download Aubo SDK `0.24.1-rc.3+318754d`. Do not copy an
existing `build/` or `install/` directory to another computer.

```bash
git -C src/RobRoss checkout <recorded-robross-sha>
git -C src/aubo_ros2_driver checkout <recorded-driver-sha>
git -C src/aubo_ros2_driver submodule update --init --recursive
test "$(git -C src/aubo_ros2_driver/aubo_description rev-parse HEAD)" = \
  "<recorded-description-sha>"
```

Run the tests before using the workspace:

```bash
colcon test --packages-select \
  aubo_description aubo_moveit_config aubo_msgs aubo_ros2_driver \
  robross_painter ros_joints_plan
colcon test-result --verbose
```

Continue with the [painter guide](../../ros2/robross_painter/README.md) for the
fake-hardware and RViz launch sequence.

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
