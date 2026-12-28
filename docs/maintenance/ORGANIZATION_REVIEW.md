# Organization Review

**Assessment date:** 2026-12-09. **Base:** `sai` at `dcfe1e9`.
This change organizes the project for review and continuation. It does not
certify a robot build or integrate every feature branch.

## Follow-up review · December 15

The [offline demo](../../README.md) now includes a [100-layout benchmark](../../Image_Process/mondrian/README.md#travel-benchmark)
and the approximation it uncovered. Planner geometry is unchanged. The CLI
prints a command digest and isolates failed runs. The web panel protects
reference folders and requires Gemini consent. CI adds stored-path validation,
four offline routes, gallery and web checks, the benchmark and Linux clock tests.
The hardware guide stages session copies and checks their hashes. Controller
selection still blocks physical qualification. The figures below describe the
initial organization pass. See the draft PR for subsequent check results.

## Changes

| Area | Change | Reason / review impact |
| --- | --- | --- |
| Navigation | Replaced the long root overview with quick-start commands and a project map; added status, documentation and owner-decision indexes | Makes the active baseline and unresolved work visible before a contributor follows old commands |
| Documentation | Grouped existing files into requirements, guides, references, plans, history and experiments | Separates executable guidance, dated observations and unimplemented proposals; [migration map](MIGRATION.md) records old paths |
| Historical evidence | Recovered the July 31 report from `main` and labeled it historical | `sai` removed the file while retaining links; August failures now take precedence in the current assessment |
| Hardware defaults | Set only `dry_run` to `true` in the two `hardware_*` templates | Their comments and existing ROS tests already require dry-run defaults; the committed values were `false` |
| Hardware instructions | Wrapped 12 remaining standalone physical launch blocks with the existing host gate; corrected profile-local curve and dry-run-loop paths | Makes copyable blocks consistent with the existing deployment policy; no host command was executed |
| Artwork experiments | Moved 12 root JSON files into `output/experiments/` | Byte-identical Git blobs; manifest records old names, SHA-256, canvas dimensions, style and command counts |
| Reference fixtures | Retained profile directories, tracking fixtures, `robot_path.json`, root curve fixtures and line-39 repro paths | Preserves the stable diagnostic paths still referenced by guides/external workflows |
| Sample images | Removed four byte-identical route-local image copies | Canonical copies remain in `Image_Process/assets/`; no source/config consumers used the redundant locations |
| CAD | Recovered the camera-holder SLDPRT/STL from `main` commit `6237aa0`; rewrote the incomplete CAD index | Preserves additive design work missing from `sai`; assembly paths and duplicate parts remain intact |
| Camera/firmware/deployment | Added component and calibration-provenance indexes | Preserves hardware-specific data while recording what cannot be inferred remotely |
| Compatibility | Documented the retired fixed-camera launcher redirect | Keeps its existing entry point without presenting removed tooling as active |
| Invalid filename | Moved the single-space root file to `docs/history/archive/notes/performance.txt` | Preserves its exact `performance` note and fixes a Windows checkout blocker |
| Tooling | Added software-only CLI, repository checker, scoped dependencies, isolated test runner and cross-platform CI definition | Makes generation and organization checks reproducible without merging the independent route modules |
| Maintenance | Added LF/binary attributes, ignored local runs/environments/bags/secrets, restored missing agent guidance | Keeps machine-local work out of ordinary commits and protects Linux shell line endings; shared editor launch config uses the active Python environment and a loopback-only gallery |
| Branches | Recorded all eight remote branch heads and ancestry | `sai` is the base, but AI/sketch/web work and older contributor snapshots remain separate for review |

## Verification performed

Test machine: Windows, Python 3.13. Full resolved software dependencies are
recorded in [the environment snapshot](../validation/software-environment.txt).

| Check | Result |
| --- | --- |
| Mondrian unittest suite | 72 tests passed |
| Image-to-Mondrian unittest suite | 90 tests run; two existing optional MediaPipe tests skipped; remaining tests passed |
| Gemini vectorization/config/client-error suite | 38 tests passed; no paid API call |
| Line-art unittest suite | 50 tests passed |
| New project workflow integration suite | 5 tests passed, including generation from another working directory, reference preservation and output/API opt-in guards |
| Total automated suite result | 255 tests run; 253 passed and two skipped |
| Current-validator recheck of stored command JSON | All 32 command files passed; this is software schema/state validation, not hardware approval |
| Fresh generation smoke checks | Mondrian: 22 commands; sketch: 2,619; image-to-Mondrian: 498; line-art: 1,466. All produced passing validation and SVG previews in disposable local run folders |
| Local Flask smoke checks | Gallery and reference-preview HTTP endpoints returned 200 |
| Shell syntax | All four checked-in launch scripts passed `bash -n`; all 42 hardware-guide bash blocks and both seven-block experiment procedures parsed |
| Repository integrity | Local Markdown destinations, Python syntax, JSON, all 11 config loaders, source assets, helper AST equivalence, hardware dry-run defaults and 12 experiment hashes checked |
| Diff review | `git diff --cached --check`; existing generation/execution logic preserved except an updated documentation path in a teaching warning |

## Verification still required

- ROS/C++/ament builds, launch tests, synthetic rosbag tests and teaching tests
  require the documented Ubuntu 22.04 / ROS 2 Humble workspace.
- The two host-timing pytest modules were attempted here and stopped at import
  because Windows has no `resource` module. They were not treated as passed or
  changed to bypass the Linux dependency.
- The new GitHub Actions workflow defines Ubuntu/Windows software checks. Its
  run status must be checked on the PR; a workflow file alone is not a passed run.
- Actual controller/driver identity, clock deployment, camera/TCP/canvas
  calibration, CAD fit, firmware compilation/flashing and physical qualification
  require the owner and original hardware environment.

## Review decisions and rollback

The highest-priority items are [hardware qualification, build identity and
calibration](OWNER_REVIEW.md). Separately decide whether to integrate
`AI-Powered-Sketch-Generation`, promote a larger-canvas milestone, change the
default branch, or retire contributor/backup branches.

The cleanup is proposed on a separate branch targeting `sai`. Existing branches,
protection settings and hardware source repositories remain unchanged. Review
the two dry-run defaults and [path migrations](MIGRATION.md) first. Reverting
the organization commit restores the previous paths; experiments and recovered
CAD retain their original blob identities, and all removed image copies remain
available in Git history and at their canonical current location.
