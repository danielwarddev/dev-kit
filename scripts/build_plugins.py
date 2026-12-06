import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]

PLUGINS = {
    "dev-kit-core": {
        "description": "Project-agnostic development skills",
        "skills": ("feature-specs",),
    },
    "dev-kit-dotnet": {
        "description": "C# and .NET development skills",
        "skills": ("csharp-standards", "mutation-testing"),
    },
    "dev-kit-blazor": {
        "description": "Blazor frontend development skills",
        "skills": ("blazor-frontend", "ui-design"),
    },
    "dev-kit-typescript": {
        "description": "TypeScript and React development skills",
        "skills": ("typescript-standards", "ui-design"),
    },
    "dev-kit-godot": {
        "description": "Godot development, game art, and audio skills",
        "skills": (
            "godot-engine",
            "godot-playtesting",
            "aseprite",
            "pixel-art-design",
            "strudel-music",
            "ui-design",
        ),
    },
}


def json_bytes(data):
    return (json.dumps(data, indent=2) + "\n").encode("utf-8")


def source_files(source):
    result = subprocess.run(
        [
            "git", "ls-files", "--cached", "--others", "--exclude-standard",
            "-z", "--", source.relative_to(ROOT).as_posix(),
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
    )
    for filename in result.stdout.split(b"\0"):
        if filename:
            path = ROOT / Path(os.fsdecode(filename))
            if path.is_file():
                yield path


def expected_files():
    files = {
        Path(".claude-plugin/marketplace.json"): json_bytes({
            "name": "dward-dev-kit",
            "description": "Optional development plugins grouped by project type",
            "owner": {"name": "danielwarddev"},
            "plugins": [
                {
                    "name": name,
                    "source": f"./plugins/{name}",
                    "description": details["description"],
                }
                for name, details in PLUGINS.items()
            ],
        }),
    }

    for name, details in PLUGINS.items():
        plugin_root = Path("plugins") / name
        files[plugin_root / ".claude-plugin" / "plugin.json"] = json_bytes({
            "name": name,
            "description": details["description"],
            "author": {"name": "danielwarddev"},
        })

        for skill in details["skills"]:
            source = ROOT / "skills" / skill
            if not (source / "SKILL.md").is_file():
                raise FileNotFoundError(f"Missing skill source: {source / 'SKILL.md'}")

            for path in source_files(source):
                relative = path.relative_to(source)
                files[plugin_root / "skills" / skill / relative] = path.read_bytes()

    return files


def check_packages():
    expected = expected_files()
    actual = {}
    for base in (ROOT / ".claude-plugin", ROOT / "plugins"):
        if base.exists():
            for path in base.rglob("*"):
                if path.is_file():
                    actual[path.relative_to(ROOT)] = path.read_bytes()

    missing = sorted(expected.keys() - actual.keys())
    unexpected = sorted(actual.keys() - expected.keys())
    changed = sorted(
        path for path in expected.keys() & actual.keys()
        if expected[path] != actual[path]
    )

    if missing or unexpected or changed:
        for label, paths in (
            ("Missing", missing),
            ("Unexpected", unexpected),
            ("Out of date", changed),
        ):
            for path in paths:
                print(f"{label}: {path.as_posix()}", file=sys.stderr)
        return 1

    print("Plugin packages are up to date.")
    return 0


def build_packages():
    files = expected_files()
    for name in PLUGINS:
        plugin_root = ROOT / "plugins" / name
        if plugin_root.exists():
            shutil.rmtree(plugin_root)

    for path, content in files.items():
        destination = ROOT / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(content)


def main():
    parser = argparse.ArgumentParser(description="Build the dev-kit plugin packages.")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check generated packages without changing files.",
    )
    arguments = parser.parse_args()

    if arguments.check:
        return check_packages()

    build_packages()
    print("Built plugin packages from skills/.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
