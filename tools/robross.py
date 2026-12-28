#!/usr/bin/env python3
"""Software-only project commands; route implementations remain independent."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import uuid

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads((Path(__file__).with_name("project_manifest.json")).read_text(encoding="utf-8"))


def run(args):
    env = dict(os.environ, PYTHONUTF8="1")
    return subprocess.run(args, cwd=ROOT, env=env).returncode


def profile_config(name):
    if name not in {path.stem for path in (ROOT / "configs").glob("*.json")}:
        raise ValueError(f"Unknown profile: {name!r}; use the profiles command.")
    return json.loads((ROOT / "configs" / f"{name}.json").read_text(encoding="utf-8"))


def generate(args):
    config = profile_config(args.profile)
    route = config["style"]
    if route == "gemini_mondrian" and not args.allow_api:
        raise ValueError("Gemini generation calls a paid external API; pass --allow-api to opt in.")
    output = Path(args.output_dir or f"output/local_{args.profile}")
    if not output.is_absolute():
        output = ROOT / output
    output = output.resolve()
    output_root = (ROOT / "output").resolve()
    if output.parent != output_root or output.name == "local_failed" or not output.name.startswith("local_"):
        raise ValueError("Use a direct child of output/ named local_<name> for gallery discovery.")
    if output.exists():
        raise ValueError(f"Output already contains a run or exists: {output}. Choose a new --output-dir.")
    config["output"]["directory"] = output.relative_to(ROOT).as_posix()
    if args.source:
        if "source_image" not in config:
            raise ValueError("This route does not accept a source image.")
        source = Path(args.source)
        if not source.is_absolute():
            source = ROOT / source
        if not source.is_file():
            raise ValueError(f"Source image is not a file: {source}")
        config["source_image"]["path"] = str(source.resolve())
    output.mkdir()
    complete = False
    try:
        config_file = output / "_config.json"
        config_file.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
        for index, script in enumerate(MANIFEST["routes"][route]["scripts"]):
            command = [sys.executable, script, "--config", str(config_file)]
            if route == "mondrian" and index == 0:
                command += ["--seed", str(args.seed)]
            result = run(command)
            if result:
                return result
        paths = output / config["output"]["painting_paths_file"]
        digest = hashlib.sha256(paths.read_bytes()).hexdigest()
        print(f"SHA-256: {digest}  {paths}")
        complete = True
    finally:
        if not complete:
            failed = output_root / "local_failed" / uuid.uuid4().hex
            failed.parent.mkdir(exist_ok=True)
            output.rename(failed)
            print(f"Incomplete run retained at {failed}. You can retry.", file=sys.stderr)
    print(f"Run: {output}")
    return 0


def demo(open_preview=False):
    """Generate a fresh A4 preview and compare its commands with the reference."""
    profile = "demo_v1_a4_pen"
    output = ROOT / "output" / f"local_preview_{uuid.uuid4().hex[:8]}"
    result = generate(argparse.Namespace(profile=profile, seed=123, output_dir=output,
                                         source=None, allow_api=False))
    if result:
        return result
    files = profile_config(profile)["output"]
    name = files["painting_paths_file"]
    reference = json.loads((ROOT / "output" / profile / name).read_text(encoding="utf-8"))
    paths = json.loads((output / name).read_text(encoding="utf-8"))
    commands = paths["commands"]
    if not paths["validation"]["passed"] or not commands or commands != reference["commands"]:
        raise ValueError("Demo commands failed validation or differ from the A4 reference.")
    preview = output / files["path_animation_svg_file"]
    if not preview.is_file():
        raise ValueError("Missing animated preview.")
    count = sum(c["command"] == "paint_path" for c in commands)
    print(f"A4 demo passed: {len(commands)} commands, {count} continuous paths.")
    print(f"Open in a browser: {preview.as_uri()}")
    if open_preview:
        import webbrowser
        if not webbrowser.open(preview.as_uri()):
            print("No browser available. Open the file above manually.")
    return 0


def test(args):
    suites = {key: value["tests"] for key, value in MANIFEST["routes"].items() if value["tests"]}
    suites["project"] = "tests"
    selected = args.suite or list(suites)
    invalid = set(selected) - set(suites)
    if invalid:
        raise ValueError(f"Unknown suites: {', '.join(sorted(invalid))}")
    results = []
    for suite in selected:
        print(f"\n=== {suite} (isolated process) ===", flush=True)
        results.append(run([sys.executable, "-m", "unittest", "discover", "-s", suites[suite], "-q"]))
    if args.with_ros:
        print("\n=== ROS Python tests (requires sourced Humble workspace) ===", flush=True)
        results.append(run([sys.executable, "-m", "pytest", "ros2/robross_painter/test", "-q"]))
    print("\nFull ROS C++/ament tests: use colcon test in the documented workspace.")
    return int(any(results))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    preview = commands.add_parser("demo", help="Generate and verify the offline A4 demo")
    preview.add_argument("--open", action="store_true", help="Open the local animation in your browser")
    commands.add_parser("profiles", help="List artwork profiles and their routes")
    check = commands.add_parser("check", help="Check layout, links, configs, helpers and artifact hashes")
    check.add_argument("--validate-paths", action="store_true", help="Revalidate all committed command JSON files")
    generate_parser = commands.add_parser("generate", help="Generate an isolated local preview run")
    generate_parser.add_argument("--profile", default="demo_v1_a4_pen")
    generate_parser.add_argument("--seed", type=int, default=123)
    generate_parser.add_argument("--output-dir", help="New output/local_<name> directory, relative to the repository root")
    generate_parser.add_argument("--source", help="Source-image override (paths relative to repo root)")
    generate_parser.add_argument("--allow-api", action="store_true")
    tests = commands.add_parser("test", help="Run route suites in separate Python processes")
    tests.add_argument("--suite", action="append", help="mondrian, sketch, image_to_mondrian, gemini_mondrian, line_art or project; repeatable")
    tests.add_argument("--with-ros", action="store_true")
    args = parser.parse_args()
    try:
        if args.command == "demo":
            return demo(args.open)
        if args.command == "profiles":
            for path in sorted((ROOT / "configs").glob("*.json")):
                config = profile_config(path.stem)
                canvas = config["canvas"]
                print(f"{path.stem:36} {config['style']:20} {canvas['width_mm']:g} x {canvas['height_mm']:g} mm")
            return 0
        if args.command == "generate":
            return generate(args)
        if args.command == "test":
            return test(args)
        command = [sys.executable, str(Path(__file__).with_name("check_repository.py"))]
        if args.validate_paths:
            command.append("--validate-paths")
        return run(command)
    except (ValueError, OSError, KeyError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
