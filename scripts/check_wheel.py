"""Verify a distribution's CLI in a clean environment with a src-layout consumer."""

import os
import subprocess
import sys
import tempfile
import venv
from pathlib import Path

wheel = Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    venv.create(root / "env", with_pip=True)
    bin_dir = root / "env" / ("Scripts" if os.name == "nt" else "bin")
    python = bin_dir / ("python.exe" if os.name == "nt" else "python")
    cli = bin_dir / ("flagcatalog.exe" if os.name == "nt" else "flagcatalog")
    subprocess.run([str(python), "-m", "pip", "install", "--no-deps", str(wheel)], check=True)
    source = root / "src" / "demoapp"
    source.mkdir(parents=True)
    (source / "__init__.py").write_text("")
    definitions = source / "flags.py"
    definitions.write_text(
        "from flagcatalog import FlagEnum, flag\nclass Flags(FlagEnum):\n A = flag()\n"
    )
    env = dict(os.environ, PYTHONPATH=str(root / "src"))
    for fmt in ("json", "html", "markdown"):
        args = [str(cli), "demoapp.flags:Flags", "--format", fmt, "-o", str(root / fmt)]
        subprocess.run(args, cwd=root, env=env, check=True)
        subprocess.run([*args, "--check"], cwd=root, env=env, check=True)
    definitions.write_text(definitions.read_text() + " B = flag()\n")
    for fmt in ("json", "html", "markdown"):
        args = [str(cli), "demoapp.flags:Flags", "--format", fmt, "-o", str(root / fmt), "--check"]
        assert subprocess.run(args, cwd=root, env=env).returncode == 1
print("Wheel CLI checks passed for JSON, HTML and Markdown")
