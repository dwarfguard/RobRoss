# Firmware

| Sketch | Role | Status |
| --- | --- | --- |
| [gripper_esp32](gripper_esp32/README.md) | Operational ESP32 gripper over USB/RS485 | Existing implementation; confirm deployed servo/wiring |
| `gripper_esp32_diagnostic/gripper_esp32_diagnostic.ino` | Gripper diagnostic sketch | Bench diagnostic, not a second production firmware |
| `rs485_diagnostic/rs485_diagnostic.ino` | RS485 diagnostic sketch | Bench diagnostic |

Folder/sketch names are retained for Arduino IDE compatibility. No board was
flashed. Board/core/library versions and the installed wiring still need to be
recorded before reproducible firmware validation.
