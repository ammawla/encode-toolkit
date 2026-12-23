"""The plugin folder must stay installable and within what Anthropic's plugin directory accepts.

The directory's validator runs in its developer portal; these tests keep the rules that can
be checked offline from regressing: the server source, license and skills bundled in plugin/
are copies of the originals, the server starts the way the directory requires of a Python
server, and no file breaks the directory's size and type limits.
"""

from __future__ import annotations

import filecmp
import json
import re
import struct
from pathlib import Path

import pytest

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10
    import tomli as tomllib

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugin"
MANIFEST = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))

# https://claude.com/docs/plugins/pre-submission-checklist
MAX_FILE_BYTES = 256 * 1024
MAX_FILES = 512
MIN_README_WORDS = 40
ICON_MIN_PX, ICON_MAX_PX, ICON_MAX_BYTES = 512, 2048, 2 * 1024 * 1024
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}
SYSTEM_FILES = {".DS_Store", "Thumbs.db", "desktop.ini", "__MACOSX"}
# the command the directory prescribes for a Python MCP server, in its order
UV_RUN_ARGS = [
    "run",
    "--directory",
    "${CLAUDE_PLUGIN_ROOT}",
    "--project",
    "${CLAUDE_PLUGIN_ROOT}",
    "--frozen",
    "--isolated",
    "--no-dev",
    "--no-build",
    "--no-config",
    "--no-python-downloads",
    "${CLAUDE_PLUGIN_ROOT}/server.py",
]
# files a developer's machine leaves behind that git never ships
LOCAL_ONLY = {"__pycache__", "results", ".venv"}


def _shipped_files() -> list[Path]:
    return [p for p in PLUGIN.rglob("*") if p.is_file() and not LOCAL_ONLY.intersection(p.relative_to(PLUGIN).parts)]


def _differences(original: Path, copy: Path) -> list[str]:
    """Paths that differ between two directory trees, ignoring bytecode caches."""
    found: list[str] = []

    def walk(cmp: filecmp.dircmp) -> None:
        found.extend(f"{cmp.left}/{name}" for name in cmp.left_only + cmp.right_only + cmp.diff_files + cmp.funny_files)
        for sub in cmp.subdirs.values():
            walk(sub)

    walk(filecmp.dircmp(original, copy, ignore=["__pycache__"]))
    return found


@pytest.mark.parametrize(
    ("original", "copy"),
    [
        ("src/encode_connector", "plugin/encode_connector"),
        ("skills", "plugin/skills"),
        ("agents", "plugin/agents"),
        ("commands", "plugin/commands"),
    ],
)
def test_bundled_copies_match_their_originals(original: str, copy: str):
    assert _differences(ROOT / original, ROOT / copy) == [], (
        f"run: rsync -a --delete --exclude __pycache__ {original}/ {copy}/"
    )


def test_bundled_license_is_the_repository_license():
    assert (PLUGIN / "LICENSE").read_bytes() == (ROOT / "LICENSE").read_bytes()


