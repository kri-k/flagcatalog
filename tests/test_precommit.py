"""Run the actual pre-commit command against a disposable Git repository."""

import os
import subprocess
import sys


def test_precommit_checks_a_src_application(tmp_path):
    source = tmp_path / "src" / "demoapp"
    source.mkdir(parents=True)
    (source / "__init__.py").write_text("")
    definitions = source / "flags.py"
    definitions.write_text(
        "from flagcatalog import FlagEnum, flag\nclass Flags(FlagEnum):\n A = flag()\n"
    )
    environment = dict(
        os.environ, PYTHONPATH=str(tmp_path / "src"), PRE_COMMIT_HOME=str(tmp_path / "cache")
    )

    def run(*args):
        return subprocess.run(args, cwd=tmp_path, env=environment, capture_output=True, text=True)

    assert run("git", "init").returncode == 0
    assert (
        run(
            sys.executable, "-m", "flagcatalog", "demoapp.flags:Flags", "-o", "flags.json"
        ).returncode
        == 0
    )
    # Quote the executable for paths containing spaces (also works on Windows).
    import json

    entry = json.dumps(f'"{sys.executable}" -m flagcatalog')
    (tmp_path / ".pre-commit-config.yaml").write_text(
        "repos:\n- repo: local\n  hooks:\n  - id: catalog\n    name: Catalog\n"
        f"    entry: {entry}\n    language: system\n"
        "    args: [demoapp.flags:Flags, -o, flags.json, --check]\n"
        "    pass_filenames: false\n    always_run: true\n"
    )
    assert run("git", "add", "src", "flags.json", ".pre-commit-config.yaml").returncode == 0
    result = run(sys.executable, "-m", "pre_commit", "run", "--all-files")
    assert result.returncode == 0, result.stdout + result.stderr
    definitions.write_text(definitions.read_text() + " B = flag()\n")
    result = run(sys.executable, "-m", "pre_commit", "run", "--all-files")
    assert result.returncode == 1, result.stdout + result.stderr
    assert "Outdated catalog" in result.stdout
