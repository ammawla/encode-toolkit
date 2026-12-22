"""Tests for package metadata that guards against dependency breakage."""

import json
import os
import shutil
import subprocess
from importlib.metadata import requires
from pathlib import Path

import pytest
from packaging.requirements import Requirement


def _mcp_requirement() -> Requirement:
    requirements = [Requirement(r) for r in requires("encode-toolkit") or []]
    return next(r for r in requirements if r.name == "mcp")


class TestMcpDependencyBounds:
    """mcp 2.x removed mcp.server.fastmcp, which the server imports at startup."""

    def test_excludes_mcp_2x(self):
        assert not _mcp_requirement().specifier.contains("2.0.0")

    def test_allows_mcp_1x(self):
        assert _mcp_requirement().specifier.contains("1.30.0")


def test_package_version_matches_the_distribution():
    """encode_connector.__version__ used to be a hard-coded string that drifted from the release."""
    from importlib.metadata import version

    import encode_connector

    assert encode_connector.__version__ == version("encode-toolkit")


REPO_ROOT = Path(__file__).resolve().parent.parent


def _npm_version() -> str:
    return json.loads((REPO_ROOT / "package.json").read_text())["version"]


def test_npm_wrapper_version_matches_the_distribution():
    """index.js pins uvx to the npm version, so npm and PyPI must release in lockstep."""
    import encode_connector

    assert _npm_version() == encode_connector.__version__


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_npm_wrapper_pins_uvx_to_its_own_version(tmp_path):
    """An unpinned `uvx encode-toolkit` keeps running whatever version uv cached first."""
    args_file = tmp_path / "uvx_args"
    stub = tmp_path / "uvx"
    stub.write_text(f'#!/bin/sh\nprintf "%s\\n" "$@" > "{args_file}"\n')
    stub.chmod(0o755)
    env = {**os.environ, "PATH": f"{tmp_path}{os.pathsep}{os.environ['PATH']}"}

    result = subprocess.run(
        [shutil.which("node"), str(REPO_ROOT / "index.js")],
        env=env,
        capture_output=True,
        timeout=30,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert args_file.read_text().splitlines() == [f"encode-toolkit=={_npm_version()}"]