def test_server_starts_the_way_the_directory_requires():
    servers = json.loads((PLUGIN / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"]
    assert list(servers) == ["encode-toolkit"]
    server = servers["encode-toolkit"]
    assert server["command"] == "uv"
    assert server["args"] == UV_RUN_ARGS
    assert (PLUGIN / "server.py").is_file()


def test_credentials_reach_the_server_only_through_plugin_options():
    env = json.loads((PLUGIN / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"]["encode-toolkit"]["env"]
    assert env == {
        "ENCODE_ACCESS_KEY": "${user_config.encode_access_key}",
        "ENCODE_SECRET_KEY": "${user_config.encode_secret_key}",
    }
    for option in ("encode_access_key", "encode_secret_key"):
        declared = MANIFEST["userConfig"][option]
        assert declared["sensitive"] is True
        # Cowork does not prompt for options: without a default it would skip the server
        assert declared["default"] == ""
        assert "required" not in declared


def test_plugin_dependencies_are_the_packages_the_server_declares():
    package = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    plugin = tomllib.loads((PLUGIN / "pyproject.toml").read_text(encoding="utf-8"))
    # the directory accepts no build-system or tool tables and no dynamic fields beside a lockfile
    assert set(plugin) == {"project"}
    assert "dynamic" not in plugin["project"]
    assert plugin["project"]["requires-python"] == package["requires-python"]
    # the server needs the mcp package, not the command-line extra the PyPI package also installs
    assert plugin["project"]["dependencies"] == [d.replace("mcp[cli]", "mcp") for d in package["dependencies"]]


def test_lockfile_pins_every_dependency_to_a_pypi_wheel():
    lock = tomllib.loads((PLUGIN / "uv.lock").read_text(encoding="utf-8"))
    packages = {p["name"]: p for p in lock["package"]}
    declared = tomllib.loads((PLUGIN / "pyproject.toml").read_text(encoding="utf-8"))["project"]["dependencies"]
    for requirement in declared:
        assert re.split(r"[<>=!~\[ ]", requirement, maxsplit=1)[0] in packages
    for name, package in packages.items():
        if "virtual" in package["source"]:
            continue
        assert package["source"] == {"registry": "https://pypi.org/simple"}, name
        assert package.get("wheels"), f"{name} has no wheel: uv run --no-build could not install it"
        assert all(w["hash"].startswith("sha256:") for w in package["wheels"]), name


def test_versions_agree():
    package_version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    plugin_project = tomllib.loads((PLUGIN / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    assert MANIFEST["version"] == plugin_project == package_version


def test_no_file_breaks_the_directory_limits():
    files = _shipped_files()
    assert len(files) <= MAX_FILES
    too_big = [
        str(p.relative_to(PLUGIN))
        for p in files
        if p.suffix not in IMAGE_SUFFIXES and p.stat().st_size >= MAX_FILE_BYTES
    ]
    assert too_big == []
    assert [str(p) for p in files if SYSTEM_FILES.intersection(p.parts)] == []
    assert [str(p) for p in PLUGIN.rglob("*") if p.is_symlink()] == []


def test_every_shipped_file_is_text_or_an_image():
    for path in _shipped_files():
        if path.suffix in IMAGE_SUFFIXES - {".svg"}:
            continue
        path.read_text(encoding="utf-8")


def test_readme_meets_the_directory_minimum_and_installs_from_the_marketplace():
    readme = (PLUGIN / "README.md").read_text(encoding="utf-8")
    prose = re.sub(r"```.*?```", "", readme, flags=re.S)
    assert len(prose.split()) >= MIN_README_WORDS
    assert "/plugin install encode-toolkit --marketplace ammawla/encode-toolkit" in readme


def test_icon_is_a_square_png_the_directory_accepts():
    icon = PLUGIN / MANIFEST["icon"]
    data = icon.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    width, height = struct.unpack(">II", data[16:24])
    assert width == height
    assert ICON_MIN_PX <= width <= ICON_MAX_PX
    assert len(data) < ICON_MAX_BYTES


def test_manifest_has_what_the_directory_listing_reads():
    assert re.fullmatch(r"[a-z0-9]([a-z0-9-]{0,62}[a-z0-9])?", MANIFEST["name"])
    for field in ("displayName", "description", "version", "license"):
        assert MANIFEST[field]
    assert MANIFEST["author"]["name"]
    for field in ("homepage", "documentationUrl", "supportUrl", "privacyPolicyUrl"):
        assert MANIFEST[field].startswith("https://"), field
    assert {"www.encodeproject.org"} <= set(MANIFEST["network"]["hosts"])


def test_marketplace_lists_the_plugin_under_its_manifest_name():
    marketplace = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    entry = next(p for p in marketplace["plugins"] if p["source"] == "./plugin")
    assert entry["name"] == MANIFEST["name"]


def _versions_stated(value: object) -> list[str]:
    """Every "version" value in a parsed manifest, at any depth."""
    if isinstance(value, dict):
        own = [v for k, v in value.items() if k == "version" and isinstance(v, str)]
        return own + [found for v in value.values() for found in _versions_stated(v)]
    if isinstance(value, list):
        return [found for v in value for found in _versions_stated(v)]
    return []


@pytest.mark.parametrize(
    "manifest",
    [
        ".claude-plugin/plugin.json",
        ".claude-plugin/marketplace.json",
        ".cursor-plugin/plugin.json",
        ".cursor-plugin/marketplace.json",
        "server.json",
        "package.json",
    ],
)
def test_every_manifest_states_the_release_version(manifest: str):
    stated = _versions_stated(json.loads((ROOT / manifest).read_text(encoding="utf-8")))
    assert stated and set(stated) == {MANIFEST["version"]}


@pytest.mark.parametrize("manifest", [".claude-plugin/plugin.json", ".cursor-plugin/plugin.json"])
def test_repository_root_manifests_start_the_release_they_describe(manifest: str):
    """`npx encode-toolkit@latest` would run whatever npm serves that day, not this version's server."""
    server = json.loads((ROOT / manifest).read_text(encoding="utf-8"))["mcpServers"]["encode-toolkit"]
    assert (server["command"], server["args"]) == ("npx", ["-y", f"encode-toolkit@{MANIFEST['version']}"])
