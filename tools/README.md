# RobRoss command reference

[Setup by platform](../docs/guides/getting-started.md) · [Profiles](../configs/README.md) · [Tests](../tests/README.md)

Run `python tools/robross.py demo --open` to generate and verify the A4 sample.
Each run creates a new local folder. Omit `--open` for a terminal-only check.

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

Use a new direct child of `output/` named `local_<name>`. The CLI saves the
effective config alongside the run and prints the SHA-256 of the command file.
If generation fails, the partial run moves to `output/local_failed/<id>/` so
you can retry without overwriting the diagnostics. Gemini generation additionally requires `--allow-api`.
Direct module CLIs remain unchanged for advanced use and reference regeneration.

`check_repository.py` checks Python syntax, JSON parsing, local Markdown link
destinations and heading links, filename portability, route config loading, source assets, output
isolation, helper AST equality, dry-run hardware defaults and experiment hashes.
`--validate-paths` also applies the current path validator to all tracked command
files; a stored `validation` badge is never treated as fresh evidence.

`test` runs each route's unittest directory in a separate process. Use
`--suite sketch` for pixel graph and travel reporting tests. Install `requirements/dev.txt`
for the project suite, which generates all four offline routes and checks
gallery discovery, reference preservation, web deletion rules and API consent. `--with-ros` requires a sourced ROS workspace and adds the ROS Python
suite; full C++/ament coverage still needs `colcon test`.

`project_manifest.json` records route commands and intentional helper copies.
When adding a route or changing copied geometry, update this manifest together
with the route documentation and run the checks.
