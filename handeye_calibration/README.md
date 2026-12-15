# Retired Fixed-Camera Entry Point

The former fixed-camera tooling was removed on `sai` in commit `a324d27`.
`start_painting.sh` remains only as a compatibility redirect to the current
arm-mounted `eye_in_hand/start_painting_eih.sh` workflow, including its host gate.
It does not restore the removed fixed-camera calibration implementation.

Use [eye-in-hand documentation](../eye_in_hand/README_EN.md) for current tooling.
Older implementation files remain recoverable in git history; do not copy them
back without deciding on the camera architecture and requalifying the setup.
