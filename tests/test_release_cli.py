"""CLI and release smoke tests for physai-cli v1.0.0."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from physai import __version__

ROOT = Path(__file__).resolve().parents[1]


def test_cli_version_and_subcommands() -> None:
    ver = subprocess.run(
        [sys.executable, "-m", "physai.cli", "--version"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    assert __version__ in ver.stdout

    for cmd in (["ik", "--x", "0.55", "--y", "0.45"], ["trajectory", "--steps", "5"], ["safety-audit"]):
        proc = subprocess.run(
            [sys.executable, "-m", "physai.cli", *cmd],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            check=True,
        )
        assert isinstance(json.loads(proc.stdout), dict)


def test_release_metadata_files_present() -> None:
    for fname in ("pyproject.toml", "CHANGELOG.md", "SECURITY.md", "LICENSE", "README.md"):
        p = ROOT / fname
        assert p.is_file() and p.stat().st_size > 0
