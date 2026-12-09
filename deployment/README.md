# Deployment Policies

| Policy | Guide | Applies to |
| --- | --- | --- |
| Slew-only clock synchronization | [Chrony](chrony/README.md) | Physical robot host |
| Realtime scheduling and memory limits | [Realtime](realtime/README.md) | Physical robot host and ROS account |

These are reviewed host changes, not normal software-preview setup. No system
service, clock configuration, scheduling limit, or CPU governor was changed
while organizing the repository. Physical launches go through
`start_hardware_stack.sh`; see [STATUS](../docs/STATUS.md) before deployment.
