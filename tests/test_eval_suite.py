"""Consistency checks for the plugin eval suite in plugin/evals/.

`claude plugin eval` needs model credentials, so these tests check offline what
would otherwise only fail at run time: the saved tools/list matches the server,
and every tool, skill and mock the suite names exists.
"""

import importlib.util
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
EVALS = ROOT / "plugin" / "evals"
SERVER = "encode-toolkit"
MCP_PREFIX = f"mcp__plugin_{SERVER}_{SERVER}__"
CASES = sorted(p.parent for p in EVALS.glob("*/prompt.md"))
SKILLS = {p.parent.name for p in (ROOT / "plugin" / "skills").glob("*/SKILL.md")}
COMMANDS = {p.stem for p in (ROOT / "plugin" / "commands").glob("*.md")}
PROMPT_KEYS = {
    "schema_version",
    "name",
    "description",
    "tags",
    "plugins",
    "runs",
    "expected_outcome",
    "model",
    "max_turns",
    "timeout_seconds",
    "allowed_tools",
    "append_system_prompt",
    "env",
}
GRADER_TYPES = {"regex", "tool_used", "tool_order", "file_exists", "llm", "baseline"}


def _scalar(value: str):
    """One frontmatter value, in the subset of YAML the suite uses: words, numbers, quotes, [lists]."""
    value = value.strip()
    if value.startswith("[") and value.endswith("]"):
        return [_scalar(item) for item in value[1:-1].split(",") if item.strip()]
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
        return value[1:-1]
    return int(value) if value.isdigit() else value


def _frontmatter(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    assert match, f"{path} has no frontmatter"
    meta = {}
    for line in match.group(1).splitlines():
        key, sep, value = line.partition(":")
        assert sep and key == key.strip(), f"{path}: unexpected frontmatter line {line!r}"
        meta[key] = _scalar(value)
    return meta, match.group(2)


def _generator():
    spec = importlib.util.spec_from_file_location("gen_eval_mocks", ROOT / ".github" / "scripts" / "gen-eval-mocks.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _saved_tools() -> dict:
    return json.loads((EVALS / "mocks" / SERVER / "_tools.json").read_text(encoding="utf-8"))


def test_the_suite_has_cases():
    assert len(CASES) >= 10


def test_saved_tools_list_matches_the_server():
    assert _saved_tools() == _generator().tools_json(), (
        "plugin/evals/mocks/encode-toolkit/_tools.json is stale: run .github/scripts/gen-eval-mocks.py"
    )


def test_every_mock_answers_a_real_tool():
    tools = {t["name"] for t in _saved_tools()["tools"]}
    mocks = list(EVALS.glob(f"*/mocks/{SERVER}/*.md"))
    assert mocks
    for mock in mocks:
        assert mock.stem in tools, f"{mock} mocks a tool the server does not have"
        meta, body = _frontmatter(mock)
        assert meta.get("type") in {"fixed", "agent"}
        if meta["type"] == "fixed":
            json.loads(body)


def test_no_recorded_mock_holds_a_path_from_the_machine_that_recorded_it():
    """Mocks ship with the plugin; a relative download_dir would record the recorder's home folder."""
    for mock in EVALS.rglob("*.md"):
        assert not re.search(r"/(?:Users|home)/[^/\s\"]+/", mock.read_text()), f"{mock} holds a local path"


@pytest.mark.parametrize("case", CASES, ids=lambda p: p.name)
def test_case_files_are_well_formed(case: Path):
    meta, prompt = _frontmatter(case / "prompt.md")
    assert set(meta) <= PROMPT_KEYS
    assert prompt.strip()
    graders = sorted((case / "graders").glob("*.md"))
    assert graders, f"{case.name} has no graders"
    tools = {t["name"] for t in _saved_tools()["tools"]}
    for grader in graders:
        g, body = _frontmatter(grader)
        assert g["type"] in GRADER_TYPES, grader
        if g["type"] == "llm":
            assert "PASS" in body and "FAIL" in body, grader
        if g["type"] == "regex":
            re.compile(g["pattern"])
        if g["type"] != "tool_used":
            continue
        tool = g["tool"]
        if tool.startswith(MCP_PREFIX):
            assert tool.removeprefix(MCP_PREFIX) in tools, grader
            # the baseline arm has no plugin, so an MCP-call check must not count against it
            assert g.get("arm") in {"with-only", "both"}, grader
        if tool == "Skill" and "input_match" in g:
            named = set(re.findall(r"[a-z]+(?:-[a-z]+)+", g["input_match"])) - {SERVER}
            assert named and named <= SKILLS | COMMANDS, f"{grader} names a skill or command the plugin does not have"


def test_no_command_shares_a_name_with_a_skill():
    """Both are offered as /encode-toolkit:<name>; the same name twice leaves one of them unreachable."""
    assert SKILLS & COMMANDS == set()


def test_the_control_case_watches_every_skill_and_command():
    grader = (EVALS / "unrelated-request-no-skill" / "graders" / "no-plugin-skill.md").read_text()
    # input_match: "skill"\s*:\s*"(?:encode-toolkit:)?(?:<name>|<name>|...)"
    alternation = grader.split("(?:")[2].split(")")[0]
    assert set(alternation.split("|")) == SKILLS | COMMANDS


def test_the_mocks_were_recorded_for_the_cases_that_use_them():
    generator = _generator()
    for case, tool, _ in generator.FIXED_MOCKS + generator.AGENT_MOCKS:
        assert (EVALS / case / "mocks" / SERVER / f"{tool}.md").is_file(), (case, tool)
