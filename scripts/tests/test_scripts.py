import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET


KIT = Path(__file__).resolve().parents[2]
BASH = (
    r"C:\Program Files\Git\bin\bash.exe"
    if os.name == "nt" else shutil.which("bash")
)
ENVIRONMENT = os.environ | {
    "MSBUILDDISABLENODEREUSE": "1",
    "DOTNET_CLI_USE_MSBUILD_SERVER": "0",
    "DOTNET_ADD_GLOBAL_TOOLS_TO_PATH": "false",
    "UseSharedCompilation": "false",
}
LOCAL_GIT = '''
    export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
    export GIT_AUTHOR_NAME="Fixture" GIT_AUTHOR_EMAIL="fixture@example.invalid"
    export GIT_COMMITTER_NAME="$GIT_AUTHOR_NAME" GIT_COMMITTER_EMAIL="$GIT_AUTHOR_EMAIL"
'''


def run_bash(directory, command, *arguments, timeout=600):
    prelude = (
        'native_path() { cygpath -u "$1"; }; '
        if os.name == "nt" else 'native_path() { printf "%s" "$1"; }; '
    )
    return subprocess.run(
        [BASH, "-c", prelude + command, "test", *map(str, arguments)],
        cwd=directory, env=ENVIRONMENT, capture_output=True, text=True, timeout=timeout,
    )


