# Contributing to ENCODE Toolkit

Thank you for your interest in contributing to ENCODE Toolkit! This guide covers how to add new skills, improve existing ones, and submit changes.

## Skill Architecture

Each skill lives in `skills/{skill-name}/` with this structure:

```
skills/my-skill/
├── SKILL.md              # Required: Main skill file
├── references/           # Optional: Supplementary docs loaded on demand
│   └── detailed-guide.md
├── scripts/              # Optional: Executable code
│   └── validate.py
└── assets/               # Optional: Templates, configs
```

## SKILL.md Template

Every skill MUST include these sections:

```yaml
---
name: skill-name
description: >-
  One paragraph describing when this skill triggers and what it does.
  Include specific keywords that should activate this skill.
---
```

### Required Sections

1. **Overview** -- What the skill does and when to use it
2. **Key Literature** -- At least 2 peer-reviewed papers with DOIs and citation counts
3. **Workflow / Steps** -- Numbered steps with tool calls and parameters
4. **Code Examples** -- At least 1 complete workflow example
5. **Pitfalls & Edge Cases** -- At least 3 common mistakes with solutions
6. **Presenting Results** -- How to format and present outputs to the user
7. **Related Skills** -- Table linking to complementary skills
8. **$ARGUMENTS** -- Footer declaring skill arguments

### Literature Requirements

Every skill that provides scientific guidance MUST cite peer-reviewed literature:

- Include DOI for every citation
- Prefer papers with >100 citations for core methodology
- Include citation count as a credibility signal
- Use format: `Author et al., Year (Journal, ~N citations)`
- Reference ENCODE consortium papers where applicable

### Quality Standards

- Every workflow step must specify which MCP tool to use
- Code examples must be copy-pasteable (no pseudocode)
- Pitfalls must include the solution, not just the problem
- Presenting Results must specify format (table, list, narrative)
- Related Skills table must link to at least 3 other skills

## Adding External Database Skills

When adding a skill for an external database (GTEx, ClinVar, GWAS Catalog, etc.):

1. Use the database's public REST API -- no authentication required
2. Show how to cross-reference with ENCODE data
3. Include the database's canonical citation
4. Explain what biological question the integration answers
5. Add the skill to cross-reference Related Skills table

## Adding Pipeline Skills

Pipeline skills are children of `pipeline-guide` (the parent):

1. Create `skills/pipeline-{assay}/` with SKILL.md + references/ + scripts/
2. Include Nextflow DSL2 pipeline in `scripts/main.nf`
3. Include Dockerfile in `scripts/Dockerfile`
4. Do not write `scripts/nextflow.config` by hand: add the pipeline to `PIPES` in
   `.github/scripts/gen-pipeline-configs.py` and run it. It writes every config from one template
   (profiles local, slurm, gcp, aws), and CI fails when a committed config differs from its output
5. Break stages into reference files (01-qc-trimming.md, 02-alignment.md, etc.)
6. Update the parent `pipeline-guide/SKILL.md` to reference the new child

## The plugin/ Mirror

The Claude plugin is the `plugin/` directory, and it carries copies, not links:

- `plugin/encode_connector/` is a copy of `src/encode_connector/` (the plugin starts the server
  from it with `uv run --frozen`, using `plugin/uv.lock`)
- `plugin/skills/`, `plugin/agents/` and `plugin/commands/` are copies of `skills/`, `agents/` and
  `commands/`, and `plugin/LICENSE` of `LICENSE`

After changing any of the originals, re-sync the copies and commit them together:

```bash
rsync -a --delete --exclude __pycache__ src/encode_connector/ plugin/encode_connector/
rsync -a --delete --exclude __pycache__ skills/ plugin/skills/
rsync -a --delete agents/ plugin/agents/
rsync -a --delete commands/ plugin/commands/
cp LICENSE plugin/LICENSE
```

CI compares each copy with its original and fails on any difference.

## Code Style

- Python: Follow PEP 8, use type hints
- Nextflow: DSL2, one process per stage
- R: tidyverse style
- Bash: Use set -euo pipefail

## Pull Request Process

1. Create a feature branch: `git checkout -b add-{skill-name}`
2. Run the checks CI runs (see Testing)
3. Check skill completeness: all required sections present
4. Update the skill count and table in README.md
5. Update CHANGELOG.md with your additions
6. Submit PR with description of what the skill enables

## Testing

CI runs these checks on every pull request to `main` (`.github/workflows/`); run the ones that
cover your change before you open one:

- Run the test suite: `pytest -m "not integration"` (the integration tests call the live ENCODE API;
  CI runs the full suite on Python 3.10 to 3.13)
- Lint: `ruff check src/ tests/` and `ruff format --check src/ tests/`
- Check that the docs match the code: `python .github/scripts/check-skill-docs.py` validates every
  `encode_*` call (tool names, arguments, values), every example tool output, and every
  `nextflow run` example in the pipeline skills
- Verify skill has all required sections
- Verify literature citations have DOIs
- For pipeline skills: `bash .github/scripts/preview-pipelines.sh` runs each pipeline with
  `nextflow run -preview` (needs Nextflow), and `python .github/scripts/check-tool-versions.py`
  checks that each image pins the same tool versions as its conda environment
- Plugin packaging: the `plugin/` copies must match their originals (see above), the plugin
  manifests must be valid JSON, `uv lock --check --project plugin` must pass, and the server must
  start with the command in `plugin/.mcp.json` (`.github/scripts/mcp-handshake.py`)
- Pipelines (when the pipeline skills or the installer scripts change): `nextflow lint` and `-preview` of every workflow,
  regenerated `nextflow.config` files, shellcheck of the installer scripts, a conda solve of every
  environment file, and a Docker build plus an end-to-end run on synthetic data for each pipeline

## Questions?

Open an issue or reach out to the maintainers.
