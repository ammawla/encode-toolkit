"""The seven workflows are this project's own: they are named "ENCODE Toolkit <assay> pipeline".

"ENCODE <assay> pipeline" is the name of ENCODE's own (ENCODE-DCC) pipeline, so using it for a
workflow shipped here would present the plugin as ENCODE's software.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
ASSAYS = {
    "chipseq": "ChIP-seq",
    "atacseq": "ATAC-seq",
    "rnaseq": "RNA-seq",
    "wgbs": "WGBS",
    "hic": "Hi-C",
    "dnaseseq": "DNase-seq",
    "cutandrun": "CUT&RUN",
}
PIPELINES = pytest.mark.parametrize("pipeline", sorted(ASSAYS))


def _description(path: Path) -> str:
    """The frontmatter description of a skill or agent file."""
    match = re.search(r'^description:\s*"?(.*?)"?\s*$', path.read_text(encoding="utf-8"), re.M)
    assert match, f"{path} has no description"
    return match.group(1)


@PIPELINES
def test_skill_and_agent_introduce_the_workflow_by_its_name(pipeline: str):
    name = f"ENCODE Toolkit {ASSAYS[pipeline]} pipeline"
    skill = ROOT / "skills" / f"pipeline-{pipeline}" / "SKILL.md"
    assert _description(skill).startswith(f"Run the {name}, an independent Nextflow workflow")
    assert _description(ROOT / "agents" / f"{pipeline}-pipeline.md").startswith(
        f"Run the {name}, an independent Nextflow"
    )
    assert f"\n# ENCODE Toolkit {ASSAYS[pipeline]} Pipeline" in skill.read_text(encoding="utf-8")


@PIPELINES
def test_workflow_report_image_and_config_carry_the_name(pipeline: str):
    name = f"ENCODE Toolkit {ASSAYS[pipeline]} pipeline"
    scripts = ROOT / "skills" / f"pipeline-{pipeline}" / "scripts"
    main = (scripts / "main.nf").read_text(encoding="utf-8")
    assert f"// {name}" in main
    assert f'multiqc --title "{name}" --filename multiqc_report' in main
    assert f'LABEL description="{name}' in (scripts / "Dockerfile").read_text(encoding="utf-8")
    assert (scripts / "nextflow.config").read_text(encoding="utf-8").splitlines()[1].startswith(f"// {name}")


@PIPELINES
def test_nothing_calls_the_workflow_the_encode_pipeline(pipeline: str):
    """Sentences about ENCODE's own pipeline are fine in prose; names, titles and labels are not."""
    assay = re.escape(ASSAYS[pipeline])
    encode_name = re.compile(rf"ENCODE {assay} (?:processing )?[Pp]ipeline")
    scripts = ROOT / "skills" / f"pipeline-{pipeline}" / "scripts"
    for path in (scripts / "main.nf", scripts / "Dockerfile", scripts / "nextflow.config"):
        assert not encode_name.search(path.read_text(encoding="utf-8")), path
    for path in (ROOT / "skills" / f"pipeline-{pipeline}" / "SKILL.md", ROOT / "agents" / f"{pipeline}-pipeline.md"):
        assert not encode_name.search(_description(path)), path
