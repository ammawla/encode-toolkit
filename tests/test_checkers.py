"""The two documentation checkers CI runs: what they must flag and what they must let through."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from types import ModuleType

import pytest

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / ".github" / "scripts"


def _load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def docs_checker() -> ModuleType:
    return _load("check-skill-docs")


@pytest.fixture(scope="module")
def versions_checker() -> ModuleType:
    return _load("check-tool-versions")


def _output_problems(docs_checker: ModuleType, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, text: str) -> list[str]:
    contracts = docs_checker.tool_output_fields()  # read from the real server before ROOT moves
    doc = tmp_path / "doc.md"
    doc.write_text(text)
    monkeypatch.setattr(docs_checker, "ROOT", tmp_path)
    monkeypatch.setattr(docs_checker, "documents", lambda: [doc])
    return docs_checker.check_output_examples(contracts)


def test_life_stage_with_an_age_in_a_record_is_not_flagged(docs_checker, tmp_path, monkeypatch):
    """Records carry the portal's life stage and age ("child 16 years"), not a filter value."""
    text = (
        'Call: `encode_search_experiments(assay_title="Histone ChIP-seq")`\n\n'
        '```json\n{"results": [{"accession": "ENCSR133RZO", "life_stage": "child 16 years"}], "total": 1}\n```\n'
    )
    assert _output_problems(docs_checker, tmp_path, monkeypatch, text) == []


def test_a_life_stage_facet_term_outside_the_catalog_is_flagged(docs_checker, tmp_path, monkeypatch):
    text = (
        'Call: `encode_get_facets(assay_title="Histone ChIP-seq")`\n\n'
        '```json\n{"life_stage": [{"term": "childhood", "count": 3}]}\n```\n'
    )
    problems = _output_problems(docs_checker, tmp_path, monkeypatch, text)
    assert any('"life_stage": "childhood"' in problem for problem in problems)


def test_an_assay_title_outside_the_catalog_is_flagged_in_a_record(docs_checker, tmp_path, monkeypatch):
    text = (
        'Call: `encode_search_experiments(organ="liver")`\n\n'
        '```json\n{"results": [{"assay_title": "Histone ChIPseq"}], "total": 1}\n```\n'
    )
    problems = _output_problems(docs_checker, tmp_path, monkeypatch, text)
    assert any('"assay_title": "Histone ChIPseq"' in problem for problem in problems)


def test_a_numpy_pin_that_differs_between_image_and_environment_is_flagged(versions_checker):
    environment = "dependencies:\n  - numpy==1.23.5\n"
    dockerfile = "RUN pip3 install numpy==1.24.0\n"
    problems, _, compared = versions_checker.compare("chipseq", environment, dockerfile, {"numpy"})
    assert compared == 1
    assert problems == ["pipeline-chipseq: numpy is 1.24.0 in the Dockerfile but 1.23.5 in the environment"]
