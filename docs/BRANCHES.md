# Branch Inventory

Assessment on 2026-12-09, relative to `sai` at `dcfe1e9`.
The two counts are commits unique to the named branch / commits unique to `sai`.
They describe ancestry, not a count of missing features or a safety ranking.
No existing branch, protection rule or default-branch setting was changed.

| Branch | Recorded head | Head date | Unique branch / sai | Assessment |
| --- | --- | --- | --- | --- |
| [sai](https://github.com/dwarfguard/RobRoss/tree/sai) | `dcfe1e93a7962aa47826d6ae50072e164ff495fe` | 2026-09-20 | 0 / 0 | Chosen development base; newer execution/timing controls; latest commit adds only the single-space note. |
| [main](https://github.com/dwarfguard/RobRoss/tree/main) | `ddd81d342b9d8c4e0058216fc116b9a1dd8371d9` | 2026-08-12 | 3 / 14 | Default branch, behind/diverged from sai; two additive camera CAD files recovered without merging history. |
| [AI-Powered-Sketch-Generation](https://github.com/dwarfguard/RobRoss/tree/AI-Powered-Sketch-Generation) | `ad870c5239c69ad475ed671a1ecd3b81eee04f33` | 2026-08-17 | 2 / 5 | Two unique commits: AI/semantic generation, continuous/optimized sketch paths, web/gallery work and tests; preserve for dedicated integration. |
| [aruco](https://github.com/dwarfguard/RobRoss/tree/aruco) | `6237aa0bc8db68af3b9b9bd554bc4586415e29d3` | 2026-08-12 | 1 / 49 | Camera-holder CAD commit; two files now recovered in this change. |
| [Elvin](https://github.com/dwarfguard/RobRoss/tree/Elvin) | `e907b486b815bb0f368998beb6a758ec9c91e627` | 2026-07-31 | 2 / 82 | Two unique commits: mosaic/multicolor and human-like motion experiments; do not promote without scope/safety review. |
| [raymond](https://github.com/dwarfguard/RobRoss/tree/raymond) | `7b5112b35d5ba11040693367bffbc8f48949bc86` | 2026-07-07 | 11 / 143 | Eleven older sketch/path/preview commits; some behavior was reimplemented elsewhere; ancestry alone does not establish obsolescence. |
| [backup_7_24](https://github.com/dwarfguard/RobRoss/tree/backup_7_24) | `89129dd78e9abc67a47dfd0a9f8afe9ca45671d4` | 2026-07-24 | 1 / 92 | One unique saved hardware-testing snapshot; preserve evidence and setup context. |
| [backup/hardware-tested-2026-07-16](https://github.com/dwarfguard/RobRoss/tree/backup/hardware-tested-2026-07-16) | `d38e4a202e8f0f12a0c2ba6269c8453433d3fbed` | 2026-07-16 | 0 / 106 | Ancestor snapshot; keep as a named historical hardware record. |

## Integration decisions

Use this organization branch for the cleanup PR into `sai`. Do not merge
`AI-Powered-Sketch-Generation` wholesale into this work: it touches route
implementations, web code, docs and camera orchestration, while lacking several
later safety/timing commits from `sai`. A separate integration should preserve
the latter and run both route and ROS qualification tests.

The source-driver manifest records `cfd70d5f716a962462c5b063be85b632a70355d5`.
The preserved qualified Baoshan guide expects driver `71996f8...` and controller
`81284e1...` from the upstream controller repository. The remediation plan calls
for a maintained controller fork. These identities need an owner-reviewed
qualified-build decision; a branch's recent timestamp cannot resolve it.

Old branches were left intact because they contain contributor work or hardware
snapshots. See [owner review](OWNER_REVIEW.md) before merging or removing them.
