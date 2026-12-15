# Project Map

| Location | Role | Treatment |
| --- | --- | --- |
| `Image_Process/mondrian/` | Procedural design, paths, previews | Default software demo; standard library only |
| `Image_Process/sketch/` | Photo edges to line segments | Optional image route; newer implementation remains on a separate branch |
| `Image_Process/image_to_mondrian/` | Quantization and region fills | Optional route; face protection is a separate optional dependency |
| `Image_Process/gemini_mondrian/` | Paid external restyling followed by vectorization | Optional route; API not called during cleanup |
| `Image_Process/line_art/` | Threshold/skeleton clean artwork tracing | Optional route; preserve its distinct input assumptions |
| `Image_Process/assets/` | Canonical source images | Removed four byte-identical copies from route-local assets folders |
| `configs/` | Artwork dimensions, sources, output names | Kept stable; [profile index](../configs/README.md) distinguishes baseline, extensions, legacy |
| `ros2/robross_painter/` | MoveIt execution, safety checks, teaching, diagnostics | Existing package structure retained; hardware tests need Ubuntu/ROS/arm |
| `ros2/robross_aubo.repos` | Immutable driver checkout | Driver-only manifest; review controller provenance separately |
| `start_hardware_stack.sh`, `start_painting.sh` | Physical-host gate and painting entry point | Retained stable paths and permissions |
| `eye_in_hand/` | Optional arm-mounted camera tooling and recorded calibration | Preserved paths/data; added provenance inventory |
| `handeye_calibration/start_painting.sh` | Retired fixed-camera entry-point redirect | Compatibility only; delegates to current gated eye-in-hand workflow |
| `deployment/` | Chrony and realtime host policy | Installation guidance only; host was not reconfigured |
| `webapp/` | Optional loopback-only Flask panel | Existing subprocess architecture retained |
| `generate_output_gallery.py` | Static gallery | Kept stable; profile samples and local runs remain discoverable |
| `output/` | Reference samples and stable diagnostic fixtures | [Indexed](../output/README.md); ad hoc art moved under `experiments/` with byte hashes |
| `CAD/` | Mechanical designs, COTS, print exports | Assembly paths retained; added two camera-holder files from `main` |
| `firmware/` | ESP32 gripper and diagnostic sketches | Indexed; flashing and bench checks need the original hardware |
| `requirements/` | Scoped dependency sets | Separate offline image, web, test, and paid API installs |
| `tools/` | Software-only generation and repository checks | New root-independent CLI; no hardware launch commands |
| `docs/` | Requirements, guides, references, plans, history, experiments | Purpose-based navigation with current status above historical claims |
| `archive/` | Unclassified historical notes | Preserved single-space root note under a valid filename |

Intentional duplication remains in CAD parts (assembly references) and route-local
geometry helpers (independent subprocess pipelines). The repository checker
compares Python ASTs, ignoring only comments and module docstrings, so helper
implementations cannot silently drift.
