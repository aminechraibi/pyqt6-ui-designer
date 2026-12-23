import os
import shutil
import subprocess
import sys
from pathlib import Path


def test_relocated_install(tmp_path):
    original = Path(__file__).resolve().parents[1]
    install = tmp_path / "skills with spaces" / "pyqt6-ui-designer"
    for folder in ("examples", "assets", "references", "scripts", "docs", ".github"):
        shutil.copytree(
            original / folder,
            install / folder,
            ignore=shutil.ignore_patterns("__pycache__"),
        )
    for filename in ("VERSION", "SKILL.md", "README.md", "CHANGELOG.md"):
        shutil.copyfile(original / filename, install / filename)
    subprocess.run(
        [sys.executable, install / "scripts" / "validate.py"], cwd=tmp_path, check=True
    )
    env = dict(os.environ, PYTHONPATH=str(install), QT_QPA_PLATFORM="offscreen")
    subprocess.run(
        [
            sys.executable,
            "-c",
            "from examples.showcase import create; app,w=create(); w.show(); app.processEvents(); assert not w.grab().isNull()",
        ],
        cwd=tmp_path,
        env=env,
        check=True,
        timeout=60,
    )
