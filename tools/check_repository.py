#!/usr/bin/env python3
"""Read-only repository integrity checks; requires only Python's standard library."""

import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads(Path(__file__).with_name("project_manifest.json").read_text(encoding="utf-8"))


def repository_files():
    result = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        cwd=ROOT, capture_output=True, check=True,
    )
    return sorted({name for name in result.stdout.decode("utf-8").split("\0") if name})


def implementation(path):
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    if tree.body and isinstance(tree.body[0], ast.Expr) and isinstance(tree.body[0].value, ast.Constant) and isinstance(tree.body[0].value.value, str):
        tree.body.pop(0)
    return ast.dump(tree, include_attributes=False)


def markdown_errors(path):
    """Check relative inline links, including linked thumbnails and heading links."""
    content = path.read_text(encoding="utf-8")
    for link in re.findall(r'\]\(([^)]+)\)', content):
        if re.match(r'[A-Za-z][A-Za-z0-9+.-]*:|^/|^<', link):
            continue
        filename, _, anchor = link.partition("#")
        target = path.parent / unquote(filename) if filename else path
        if not target.exists():
            yield f"Broken local link: {path.name} -> {link}"
        elif anchor and target.is_file() and target.suffix == ".md":
            # Repository headings use GitHub's simple ATX heading syntax.
            headings = re.findall(r"^#{1,6} +(.+)$", target.read_text(encoding="utf-8"), re.M)
            slugs = set()
            for heading in headings:
                base = re.sub(r"[^\w -]", "", heading.strip().lower()).replace(" ", "-")
                slug = base
                suffix = 0
                while slug in slugs:
                    suffix += 1
                    slug = f"{base}-{suffix}"
                slugs.add(slug)
            if unquote(anchor) not in slugs:
                yield f"Missing section: {path.name} -> {link}"


def check(validate_paths=False):
    errors = []
    files = []
    for name in repository_files():
        path = ROOT / name
        if not path.is_file():
            print(f"FAIL: Missing working tree file: {name}", file=sys.stderr)
            errors.append(name)
        else:
            files.append(path)
    if errors:
        return 1
    for path in files:
        relative = path.relative_to(ROOT).as_posix()
        for part in path.relative_to(ROOT).parts:
            if part != part.strip() or part.endswith(".") or re.search(r'[<>:"|?*]', part):
                errors.append(f"Nonportable filename: {relative!r}")
        if path.suffix == ".py":
            try:
                ast.parse(path.read_text(encoding="utf-8"), filename=relative)
            except (SyntaxError, UnicodeError) as error:
                errors.append(f"Python syntax/encoding: {relative}: {error}")
        if path.suffix == ".md":
            errors.extend(markdown_errors(path))
        if path.suffix == ".json":
            try:
                json.loads(path.read_text(encoding="utf-8"))
            except (ValueError, UnicodeError) as error:
                errors.append(f"JSON: {relative}: {error}")

    for canonical, copies in MANIFEST["copied_modules"].items():
        source = implementation(ROOT / canonical)
        for copy in copies:
            if implementation(ROOT / copy) != source:
                errors.append(f"Helper implementation drift: {copy} != {canonical}")

    outputs = set()
    for path in sorted((ROOT / "configs").glob("*.json")):
        config = json.loads(path.read_text(encoding="utf-8"))
        route = MANIFEST["routes"].get(config.get("style"))
        if route is None:
            errors.append(f"Unknown profile route: {path.name}")
            continue
        # Config loaders are stdlib-only. Isolated imports avoid sys.modules collisions.
        loader = ROOT / Path(route["scripts"][0]).parent / "config_loader.py"
        validation_code = (
            "import importlib.util,sys; "
            "s=importlib.util.spec_from_file_location('profile_loader',sys.argv[1]); "
            "m=importlib.util.module_from_spec(s);s.loader.exec_module(m);m.load_config(sys.argv[2])"
        )
        result = subprocess.run([sys.executable, "-X", "utf8", "-c", validation_code, str(loader), str(path)], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
        if result.returncode:
            errors.append(f"Config validation: {path.name}: {result.stderr.strip()}")
        output = config["output"]["directory"]
        if output != f"output/{path.stem}" or output in outputs:
            errors.append(f"Profile output directory mismatch/overlap: {path.name}: {output}")
        outputs.add(output)
        source = config.get("source_image", {}).get("path")
        if source and not (ROOT / source).is_file():
            errors.append(f"Missing source image: {path.name}: {source}")
        for script in route["scripts"]:
            if not (ROOT / script).is_file():
                errors.append(f"Missing route script: {script}")

    for name in ("hardware_a4.yaml", "hardware_4k_landscape.yaml"):
        text = (ROOT / "ros2/robross_painter/config" / name).read_text(encoding="utf-8")
        if re.findall(r'^\s+dry_run:\s*(\w+)\s*$', text, re.MULTILINE) != ["true"]:
            errors.append(f"Hardware template must default to dry_run true: {name}")

    manifest = json.loads((ROOT / "output/experiments/manifest.json").read_text(encoding="utf-8"))
    for record in manifest["artifacts"]:
        path = ROOT / record["path"]
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != record["sha256"]:
            errors.append(f"Experimental artifact missing/changed: {record['path']}")

    if validate_paths:
        spec = importlib.util.spec_from_file_location("path_checks", ROOT / "Image_Process/mondrian/path_validation.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        count = 0
        for path in files:
            if path.suffix != ".json" or not path.is_relative_to(ROOT / "output"):
                continue
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict) and "commands" in data:
                count += 1
                result = module.validate_painting_paths(data)
                if not result["passed"]:
                    errors.append(f"Path validation: {path.relative_to(ROOT)}: {result['errors']}")
        print(f"Revalidated {count} stored command files. This does not qualify hardware.")

    for error in errors:
        print(f"FAIL: {error}", file=sys.stderr)
    print(f"Checked {len(files)} files, {len(outputs)} profiles, helper copies and {len(manifest['artifacts'])} experiment hashes: {len(errors)} error(s).")
    return int(bool(errors))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--validate-paths", action="store_true")
    raise SystemExit(check(parser.parse_args().validate_paths))
