# Scoped Python Dependencies

| Set | Install command | Use |
| --- | --- | --- |
| Standard library only | No installation | Procedural Mondrian, project checks and project tests |
| Image routes | `python -m pip install -r requirements/images.txt` | sketch, line_art, image_to_mondrian; offline Gemini vectorization tests |
| Local panel | `python -m pip install -r requirements/web.txt` | Flask plus image routes |
| Software development | `python -m pip install -r requirements/dev.txt` | Image/web dependencies and pytest/YAML utilities |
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
