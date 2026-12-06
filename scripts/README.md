# Scripts

Bash helpers for creating the .NET templates, adding some additional files, and updating Nuget packages.

## Plugin packages

`skills/` contains the canonical skill sources. The root `plugins/` directory and
`.claude-plugin/marketplace.json` are generated copies for distribution. After
changing a skill or plugin grouping, run `python .\scripts\build_plugins.py`.
Use `python .\scripts\build_plugins.py --check` to verify the generated packages
without changing files.

## Testing

The `tests/` folder contains Python test scripts. Real starter checks access NuGet feeds and may take
several minutes. Godot setup checks require `godot-mono` on PATH.

```powershell
# Project-script tests only
python -m unittest discover -s .\scripts\tests -p test_scripts.py -v

# Project config copying and existing skill preservation tests
python -m unittest discover -s .\scripts\tests -p test_scripts.py -k test_defaults -v

# Installer tests only
python -m unittest discover -s .\scripts\tests -p test_install.py -v

# All test suites
python -m unittest discover -s .\scripts\tests -v
```

Project script tests create temporary generated projects to run against. They build projects and invoke their tests, and cover:

- Plugin skills matching the skills/ folder and that AI can see them
- Missing config files getting copied over
- Existing config and skills not being touched
- Package updates
- Failure propagation
- Local Git initialization
- Godot bootstrap/restructure/rerun behavior (skipped when Godot is unavailable)

Installer script tests use isolated feeds, Nuget configs, profiles, and .NET and CLI homes, and also disable Windows user PATH changes. They cover:

- Fresh/partial/repeated installation
- Snapshot independence
- PATH/profile deduplication
- Unmanaged-folder protection
- Package comparison
- Consumer restore/build. They use isolated feeds, NuGet configs, profiles, and .NET
