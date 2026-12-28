# Software tests

[Environment setup](../docs/guides/getting-started.md#development) · [CLI reference](../tools/README.md)

Run from the repository root with the virtual environment's Python.

| Scope | Command |
| --- | --- |
| Standard-library A4 planner | `python tools/robross.py test --suite mondrian` |
| CLI and gallery integration | `python tools/robross.py test --suite project` |
| All five routes and integration tests | `python tools/robross.py test` |
| Repository integrity and stored command files | `python tools/robross.py check --validate-paths` |

[Workflow tests](test_project_workflow.py) cover generation, output isolation and
panel behavior. [Gallery tests](test_gallery.py) exercise incomplete runs, cache
refresh and access to generated files. The integration suite needs
[development dependencies](../requirements/dev.txt).

Route tests live under `Image_Process/<route>/tests/` and run in separate Python
processes. [Robot tests](../ros2/robross_painter/test/) have their own
[ROS workspace](../docs/guides/setup-ros2.md).
