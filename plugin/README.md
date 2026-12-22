# ENCODE Toolkit

Search, download and track functional genomics data from the [ENCODE Project](https://www.encodeproject.org) portal without leaving Claude. The plugin adds a local MCP server with 20 tools, 47 skills for analysis and cross-database work, 10 commands, and 7 agents that run Nextflow pipelines on your own sequencing data.

ENCODE Toolkit is an independent open-source project. It is not affiliated with, endorsed by, or operated by the ENCODE Consortium, Stanford University or NHGRI.

## Install

```
/plugin install encode-toolkit --marketplace ammawla/encode-toolkit
```

The MCP server needs [uv](https://docs.astral.sh/uv/) and Python 3.10 or later on your PATH. The skills, commands and agents work without them. Public ENCODE data needs no account.

## What you can ask

- "Which ENCODE experiments profile H3K27ac in human pancreas tissue? List the accessions and the assembly of their processed files."
- "How many IDR thresholded peak files are there for human liver ATAC-seq on GRCh38, and how big would the download be? Don't download yet."
- "My CTCF ChIP-seq replicate has 8.5 million usable fragments, NRF 0.71 and PBC1 0.62. Does it meet ENCODE's current standards?"
- "Track ENCSR425FUS and give me its citations as BibTeX."
- "I have paired-end ATAC-seq FASTQs for two replicates. Give me the command to run the ATAC-seq pipeline through peak calling and IDR."

## What is in the plugin

| Part | What it does |
|------|--------------|
| MCP server, 20 tools | Search ENCODE experiments and files, explore what data exists, download files with MD5 verification, track experiments locally with their publications, export citations (BibTeX, RIS), compare experiments, and record the provenance of files you derive |
| 47 skills | How to search and download well, judge data quality against ENCODE's standards, aggregate peaks across experiments, annotate variants, cite ENCODE, and query other public databases (Ensembl, UCSC Genome Browser, ClinVar, GEO, GTEx, GWAS Catalog, gnomAD, JASPAR, CELLxGENE) |
| 7 pipelines | Nextflow workflows with Dockerfiles for ChIP-seq, ATAC-seq, RNA-seq, WGBS, Hi-C, DNase-seq and CUT&RUN, each with an agent that runs it on your own FASTQ files |
| 5 commands | Shortcuts such as `/encode-toolkit:browse-files` and `/encode-toolkit:quality-check` |

## What the plugin runs and where it connects

**The MCP server** is the Python source in `encode_connector/`, started by `server.py`. Claude Code launches it with `uv run --frozen`, which installs the server's five dependencies (httpx, mcp, pydantic, keyring, cryptography) and their pinned transitive packages from PyPI, exactly as recorded with hashes in `uv.lock`, into an isolated environment. The server connects only to `www.encodeproject.org` and to the Amazon S3 buckets ENCODE serves files from, and it refuses downloads from any other host.

**On your disk** the server writes a SQLite database of the experiments you track at `~/.encode_connector/tracker.db`, and the files you download into the directory you name. Nothing else is written unless you store credentials.

**Credentials are optional.** They are needed only for restricted or unreleased ENCODE data. Enter them in the plugin's configuration, where Claude Code keeps them in its credential store, or store them with the `encode_manage_credentials` tool, which uses your operating system's keyring (or, when no keyring is available, a file in `~/.encode_connector/` that only your account can read). They are sent to `encodeproject.org` and nowhere else.

**Skills are instructions for Claude.** Some tell Claude how to query other public scientific REST APIs with `curl` when your question calls for it. Those requests carry the gene, variant or region you asked about and no ENCODE credential. Two skills go further, and say so before they do: `peak-annotation` can send a peak set (a BED file of regions) to the GREAT server at `great.stanford.edu`, and the LDlink API that `gwas-catalog` describes needs your own free LDlink token.

**Pipelines and installers run only when you ask.** The pipeline skills need Docker and Nextflow, which you install yourself. Their Dockerfiles build images on your machine from Ubuntu packages, PyPI, GitHub releases, and downloads from the Babraham Institute and UCSC. The `bioinformatics-installer` skill has conda environment files and scripts that install bioinformatics tools with conda, pip and R, and Nextflow from its GitHub release.

**No telemetry.** The plugin sends nothing to its author. See the [privacy policy](https://github.com/ammawla/encode-toolkit/blob/main/PRIVACY.md).

## Documentation and support

- [Full documentation](https://github.com/ammawla/encode-toolkit#readme), with a reference for every tool and a walkthrough for every skill
- [Report a problem](https://github.com/ammawla/encode-toolkit/issues)

## License

AGPL-3.0-only. Data you retrieve is subject to [ENCODE's data use policy](https://www.encodeproject.org/help/data-use-policy/).
