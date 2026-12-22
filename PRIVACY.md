# Privacy Policy

**ENCODE Toolkit**
*Last updated: December 2026*

## Overview

ENCODE Toolkit is open-source software that runs on your own machine: an MCP server and a set of skills, commands and agents for Claude. The author operates no service behind it and receives no data from it.

ENCODE Toolkit is an independent project. It is not affiliated with or operated by the ENCODE Consortium, Stanford University or NHGRI.

## Data Collection

**The author collects no data.** ENCODE Toolkit:

- Has **no telemetry**, analytics or tracking
- Has **no user accounts**
- Sends **nothing** to the author
- Does **not phone home**

## Network Connections

### The MCP server

The server connects only to the ENCODE portal and to the Amazon S3 buckets the portal redirects file downloads to:

- `https://www.encodeproject.org`: searches, metadata and file downloads. Operated by Stanford University
- `encode-public.s3.amazonaws.com`, `encode-files.s3.amazonaws.com` and their `us-west-2` and `s3.amazonaws.com` forms: where ENCODE stores public files
- `encode-private.s3.amazonaws.com` and its `us-west-2` form: where ENCODE stores restricted files, which can be downloaded only with ENCODE credentials

Downloads are refused for any other host. All connections use HTTPS with certificate verification.

What the server sends is what your request needs: the search filters or accessions you asked about and, if you stored ENCODE credentials, those credentials to `encodeproject.org` only.

### The skills

Skills are instructions that Claude reads. Some of them tell Claude how to query other public scientific databases when your question calls for it, for example Ensembl, the UCSC Genome Browser, NCBI E-utilities (ClinVar, GEO, PubMed), GTEx, the GWAS Catalog, gnomAD, JASPAR and CELLxGENE. Claude makes those requests from your machine with the tools you allow it to use. They carry the query itself, such as a gene name, a variant or a genomic region, and no ENCODE credential. Two skills go further, and say so before they do: `peak-annotation` can send a peak set (a BED file of regions) to the GREAT server at great.stanford.edu, and the LDlink API that `gwas-catalog` describes needs your own free LDlink token. Each service's own privacy policy applies to requests sent to it.

The pipeline and installer skills include scripts, Dockerfiles and conda environment files. They download software from the usual public sources (conda-forge, bioconda, PyPI, CRAN, Bioconductor, GitHub, UCSC) only when you ask Claude to install tools or build a pipeline image.

### Starting the server from the plugin

The Claude Code plugin starts the server with `uv`, which downloads the server's Python dependencies from PyPI the first time, exactly as pinned in the plugin's `uv.lock`.

## Data Storage

Everything ENCODE Toolkit writes stays on your machine:

- **Tracked experiments, citations and provenance**: a SQLite database at `~/.encode_connector/tracker.db`
- **Downloaded files**: the directory you name
- **ENCODE credentials**, only if you provide them: your operating system's keyring (macOS Keychain, Linux Secret Service, Windows Credential Locker), or, when no keyring is available, an encrypted file at `~/.encode_connector/credentials.enc` readable only by your user account. The file's key is derived from the machine name, the user name and a salt stored beside it, so the file keeps the keys out of plain text but does not protect them from someone who can read your files

Nothing is stored remotely.

## Credentials

Public ENCODE data needs no account. If you provide ENCODE access keys to reach restricted data, they are:

- Read from the keyring, the encrypted file or the `ENCODE_ACCESS_KEY` and `ENCODE_SECRET_KEY` environment variables
- Sent only to `encodeproject.org`
- Never written to logs or to plain-text files
- Stored keys are removable at any time with the `encode_manage_credentials` tool, which reports a failure if anything is left. Keys entered in the plugin's options are kept by Claude, not by ENCODE Toolkit, and are removed by clearing those options

## ENCODE's Own Policies

Your queries to the ENCODE portal are handled under the ENCODE Project's policies, and its data use policy applies to the data you retrieve: https://www.encodeproject.org/help/data-use-policy/

## Children's Privacy

ENCODE Toolkit collects no personal information from anyone, including children under 13.

## Changes

A changed policy ships with the software and is recorded in the repository's history.

## Contact

For privacy questions: ammawla@ucdavis.edu

**Author:** Dr. Alex M. Mawla, PhD
