"""Verify pre-commit installs the wheel into its own managed environment."""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

wheel = Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    env = dict(os.environ, PRE_COMMIT_HOME=str(root / "cache"))
    subprocess.run(["git", "init", str(root)], check=True, capture_output=True)
    (root / "flags.py").write_text(
        "from flagcatalog import FlagEnum, flag\nclass Flags(FlagEnum):\n A = flag()\n"
    )
    config = (
        "repos:\n- repo: local\n  hooks:\n  - id: catalog\n    name: Catalog\n"
        "    language: python\n    entry: flagcatalog\n"
        f"    additional_dependencies: [{json.dumps(str(wheel))}]\n"
        "    args: [flags:Flags, --format, html, -o, flags.html]\n"
        "    pass_filenames: false\n    always_run: true\n"
    )
    path = root / ".pre-commit-config.yaml"
    path.write_text(config)
    subprocess.run(["git", "add", "flags.py", path.name], cwd=root, check=True)
    command = [sys.executable, "-m", "pre_commit", "run", "--all-files"]
    subprocess.run(command, cwd=root, env=env, check=True)
    assert (root / "flags.html").is_file()
    path.write_text(config.replace("-o, flags.html]", "-o, flags.html, --check]"))
    subprocess.run(command, cwd=root, env=env, check=True)
    (root / "flags.py").write_text((root / "flags.py").read_text() + " B = flag()\n")
    assert subprocess.run(command, cwd=root, env=env).returncode == 1
print("Isolated pre-commit hook passed")
