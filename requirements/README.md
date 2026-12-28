# Python dependencies

For copyable Windows and Unix commands, see [environment setup](../docs/guides/getting-started.md#images-and-local-panel).
Run the commands below with the same Python interpreter you use for RobRoss.

| Set | Install command | Use |
| --- | --- | --- |
| Standard library only | No installation | A4 demo, Mondrian tests and repository checks (Git required for checks) |
| Image routes | `python -m pip install -r requirements/images.txt` | sketch, line_art, image_to_mondrian; offline Gemini vectorization tests |
| Local panel | `python -m pip install -r requirements/web.txt` | Flask plus image routes |
| Software development | `python -m pip install -r requirements/dev.txt` | Full software suite, including gallery and CLI integration |
| Gemini API | `python -m pip install -r requirements/gemini.txt` | Paid external restyling; requires local `GEMINI_API_KEY` |
| Eye-in-hand | `python -m pip install -r eye_in_hand/requirements.txt` | ArUco/camera tooling; separate environment recommended |

`mondrian/` stays free of third-party dependencies. The optional `mediapipe`
face-protection feature is deliberately excluded from default installs; consult
its route README before adding it. RealSense capture additionally needs its
SDK as described in the camera guide. ROS dependencies come from rosdep and
the Ubuntu/Humble workspace, not these pip files.

Version ranges preserve the existing documented minimums; they are not a
deployment lock or proof that every Python/platform combination is supported.
Record resolved versions with test results. Use the robot host's supported
ROS environment for physical builds. Keep secrets in local environment variables.
