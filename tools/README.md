# Software Maintenance Commands

`robross.py` locates the repository relative to its own file, then runs every
route in its own process with the same Python interpreter. Arguments containing
paths are relative to the repository root. It has no hardware execution command.

```bash
python tools/robross.py profiles
python tools/robross.py generate --profile demo_v1_a4_pen --seed 123
python tools/robross.py generate --profile line_art_demo_a4 --output-dir output/local_line_review
python tools/robross.py check
python tools/robross.py check --validate-paths
python tools/robross.py test
python tools/robross.py test --suite mondrian --suite project
```

Generation refuses existing runs, committed profile directories, the experiments
directory and output paths outside the repository. It saves the effective config
alongside the run. Gemini generation additionally requires `--allow-api`.
Direct module CLIs remain unchanged for advanced use and reference regeneration.

`check_repository.py` checks Python syntax, JSON parsing, local Markdown link
destinations, filename portability, route config loading, source assets, output
isolation, helper AST equality, dry-run hardware defaults and experiment hashes.
`--validate-paths` also applies the current path validator to all tracked command
files; a stored `validation` badge is never treated as fresh evidence.

`test` runs each route's unittest directory in a separate process. `sketch/`
has no test suite on `sai`; its feature branch has newer tests. Project tests
include a real offline Mondrian generation/validation run and reference-preservation
checks. `--with-ros` requires a sourced ROS workspace and adds the ROS Python
suite; full C++/ament coverage still needs `colcon test`.

`project_manifest.json` records route commands and intentional helper copies.
When adding a route or changing copied geometry, update this manifest together
with the route documentation and run the checks.
