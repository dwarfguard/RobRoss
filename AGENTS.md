# RobRoss Agent Guidance

Read `README.md` and `CLAUDE.md` before making changes.

## Branches: `sai` is now the main branch (decided 2026-12-28)

- **Treat `sai` as the main branch.** It replaces `main` as the project's main
  line by owner decision. Nothing was renamed, merged, force-pushed or deleted.
- **The GitHub default-branch setting may still say `main`** until the owner
  switches it. Follow this file either way, and name `sai` explicitly when
  cloning, branching or opening pull requests.
- **Start new branches from the latest `origin/sai`** and open pull requests
  into `sai`.
- **`main` is a frozen backup** at `ddd81d3` (2026-08-12). Do not commit to it,
  target it with pull requests, or merge it into `sai`.
- Two camera-holder CAD files exist on `main` but not on `sai`
  (`CAD/STL/robot_cam_holder.STL`,
  `CAD/prototypes/camera_holder/robot_cam_holder.SLDPRT`). Pull request #43
  already brings them over, so do not copy them again.
- A ruleset called "MainProtection" covers both `main` and `sai`. Do not bypass
  or edit it. Leave merging to the repository owner.

In an existing clone:

```bash
git fetch origin
git switch -c <your-branch> origin/sai
git remote set-head origin sai   # local convenience only
```

If your current branch started from `main`, move the work onto `sai` before
opening a pull request. Older notes that treat `main` as the project's main
line are out of date, including `docs/maintenance/BRANCHES.md` and
`docs/maintenance/OWNER_REVIEW.md` in #43.

## Work in progress to coordinate with

- **#43, `codex/organize-project-2026-12-09`**: repository organization, docs,
  benchmarks and faster sketch tracing.
- **`join-pen-down-segments`**: the sketch route now writes one `paint_path` per
  traced line instead of many `paint_stroke` commands. Eight saved drawings were
  regrouped the same way with identical line geometry.

Both branches change `AGENTS.md`, `CLAUDE.md`, the sketch and line_art routes,
and some files in `output/`. Whichever merges second needs to:

- keep the guidance from both versions of `AGENTS.md`;
- keep the `paint_path` output in `generate_sketch_paths.py`, along with the
  faster tracing and `travel_summary` from #43;
- run both sets of sketch tests;
- rerun `python3 generate_output_gallery.py` rather than hand-merging
  `output/index.html`.

## Limits on testing

No robot arm is currently available. Do not report hardware behavior as tested,
and do not loosen motion limits or safety checks to make something pass.
