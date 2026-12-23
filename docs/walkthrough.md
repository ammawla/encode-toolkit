# ENCODE Toolkit Walkthrough

*Author: Dr. Alex M. Mawla, PhD*

A hands-on guide to querying, downloading, and managing ENCODE genomics data using Claude. This walkthrough covers real research scenarios from simple lookups to full analysis workflows.

---

## Table of Contents

1. [Getting Started](#1-getting-started)
2. [Discovering What Data Exists](#2-discovering-what-data-exists)
3. [Searching for Experiments](#3-searching-for-experiments)
4. [Exploring Experiment Details](#4-exploring-experiment-details)
5. [Finding and Inspecting Files](#5-finding-and-inspecting-files)
6. [Downloading Data](#6-downloading-data)
7. [Building a Research Library](#7-building-a-research-library)
8. [Managing Citations](#8-managing-citations)
9. [Comparing Experiments](#9-comparing-experiments)
10. [Tracking Data Provenance](#10-tracking-data-provenance)
11. [Complete Workflows](#11-complete-workflows)
12. [Tips and Best Practices](#12-tips-and-best-practices)

---

## 1. Getting Started

### Installation

In Claude Code, the plugin is the simplest route: install it as the [README](../README.md#quick-start) shows and the server, its 20 tools and the 47 skills are set up for you, with nothing to add with `claude mcp add`. The plugin needs `uv` and Python 3.10 or later.

To use the server on its own, add it to your Claude configuration. No separate install step is needed when using `uvx`:

**Claude Desktop** (`~/Library/Application Support/Claude/claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "encode": {
      "command": "uvx",
      "args": ["encode-toolkit"]
    }
  }
}
```

**Claude Code (CLI)**:

```bash
claude mcp add encode -- uvx encode-toolkit
```

Restart Claude after adding the config. The server is registered as `encode` (it names itself "ENCODE Toolkit"), and its 20 `encode_*` tools appear in your available tools.

### Authentication

Most ENCODE data is public. No credentials are needed for the examples in this walkthrough. If you need access to unreleased or restricted datasets, see the [Authentication](#authentication-optional) section at the end.

---

## 2. Discovering What Data Exists

Before searching, it helps to know what's available. ENCODE has thousands of experiments across dozens of assay types, organisms, and tissues. Two tools help you explore the landscape.

### List valid filter values

> **You:** What assay types are available on ENCODE?

Claude calls `encode_get_metadata(metadata_type="assays")`. The reply is
`{"metadata_type": "assays", "values": [...], "count": 80}`; the 80 `values` begin:

```
Histone ChIP-seq, TF ChIP-seq, Control ChIP-seq, Mint-ChIP-seq,
Control Mint-ChIP-seq, ATAC-seq, DNase-seq, GM DNase-seq, FAIRE-seq,
MNase-seq, snATAC-seq, total RNA-seq, polyA plus RNA-seq, ...
```

These are ENCODE's own assay titles, so they are exactly what the search filters
accept. Note there is no bare `"RNA-seq"` title -- use `"total RNA-seq"` or
`"polyA plus RNA-seq"` -- and most Hi-C experiments are titled `"intact Hi-C"` or
`"in situ Hi-C"`. ENCODE has no experiments titled CUT&RUN, CUT&Tag or Micro-C.

You can do this for any filter dimension:

> **You:** What organs have data on ENCODE?

`encode_get_metadata(metadata_type="organs")` returns 66 values, among them
`blood, brain, liver, lung, heart, kidney, pancreas, intestine, spleen, thymus, ...`

> **You:** What genome assemblies are available?

`encode_get_metadata(metadata_type="assemblies")` returns 17 values:
`GRCh38, hg19, mm10, mm9, GRCm39, dm6, dm3, ce11, ...`

### Get live counts with facets

Facets show you how much data exists for a given filter combination. This is the fastest way to scope a project before committing to a search.

> **You:** What histone marks have ChIP-seq data for human pancreas?

Claude calls `encode_get_facets(assay_title="Histone ChIP-seq", organ="pancreas")`.
Each key of the reply is an ENCODE facet field and each value is a list of
`{"term": ..., "count": ...}` objects -- there is no `facets` wrapper:

```
"target.label":
  { "term": "H3K4me3",  "count": 14 }
  { "term": "H3K27ac",  "count": 13 }
  { "term": "H3K27me3", "count": 12 }
  { "term": "H3K9me3",  "count": 12 }
  { "term": "H3K4me1",  "count": 11 }
  { "term": "H3K36me3", "count": 10 }
  { "term": "H3K9ac",   "count":  1 }
```

Which facet fields come back depends on `search_type` and the filters --
`assay_title`, `status`, `target.label`, `biosample_ontology.classification`,
`biosample_ontology.organ_slims`, `lab.title` and `files.file_type` are the usual
ones for experiments.

More facet examples:

> **You:** What assays are available for mouse brain?

> **You:** How many experiments does ENCODE have for each organism?

> **You:** What biosample types are available for liver data?

---

## 3. Searching for Experiments

The main search tool lets you combine 19 filters to find exactly the experiments you need.

### Basic searches

> **You:** Find all histone ChIP-seq experiments for human pancreas tissue.

Claude calls `encode_search_experiments` with:
- `assay_title="Histone ChIP-seq"`
- `organ="pancreas"`
- `biosample_type="tissue"`

Returns a structured table:

```
Found 66 experiments (showing 25):

Accession     Assay              Target     Biosample                                  Status
ENCSR133RZO   Histone ChIP-seq   H3K27me3   pancreas tissue female child (16 years)    released
ENCSR511LIV   Histone ChIP-seq   H3K27me3   pancreas tissue female adult (61 years)    released
ENCSR368EPJ   Histone ChIP-seq   H3K9me3    pancreas tissue female adult (59 years)    released
...
```

### Narrowing results with additional filters

> **You:** Find H3K27me3 ChIP-seq on adult human pancreas tissue.

```
assay_title="Histone ChIP-seq"
target="H3K27me3"
organ="pancreas"
biosample_type="tissue"
life_stage="adult"
```

### Searching by cell line

> **You:** Find all RNA-seq experiments on GM12878 cells.

```
assay_title="total RNA-seq"
biosample_term_name="GM12878"
```

### Searching by organism

> **You:** Find ATAC-seq experiments on mouse brain.

```
assay_title="ATAC-seq"
organism="Mus musculus"
organ="brain"
```

### Free-text search

When you're not sure which filters to use, free-text search works across all fields:

> **You:** Search ENCODE for anything on pancreatic islets.

```
search_term="pancreatic islet"
```

Free text searches ENCODE `Experiment` objects only. CRISPR screens, MPRA and STARR-seq are
`FunctionalCharacterizationExperiment` objects, which `search_term` alone does not reach; name the
assay instead, for example `assay_title="CRISPR screen"`.

### Date-filtered search

> **You:** Find experiments released in the last year.

```
date_released_from="2025-12-22"
date_released_to="2026-12-22"
```

### Pagination

Large result sets return 25 results by default. Ask for more or paginate:

> **You:** Show me all 66 pancreas ChIP-seq experiments, not just the first 25.

```
limit=100
```

> **You:** Show me results 26 through 50.

```
offset=25, limit=25
```

---

## 4. Exploring Experiment Details

Once you find an experiment of interest, get its full details.

> **You:** Show me the full details for experiment ENCSR133RZO.

Claude calls `encode_get_experiment` with `accession="ENCSR133RZO"` and returns:

```
Experiment: ENCSR133RZO
  Assay:       Histone ChIP-seq
  Target:      H3K27me3
  Biosample:   Homo sapiens pancreas tissue female child (16 years)
  Assembly:    GRCh38
  Status:      released (2021-06-24)
  Lab:         Bradley Bernstein, Broad
  Replicates:  1 biological, 2 technical (unreplicated)
  Control:     ENCSR618UQQ

Files: 14 total
  8 fastq (reads)
  2 bam (alignments, unfiltered alignments)
  2 bigWig (fold change over control, signal p-value)
  1 bed + 1 bigBed (pseudoreplicated peaks)

Audit:
  0 errors, 0 not compliant, 8 warnings, 2 internal action
```

This gives you the metadata, the file inventory, the audit counts and the possible controls.
It does not include QC metric values such as FRiP or NSC; those are on the experiment's
page at encodeproject.org.

---

## 5. Finding and Inspecting Files

### List files for a specific experiment

> **You:** What BED files are available for ENCSR133RZO?

Claude calls `encode_list_files` with `experiment_accession="ENCSR133RZO"` and `file_format="bed"`:

```
1 BED file found:

Accession     Type              Output Type                 Assembly   Size
ENCFF635JIA   bed narrowPeak    pseudoreplicated peaks      GRCh38     39.5 KB
```

ENCSR133RZO has a single biological replicate, so its peaks are "pseudoreplicated
peaks"; histone ChIP-seq with two replicates has "replicated peaks". Histone ChIP-seq
has no "IDR thresholded peaks" -- those exist for TF ChIP-seq and ATAC-seq only.
The same peaks also come as a bigBed file (ENCFF199LSM, `file_format="bigBed"`).

### Get the recommended files

ENCODE marks certain files as "preferred default" -- these are the recommended analysis files:

> **You:** Show me just the recommended files for ENCSR133RZO.

```
preferred_default=True
```

```
3 files:
  ENCFF199LSM   bigBed   pseudoreplicated peaks   179.0 KB
  ENCFF635JIA   bed      pseudoreplicated peaks    39.5 KB
  ENCFF387ALH   bigWig   signal p-value             1.2 GB
```

### Search files across all experiments

This is powerful when you need a specific file type from many experiments at once:

> **You:** Find all replicated peak files for H3K27me3 in GRCh38.

Claude calls `encode_search_files` with:
- `output_type="replicated peaks"`
- `target="H3K27me3"`
- `assembly="GRCh38"`

Returns files from every matching experiment in one table: 626 files match, and the
first 25 come back with `has_more` true and `next_offset` 25. Single-replicate
experiments such as ENCSR133RZO are not among them; ask for `"pseudoreplicated peaks"`
to get theirs.

### Inspect a single file

> **You:** Give me the full metadata for file ENCFF635JIA.

Claude calls `encode_get_file_info` and returns the file record: `file_format`, `file_type`, `output_type`, `output_category`, `file_size` (bytes) with `file_size_human`, `assembly`, `biological_replicates`, `technical_replicates`, `status`, `download_url`, `s3_uri`, `md5sum`, `experiment_accession`, `experiment_assay`, `biosample_summary`, `preferred_default` and `date_created`.

Sequencing details such as read length, run type or paired-end mate are not part of this record -- query the ENCODE portal directly if you need them.

---

## 6. Downloading Data

### Download specific files

> **You:** Download ENCFF635JIA and ENCFF199LSM to /data/encode.

Claude calls `encode_download_files` with:
- `file_accessions=["ENCFF635JIA", "ENCFF199LSM"]`
- `download_dir="/data/encode"`

`~` is expanded, so `download_dir="~/data"` works too. A relative path starts at the project
folder when the client names one (Claude Code sets `CLAUDE_PROJECT_DIR`), otherwise at the
server's working directory. Each file is written to a uniquely named `<name>.<random>.part` file first and replaces the target
only after its MD5 check passes.

```
Downloaded 2 files:
  /data/encode/ENCFF635JIA.bed.gz    39.5 KB   MD5 verified
  /data/encode/ENCFF199LSM.bigBed   179.0 KB   MD5 verified

Total: 218.6 KB
```

### Organize downloads by experiment

> **You:** Download those files organized by experiment.

```
organize_by="experiment"
```

Creates:
```
/data/encode/
  ENCSR133RZO/
    ENCFF635JIA.bed.gz
    ENCFF199LSM.bigBed
```

Other organization modes:
- `"flat"` -- all files in one directory (default)
- `"format"` -- grouped by file format (`bed/`, `bigWig/`, `fastq/`)
- `"experiment_format"` -- nested (`ENCSR133RZO/bed/`, `ENCSR133RZO/bigWig/`)

### Batch download with search

The most powerful download workflow combines search and download in one step. It uses **dry-run mode by default** so you can preview before committing.

**Step 1: Preview**

> **You:** Download all BED files from human pancreas ChIP-seq to /data/encode.

Claude calls `encode_batch_download` with `dry_run=True` (default):

```
Preview: Found 100 files (89.5 MB). Set dry_run=False to download.

  52 pseudoreplicated peaks
  36 peaks
  12 replicated peaks

More files match (has_more is true, next_offset 100). Files will be organized by experiment.
```

The preview stops at `limit` (100 by default). All 369 BED files of human pancreas
histone ChIP-seq come to 446.7 MB; adding `assembly="GRCh38"` and
`preferred_default=True` narrows them to the recommended peak files.

**Step 2: Confirm**

> **You:** Looks good, go ahead and download.

Claude calls again with `dry_run=False` and the download begins.

### Filtered batch downloads

> **You:** Download only the replicated peaks for H3K27me3 in GRCh38 assembly to /data/peaks.

```
output_type="replicated peaks"
target="H3K27me3"
assembly="GRCh38"
download_dir="/data/peaks"
dry_run=False
```

> **You:** Download ATAC-seq signal tracks from mouse brain.

```
file_format="bigWig"
assay_title="ATAC-seq"
organ="brain"
organism="Mus musculus"
```

---

## 7. Building a Research Library

The experiment tracker lets you build a local library of ENCODE experiments, like a reference manager for genomics data. Everything is stored in a local SQLite database.

### Track an experiment

> **You:** Track experiment ENCSR133RZO.

Claude calls `encode_track_experiment` with `accession="ENCSR133RZO"`:

```
tracking: ENCSR133RZO -> tracked
  Auto-linked references: 1 (geo_accession GSE187091)
  Publications found: 0
  Pipelines found: 1 (ENCODE4 v1.8.0 GRCh38, version 1.8.0, 9 software tools)
```

The reply carries `tracking` (`accession` plus an `action` of `"tracked"` or
`"updated"`), the publications and pipelines it found, and any references it
auto-linked. The experiment metadata itself goes into the database, not the reply.

This fetches and stores:
- Full experiment metadata
- Associated publications (PMIDs, DOIs, authors, journal)
- Pipeline and analysis information (software versions, methods)

### Add notes

> **You:** Track ENCSR747VED and add a note: "Use as positive control for pancreas analysis."

```
accession="ENCSR747VED"
notes="Use as positive control for pancreas analysis."
```

### Browse your library

> **You:** Show me all my tracked experiments.

Claude calls `encode_list_tracked`:

```
3 tracked experiments:

Accession     Assay              Target     Organ      Publications   Notes
ENCSR312LQX   ATAC-seq           --         brain      0              --
ENCSR747VED   Histone ChIP-seq   H3K4me3    pancreas   1              Use as positive control
ENCSR133RZO   Histone ChIP-seq   H3K27me3   pancreas   0              --
```

### Filter your library

> **You:** Show me just the ChIP-seq experiments I'm tracking.

```
assay_title="ChIP-seq"
```

> **You:** Which of my tracked experiments are from pancreas?

```
organ="pancreas"
```

---

## 8. Managing Citations

Export publications from your tracked experiments in standard citation formats for use with reference managers.

### View publications

> **You:** What publications are associated with ENCSR747VED?

Claude calls `encode_get_citations` with `accession="ENCSR747VED"`:

```
1 publication:

1. Zhang J, Lee D, Dhiman V, et al. (2020) "An integrative ENCODE resource for cancer genomics"
   Nature Communications, DOI: 10.1038/s41467-020-14743-w, PMID: 32728046
```

In JSON mode the tool returns `{"publications": [...], "count": 1}`, where each
publication carries `id`, `experiment_accession`, `pmid`, `doi`, `title`, `authors`,
`journal`, `year` and `abstract`. Publications come only from the experiment's ENCODE
record, and many experiments cite none: `accession="ENCSR133RZO"` returns
`{"publications": [], "count": 0}`. Attach papers yourself with `encode_link_reference`.

### Export as BibTeX

> **You:** Export all my citations as BibTeX.

Claude calls `encode_get_citations` with `export_format="bibtex"`:

The reply is raw BibTeX text (not JSON), one entry per stored publication, keyed by PMID:

```bibtex
@article{32728046,
  title = {An integrative ENCODE resource for cancer genomics},
  author = {Jing Zhang* and Donghoon Lee* and Vineet Dhiman* and ...},
  journal = {Nature Communications},
  year = {2020},
  doi = {10.1038/s41467-020-14743-w},
  pmid = {32728046},
  note = {ENCODE experiment: ENCSR747VED},
}
```

(The author list is shortened here; the export carries every author.)

### Export as RIS (for Endnote, Zotero, Mendeley)

> **You:** Export citations in RIS format so I can import them into Zotero.

```
export_format="ris"
```

```
TY  - JOUR
TI  - An integrative ENCODE resource for cancer genomics
AU  - Jing Zhang*
AU  - Donghoon Lee*
AU  - Vineet Dhiman*
...
JO  - Nature Communications
PY  - 2020
DO  - 10.1038/s41467-020-14743-w
AN  - PMID:32728046
N1  - ENCODE experiment: ENCSR747VED
AB  - ...
ER  -
```

---

## 9. Comparing Experiments

Before combining data from two experiments in a joint analysis, check whether they're compatible.

> **You:** Are ENCSR133RZO and ENCSR747VED compatible for combined analysis?

Both experiments must be tracked first. Claude calls
`encode_compare_experiments(accession1="ENCSR133RZO", accession2="ENCSR747VED")`:

```json
{
  "experiment_1": {
    "accession": "ENCSR133RZO",
    "assay": "Histone ChIP-seq",
    "biosample": "Homo sapiens pancreas tissue female child (16 years)"
  },
  "experiment_2": {
    "accession": "ENCSR747VED",
    "assay": "Histone ChIP-seq",
    "biosample": "Homo sapiens pancreas tissue male adult (34 years)"
  },
  "verdict": "COMPATIBLE_WITH_CAVEATS",
  "recommendation": "These experiments can be compared, but the warnings should be addressed in your analysis.",
  "compatible_aspects": [
    "Same organism: Homo sapiens",
    "Same assembly: GRCh38",
    "Same assay: Histone ChIP-seq",
    "Same biosample type: tissue",
    "Same organ: pancreas"
  ],
  "issues": [],
  "warnings": [
    "Different targets: H3K27me3 vs H3K4me3.",
    "Different labs: Bradley Bernstein, Broad vs Bing Ren, UCSD. Batch effects possible."
  ]
}
```

`verdict` is one of `FULLY_COMPATIBLE`, `COMPATIBLE_WITH_CAVEATS` (warnings only) or
`NOT_COMPATIBLE` (at least one blocking issue).

### Incompatible experiments

> **You:** Can I combine ENCSR133RZO (human pancreas) with ENCSR312LQX (mouse hindbrain)?

```json
{
  "experiment_1": { "accession": "ENCSR133RZO", "assay": "Histone ChIP-seq", "biosample": "Homo sapiens pancreas tissue female child (16 years)" },
  "experiment_2": { "accession": "ENCSR312LQX", "assay": "ATAC-seq", "biosample": "Mus musculus strain B6NTac;B6NCrl/Lap hindbrain tissue postnatal (0 days)" },
  "verdict": "NOT_COMPATIBLE",
  "recommendation": "These experiments have fundamental incompatibilities that must be resolved before combined analysis.",
  "compatible_aspects": [
    "Same biosample type: tissue"
  ],
  "issues": [
    "Different organisms: Homo sapiens vs Mus musculus. Cross-species comparison requires ortholog mapping.",
    "Different genome assemblies: GRCh38 vs mm10. Coordinate liftover needed before comparison."
  ],
  "warnings": [
    "Different assay types: Histone ChIP-seq vs ATAC-seq. Multi-omic integration may be needed.",
    "Different organs/tissues: pancreas vs brain.",
    "Different replication: unreplicated vs isogenic.",
    "Different labs: Bradley Bernstein, Broad vs Bing Ren, UCSD. Batch effects possible."
  ]
}
```

If either accession has not been tracked, the reply is a single key:
`{"error": "Experiment ENCSR312LQX not tracked. Track it first."}`

---

## 10. Tracking Data Provenance

When you create derived files from ENCODE data (filtered peaks, merged signals, differential analyses), log them for reproducibility.

### Log a derived file

> **You:** I ran bedtools intersect to filter the peaks from ENCSR133RZO. Log this file.

Claude calls `encode_log_derived_file`:

```python
file_path = "~/analysis/pancreas_h3k27me3_filtered.bed"
source_accessions = ["ENCSR133RZO", "ENCFF635JIA"]
description = "H3K27me3 peaks filtered to promoter regions"
file_type = "filtered_peaks"
tool_used = "bedtools intersect"
parameters = "bedtools intersect -a ENCFF635JIA.bed -b promoters.bed -u"
```

```json
{
  "success": true,
  "record_id": 1,
  "file_path": "~/analysis/pancreas_h3k27me3_filtered.bed",
  "source_accessions": ["ENCSR133RZO", "ENCFF635JIA"],
  "message": "Provenance logged. Use encode_get_provenance to view the full chain."
}
```

The `description`, `file_type`, `tool_used` and `parameters` you passed are stored but
not echoed back -- `encode_get_provenance` reads them out again.

### View the provenance chain

> **You:** Show me the provenance for my filtered peaks file.

Claude calls `encode_get_provenance(file_path="~/analysis/pancreas_h3k27me3_filtered.bed")`:

```json
{
  "id": 1,
  "file_path": "~/analysis/pancreas_h3k27me3_filtered.bed",
  "source_accessions": ["ENCSR133RZO", "ENCFF635JIA"],
  "description": "H3K27me3 peaks filtered to promoter regions",
  "created_at": 1772807400.512345,
  "file_type": "filtered_peaks",
  "tool_used": "bedtools intersect",
  "parameters": "bedtools intersect -a ENCFF635JIA.bed -b promoters.bed -u",
  "notes": "",
  "source_experiments": [
    {
      "accession": "ENCSR133RZO",
      "assay_title": "Histone ChIP-seq",
      "biosample_summary": "Homo sapiens pancreas tissue female child (16 years)",
      "organism": "Homo sapiens"
    },
    {
      "accession": "ENCFF635JIA",
      "tracked": false
    }
  ]
}
```

`created_at` is epoch seconds. A source that is not a tracked experiment -- a file
accession such as ENCFF635JIA, for instance -- comes back as `{"accession": ..., "tracked": false}`.

### List all files derived from an experiment

> **You:** What files have I derived from ENCSR133RZO?

```
source_accession="ENCSR133RZO"
```

```
2 derived files:
  ~/analysis/pancreas_h3k27me3_filtered.bed   (bedtools intersect)
  ~/analysis/pancreas_h3k27me3_heatmap.png     (deepTools plotHeatmap)
```

---

## 11. Complete Workflows

Here are end-to-end workflows showing how the tools chain together for real research tasks.

### Workflow A: Histone Mark Survey

**Goal:** Survey all histone ChIP-seq marks available for human pancreas and download the recommended peak files.

```
Step 1: "What histone marks have ChIP-seq data for human pancreas tissue?"
         -> encode_get_facets shows 7 marks with experiment counts

Step 2: "Find all the histone ChIP-seq experiments for pancreas tissue."
         -> encode_search_experiments returns 66 experiments

Step 3: "Download the preferred default GRCh38 peak files to /data/pancreas_peaks."
         -> encode_batch_download (dry_run, limit=200) shows 109 files, 90.0 MB:
            101 pseudoreplicated peaks (the preferred default even for some
            replicated experiments) and 8 replicated peaks
            (histone ChIP-seq has no IDR peaks)
         -> "Go ahead" -> downloads with MD5 verification

Step 4: "Track all these experiments."
         -> encode_track_experiment for each, fetches publications + pipelines

Step 5: "Export all my citations as BibTeX."
         -> encode_get_citations with export_format="bibtex"
```

### Workflow B: Cross-Tissue Comparison

**Goal:** Compare ATAC-seq chromatin accessibility between liver and pancreas.

```
Step 1: "Find ATAC-seq experiments on human liver tissue."
         -> encode_search_experiments returns 8 experiments

Step 2: "And for pancreas?"
         -> another search returns 9 experiments

Step 3: "Track ENCSR124NNL (liver) and ENCSR530XBF (pancreas)."
         -> both tracked with their pipelines (neither cites a publication)

Step 4: "Are these two experiments compatible for combined analysis?"
         -> encode_compare_experiments confirms same organism, assembly, assay
            and lab, and warns that the organs differ

Step 5: "Download the preferred default bigWig signal tracks for both."
         -> encode_list_files with preferred_default=True for each
         -> encode_download_files for the signal tracks

Step 6: "Log my differential accessibility results."
         -> encode_log_derived_file records the source experiments and tool used
```

### Workflow C: Multi-Omics Integration

**Goal:** Collect ChIP-seq, ATAC-seq, and total RNA-seq data for GM12878 to build an integrative model.

```
Step 1: "What assay types have data for GM12878 on ENCODE?"
         -> encode_search_experiments with biosample_term_name="GM12878"
            (encode_get_facets narrows by assay_title, organism, organ or
             biosample_type -- not by an individual cell line)
         -> One search per assay gives the breakdown:
            TF ChIP-seq (189), intact Hi-C (68), Control ChIP-seq (32), Histone ChIP-seq (15),
            polyA plus RNA-seq (14), ... in situ Hi-C (6), total RNA-seq (5), DNase-seq (4), ATAC-seq (2)...

Step 2: "Find H3K27ac ChIP-seq for GM12878."
         -> 1 experiment found

Step 3: "Find ATAC-seq for GM12878."
         -> 2 experiments found

Step 4: "Find total RNA-seq for GM12878."
         -> 5 experiments found

Step 5: "Download the recommended peak files and signal tracks for these
          experiments, organized by experiment."
         -> Batch downloads with organize_by="experiment"

Step 6: "Track these experiments and export citations for my methods section."
         -> Tracked, BibTeX exported
```

---

## 12. Tips and Best Practices

### Start broad, then narrow

Don't start with every filter at once. Use facets first, then progressively add filters:

```
1. encode_get_facets(organ="pancreas")          -- see what's available
2. encode_search_experiments(organ="pancreas",
     assay_title="Histone ChIP-seq")            -- narrow to assay
3. encode_search_experiments(..., target="H3K27me3",
     biosample_type="tissue")                   -- narrow to mark + type
```

### Use dry_run before downloading

Batch downloads default to `dry_run=True`. Always preview first:

```
1. encode_batch_download(dry_run=True, ...)     -- see file count + size
2. "Looks good, download."                      -- dry_run=False
```

### Use preferred_default for clean results

ENCODE experiments often have many files (raw, intermediate, final). Setting `preferred_default=True` returns only the recommended analysis-ready files.

### Track everything you use

Tracking is lightweight and saves you from having to re-search later. It also captures publications and pipeline info automatically. Get in the habit of tracking experiments as you find them.

### Log derived files for reproducibility

Every time you create a new file from ENCODE data, log it. Your future self will thank you when a reviewer asks "where did this peak set come from?"

### Use organize_by for large downloads

When downloading files from many experiments, use `organize_by="experiment"` or `organize_by="experiment_format"` to keep things tidy. Flat directories become unmanageable past ~50 files.

### Check compatibility before combining

Before running a joint analysis on two experiments, use `encode_compare_experiments` to catch mismatches in organism, assembly, or assay type. It's much faster than debugging halfway through a pipeline.

---

## Authentication (optional)

Most ENCODE data is public. You only need credentials for unreleased or embargoed datasets.

### Check if you have credentials

> **You:** Do I have ENCODE credentials configured?

### Store credentials

> **You:** Store my ENCODE credentials. My access key is ABCD1234 and my secret key is EFGH5678.

Keys set in the plugin's two credential options (the `ENCODE_ACCESS_KEY` and `ENCODE_SECRET_KEY` environment variables) take priority; they stay in memory and are never stored. Keys you store this way go to your OS keyring (macOS Keychain, Linux Secret Service, Windows Credential Locker). Without a keyring they go to `~/.encode_connector/credentials.enc`, a file only your account can read, encrypted with a key derived from the machine and user name, so it does not protect against someone who can read your files.

Get your access keys from your [ENCODE profile](https://www.encodeproject.org/).

### Remove credentials

> **You:** Clear my ENCODE credentials.

`encode_manage_credentials(action="clear")` checks that the stored keys are gone and returns
`success: false` if anything is left.

---

## Quick Reference

| Task | What to ask Claude |
|------|-------------------|
| List assay types | "What assay types are on ENCODE?" |
| Count data by organ | "What organs have ChIP-seq data?" |
| Search experiments | "Find ATAC-seq on human liver tissue" |
| Experiment details | "Show me details for ENCSR133RZO" |
| List files | "What BED files does ENCSR133RZO have?" |
| Search files globally | "Find replicated peaks for H3K27me3 in GRCh38" |
| Download files | "Download ENCFF635JIA to /data/encode" |
| Batch download | "Download all BED files from pancreas ChIP-seq" |
| Track experiment | "Track ENCSR133RZO with publications" |
| View tracked | "Show my tracked experiments" |
| Export citations | "Export all citations as BibTeX" |
| Compare experiments | "Are these two experiments compatible?" |
| Log derived file | "Log that I created filtered_peaks.bed from ENCSR133RZO" |
| View provenance | "Show provenance for my filtered peaks file" |