class PluginTests(unittest.TestCase):
    def test_generated_plugin_packages_match_canonical_skills(self):
        result = subprocess.run(
            [sys.executable, str(KIT / "scripts" / "build_plugins.py"), "--check"],
            cwd=KIT, capture_output=True, text=True, encoding="utf-8",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    @unittest.skipUnless(shutil.which("claude"), "Requires Claude Code")
    def test_claude_validates_plugin_and_marketplace(self):
        with tempfile.TemporaryDirectory(prefix="dev-kit-claude-") as directory:
            environment = ENVIRONMENT | {"CLAUDE_CONFIG_DIR": directory}
            paths = [KIT, *sorted((KIT / "plugins").iterdir())]
            for path in paths:
                result = subprocess.run(
                    [shutil.which("claude"), "plugin", "validate", str(path)],
                    cwd=directory, env=environment, capture_output=True,
                    text=True, encoding="utf-8", errors="replace", timeout=60,
                )
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    @unittest.skipUnless(shutil.which("copilot"), "Requires Copilot CLI")
    def test_copilot_discovers_all_plugin_skills(self):
        with tempfile.TemporaryDirectory(prefix="dev-kit-copilot-") as directory:
            environment = ENVIRONMENT | {
                "COPILOT_HOME": str(Path(directory) / "home"),
                "COPILOT_CACHE_HOME": str(Path(directory) / "cache"),
                "COPILOT_PLUGIN_DIR_ONLY": "true",
            }
            for plugin in sorted((KIT / "plugins").iterdir()):
                result = subprocess.run(
                    [shutil.which("copilot"), "--plugin-dir", str(plugin),
                     "skill", "list", "--json"],
                    cwd=directory, env=environment, capture_output=True,
                    text=True, encoding="utf-8", errors="replace", timeout=60,
                )
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                discovered = {skill["name"] for skill in json.loads(result.stdout)
                              if skill["source"] == "plugin"}
                expected = {path.name for path in (plugin / "skills").iterdir()
                            if path.is_dir() and (path / "SKILL.md").is_file()}
                self.assertEqual(discovered, expected, plugin.name)


@unittest.skipUnless(BASH and shutil.which("dotnet"), "Requires Bash and .NET")
class ScriptTests(unittest.TestCase):
    def setUp(self):
        self.workspace = tempfile.TemporaryDirectory(prefix="Dward script tests ")
        self.addCleanup(self.workspace.cleanup)
        self.root = Path(self.workspace.name)

    def assert_succeeded(self, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_defaults_copy_config_without_project_skills(self):
        target = self.root / "standard"
        target.mkdir()
        for _ in range(2):
            self.assert_succeeded(run_bash(
                self.root,
                'bash "$(native_path "$1")" "$(native_path "$2")"',
                KIT / "scripts" / "apply-project-files", target,
            ))
        self.assertFalse((target / ".claude" / "skills").exists())
        self.assertFalse((target / "CLAUDE.md").exists())
        for name in (".editorconfig", "Directory.Build.props", "AGENTS.md"):
            self.assertEqual(
                (target / name).read_bytes(), (KIT / "config" / name).read_bytes(),
            )

    def test_blazor_wrapper_applies_defaults(self):
        command = '''
            dotnet() {
                if [[ "$1" == new ]]; then
                    while [[ $# -gt 0 ]]; do
                        if [[ "$1" == -o ]]; then
                            mkdir -p "$2"
                            return
                        fi
                        shift
                    done
                    return 1
                fi
            }
            export -f dotnet
            bash "$(native_path "$1")" -n Example -o "$(native_path "$2")" --skip-package-update
        '''
        self.assert_succeeded(run_bash(
            self.root, command,
            KIT / "scripts" / "new-ai-ready-mudblazor-app", self.root,
        ))
        self.assertEqual(
            (self.root / "Example" / "AGENTS.md").read_bytes(),
            (KIT / "config" / "AGENTS.md").read_bytes(),
        )

    def test_defaults_preserve_existing_files_and_skill_directories(self):
        target = self.root / "existing project"
        target.mkdir()
        (target / "AGENTS.md").write_text("custom instructions", encoding="utf-8")
        (target / "CLAUDE.md").write_text("custom Claude instructions", encoding="utf-8")
        skill = target / ".claude" / "skills" / "csharp-standards"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("custom skill", encoding="utf-8")
        references = skill / "references"
        references.mkdir()
        (references / "godot-development.md").write_text("custom reference", encoding="utf-8")
        for _ in range(2):
            self.assert_succeeded(run_bash(
                self.root, 'bash "$(native_path "$1")" "$(native_path "$2")"',
                KIT / "scripts" / "apply-project-files", target,
            ))
        self.assertEqual((target / "AGENTS.md").read_text(), "custom instructions")
        self.assertEqual((target / "CLAUDE.md").read_text(), "custom Claude instructions")
        self.assertEqual((skill / "SKILL.md").read_text(), "custom skill")
        self.assertEqual(sorted(path.name for path in skill.iterdir()), ["SKILL.md", "references"])
        self.assertEqual((references / "godot-development.md").read_text(), "custom reference")
        self.assertEqual(
            (target / ".editorconfig").read_bytes(),
            (KIT / "config" / ".editorconfig").read_bytes(),
        )

    def test_wrappers_generate_buildable_personalized_projects(self):
        hive = self.root / "hive"
        self.assert_succeeded(subprocess.run(
            ["dotnet", "new", "install", str(KIT / "templates"),
             "--debug:custom-hive", str(hive)],
            env=ENVIRONMENT, capture_output=True, text=True, timeout=60,
        ))
        command = '''
            export TEMPLATE_TEST_HIVE="$(native_path "$3")"
            dotnet() {
                if [[ "$1" == new ]]; then
                    command dotnet "$@" --debug:custom-hive "$TEMPLATE_TEST_HIVE"
                else
                    command dotnet "$@"
                fi
            }
            export -f dotnet
            bash "$(native_path "$1")" -n "$4" -o "$(native_path "$2")" "${@:5}"
        '''
        for starter in ("console", "library", "mudblazor"):
            for skip_solution in (False, True):
                with self.subTest(starter=starter, skip_solution=skip_solution):
                    name = starter.title() + ("Existing" if skip_solution else "Fresh")
                    flags = ["--skip-solution", "--skip-package-update"] if skip_solution else []
                    result = run_bash(
                        self.root, command,
                        KIT / "scripts" / f"new-ai-ready-{starter}-app"
                        if starter != "library" else KIT / "scripts" / "new-ai-ready-library",
                        self.root, hive, name, *flags,
                    )
                    self.assert_succeeded(result)
                    output = self.root / name
                    for filename in (".editorconfig", "Directory.Build.props", "AGENTS.md"):
                        self.assertEqual((output / filename).exists(), not skip_solution)
                        if not skip_solution:
                            self.assertEqual(
                                (output / filename).read_bytes(),
                                (KIT / "config" / filename).read_bytes(),
                            )
                    self.assertFalse((output / ".claude" / "skills").exists())
                    self.assertFalse((output / "CLAUDE.md").exists())
                    for project in output.glob("*/*.csproj"):
                        references = ET.parse(project).findall(".//PackageReference")
                        analyzer = next(
                            item for item in references if item.get("Include") == "Dward.Analyzers"
                        )
                        self.assertEqual(analyzer.get("PrivateAssets"), "all")
                        self.assertNotIn("*", analyzer.get("Version", ""))
                        self.assertFalse(any("Godot" in item.get("Include", "") for item in references))
                        self.assert_succeeded(subprocess.run(
                            ["dotnet", "build", str(project), "--no-restore", "-v", "quiet"],
                            cwd=output, env=ENVIRONMENT, capture_output=True, text=True, timeout=180,
                        ))
                        if ".UnitTests" in project.stem:
                            self.assert_succeeded(subprocess.run(
                                ["dotnet", "test", str(project), "--no-build",
                                 "--no-restore", "-v", "quiet"],
                                cwd=output, env=ENVIRONMENT, capture_output=True, text=True, timeout=180,
                            ))
                    result = run_bash(
                        self.root, command,
                        KIT / "scripts" / "new-ai-ready-library",
                        self.root, hive, name, "--skip-package-update",
                    )
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("Refusing to overwrite", result.stderr)

    def test_package_update_failure_is_not_reported_as_success(self):
        (self.root / "Consumer.csproj").write_text(
            '<Project Sdk="Microsoft.NET.Sdk"><ItemGroup>'
            '<PackageReference Include="Missing.Package" Version="1.0.0" />'
            '</ItemGroup></Project>', encoding="utf-8",
        )
        result = run_bash(
            self.root,
            'dotnet() { return 1; }; export -f dotnet; '
            'bash "$(native_path "$1")" "$(native_path "$2")"',
            KIT / "scripts" / "update-packages", self.root,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Completed with failures", result.stderr)

    def test_up_to_date_packages_are_restored_and_treated_as_success(self):
        (self.root / "Consumer.csproj").touch()
        result = run_bash(
            self.root, '''
            dotnet() {
                if [[ "$1" == package ]]; then return 2; fi
                echo "Restoring current packages"
            }
            export -f dotnet
            bash "$(native_path "$1")" "$(native_path "$2")"
            ''', KIT / "scripts" / "update-packages", self.root,
        )
        self.assert_succeeded(result)
        self.assertIn("Restoring current packages", result.stdout)

    def test_restore_failure_after_no_package_updates_is_propagated(self):
        (self.root / "Consumer.csproj").touch()
        result = run_bash(
            self.root, '''
            dotnet() {
                if [[ "$1" == package ]]; then return 2; fi
                return 1
            }
            export -f dotnet
            bash "$(native_path "$1")" "$(native_path "$2")"
            ''', KIT / "scripts" / "update-packages", self.root,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Completed with failures", result.stderr)

    def test_wrapper_propagates_package_update_failure(self):
        result = run_bash(
            self.root, '''
            dotnet() {
                if [[ "$1" != new ]]; then return 1; fi
                while [[ "$1" != -o ]]; do shift; done
                mkdir -p "$2"
                printf '%s' '<Project><ItemGroup><PackageReference Include="Missing.Package" Version="1.0.0" /></ItemGroup></Project>' > "$2/Consumer.csproj"
            }
            export -f dotnet
            bash "$(native_path "$1")" -n Failure -o "$(native_path "$2")"
            ''', KIT / "scripts" / "new-ai-ready-library", self.root,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Completed with failures", result.stderr)
        self.assertNotIn("is ready at", result.stdout)

    def test_ghinit_local_only_is_repeatable_and_preserves_ignore(self):
        (self.root / ".gitignore").write_text("custom-ignore\n", encoding="utf-8")
        for _ in range(2):
            self.assert_succeeded(run_bash(
                self.root, LOCAL_GIT + 'bash "$(native_path "$1")" --localOnly',
                KIT / "scripts" / "ghinit",
            ))
        self.assertEqual((self.root / ".gitignore").read_text(), "custom-ignore\n")
        result = subprocess.run(
            ["git", "-C", str(self.root), "remote"],
            capture_output=True, text=True, timeout=30,
        )
        self.assert_succeeded(result)
        self.assertEqual(result.stdout.strip(), "")

    def test_godot_bootstrap_and_restructure_preserve_defaults_on_rerun(self):
        engine = shutil.which("godot-mono")
        if not engine:
            self.skipTest("Requires the Godot .NET CLI")
        for bootstrap in (False, True):
            with self.subTest(bootstrap=bootstrap):
                parent = self.root / ("bootstrap" if bootstrap else "restructure")
                parent.mkdir()
                name = "Fixture"
                root = parent / name if bootstrap else parent
                if not bootstrap:
                    (root / "project.godot").write_text(
                        'config_version=5\n[application]\nconfig/name="Fixture"\n'
                        '[dotnet]\nproject/assembly_name="Fixture"\n',
                        encoding="utf-8",
                    )
                    (root / ".editorconfig").write_text("root = true\n", encoding="utf-8")
                args = ["--bootstrap", name] if bootstrap else []
                result = run_bash(
                    parent, LOCAL_GIT
                    + 'export GODOT_PATH="$(native_path "$2")"; '
                    + 'bash "$(native_path "$1")" "${@:3}"',
                    KIT / "scripts" / "godotcsharp", engine, *args,
                )
                self.assert_succeeded(result)
                self.assertFalse((root / ".claude" / "skills").exists())
                self.assertFalse((root / "CLAUDE.md").exists())
                for filename in ("AGENTS.md", "Directory.Build.props"):
                    self.assertEqual(
                        (root / filename).read_bytes(),
                        (KIT / "config" / filename).read_bytes(),
                    )
                if not bootstrap:
                    self.assertEqual((root / ".editorconfig").read_text(), "root = true\n")
                else:
                    self.assertEqual(
                        (root / ".editorconfig").read_bytes(),
                        (KIT / "config" / ".editorconfig").read_bytes(),
                    )
                resources = [root / ".editorconfig", root / ".gitattributes",
                             root / name / "icon.svg"]
                for file in resources:
                    file.write_bytes(file.read_bytes() + b"\n")
                before = {file: file.read_bytes() for file in resources}
                projects = sorted(root.glob("*/*.csproj"))
                manifests = {file: file.read_bytes() for file in projects}
                for file in projects:
                    content = file.read_text(encoding="utf-8")
                    if 'Include="Dward.Godot.Analyzers"' in content:
                        file.write_text(
                            content.replace('Include="Dward.Godot.Analyzers"', 'Include="Dward.Godot"'),
                            encoding="utf-8",
                        )
                self.assert_succeeded(run_bash(
                    root, 'bash "$(native_path "$1")"',
                    KIT / "scripts" / "godotcsharp",
                ))
                for file, content in (before | manifests).items():
                    self.assertEqual(file.read_bytes(), content)
                self.assert_succeeded(subprocess.run(
                    ["dotnet", "build", str(root / f"{name}.sln"), "-v", "quiet"],
                    cwd=root, env=ENVIRONMENT, capture_output=True, text=True, timeout=240,
                ))
                for project in projects:
                    if project.parent.name.endswith(".Core"):
                        continue
                    self.assert_succeeded(subprocess.run(
                        ["dotnet", "test", str(project), "--no-build",
                         "--no-restore", "-v", "quiet"],
                        cwd=root, capture_output=True, text=True, timeout=240,
                        env=ENVIRONMENT | {"GODOT_BIN": engine},
                    ))


if __name__ == "__main__":
    unittest.main()
