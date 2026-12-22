# Finding ENCODE Data for Your Research

> This vignette demonstrates how scientists use the ENCODE Toolkit plugin through Claude
> to discover and search genomic data. All output shown is from real ENCODE API queries.

## Scenario

You are studying chromatin regulation in human pancreatic tissue and need to find
what ENCODE data is available before designing experiments.

## Step 1: Explore What's Available

**You ask Claude:**
> "What ENCODE data exists for human pancreas?"

**Claude calls:** `encode_get_facets(organ="pancreas")`

**Result:**
```json
{
  "assay_title": [
    { "term": "Histone ChIP-seq", "count": 73 },
    { "term": "DNase-seq", "count": 31 },
    { "term": "TF ChIP-seq", "count": 25 },
    { "term": "snATAC-seq", "count": 17 },
    { "term": "total RNA-seq", "count": 11 },
    { "term": "ATAC-seq", "count": 10 },
    { "term": "WGBS", "count": 5 },
    { "term": "intact Hi-C", "count": 5 }
  ],
  "target.label": [
    { "term": "CTCF", "count": 16 },
    { "term": "H3K4me3", "count": 16 },
    { "term": "H3K27ac", "count": 15 },
    { "term": "H3K27me3", "count": 14 },
    { "term": "H3K9me3", "count": 14 },
    { "term": "H3K4me1", "count": 13 },
    { "term": "H3K36me3", "count": 12 }
  ],
  "biosample_ontology.term_name": [
    { "term": "pancreas", "count": 108 },
    { "term": "body of pancreas", "count": 72 },
    { "term": "Panc1", "count": 47 },
    { "term": "endocrine pancreas", "count": 22 },
    { "term": "islet of Langerhans", "count": 3 }
  ]
}
```

Terms are listed most frequent first; some are left out here. The counts include archived
and revoked experiments.

**What this tells you:** Pancreas has strong histone modification coverage (73 ChIP-seq
experiments) across all six core marks plus CTCF. Chromatin accessibility is well
represented with DNase-seq (31) and ATAC-seq/snATAC-seq (27 combined).

Note the biosample breakdown: Panc1 (47 experiments) is a cancer line -- use caution
for normal physiology studies. Islet of Langerhans has only 3 experiments, so
islet-specific work may need supplementary external data.

## Step 2: Search for Specific Experiments

**You ask Claude:**
> "Show me the H3K27me3 ChIP-seq experiments on pancreas tissue."

**Claude calls:** `encode_search_experiments(assay_title="Histone ChIP-seq", organ="pancreas", target="H3K27me3")`

**Result (key fields of each record):**
```json
{
  "results": [
    {
      "accession": "ENCSR133RZO",
      "assay_title": "Histone ChIP-seq",
      "target": "H3K27me3",
      "biosample_summary": "Homo sapiens pancreas tissue female child (16 years)",
      "organ": "pancreas",
      "lab": "Bradley Bernstein, Broad",
      "assembly": ["GRCh38"],
      "replication_type": "unreplicated",
      "audit_warning_count": 8,
      "dbxrefs": ["GEO:GSE187091"]
    },
    {
      "accession": "ENCSR511LIV",
      "assay_title": "Histone ChIP-seq",
      "target": "H3K27me3",
      "biosample_summary": "Homo sapiens pancreas tissue female adult (61 years)",
      "organ": "pancreas",
      "lab": "Bradley Bernstein, Broad",
      "assembly": ["GRCh38"],
      "replication_type": "unreplicated",
      "audit_warning_count": 8,
      "dbxrefs": ["GEO:GSE187520"]
    },
    "..."
  ],
  "total": 12,
  "limit": 25,
  "offset": 0,
  "has_more": false,
  "next_offset": null
}
```

The first two of the 12 records are shown.

**What this tells you:** Twelve H3K27me3 experiments match: eleven on pancreas tissue
(pancreas, body of pancreas and endocrine pancreas, donors aged 16 to 61, mostly from the
Bernstein lab, some from the Ren and Costello labs) and one on the Panc1 cancer cell line.
The tissue experiments are all unreplicated -- common for primary tissue where donor
material is limited. GEO cross-references let you find these in NCBI GEO for raw data or
supplementary metadata.

## Step 3: Refine with Metadata

**You ask Claude:**
> "What assay types does ENCODE support?"

**Claude calls:** `encode_get_metadata(metadata_type="assays")`

**Result:**
```json
{
  "metadata_type": "assays",
  "values": [
    "Histone ChIP-seq", "TF ChIP-seq", "ATAC-seq", "DNase-seq",
    "total RNA-seq", "polyA plus RNA-seq", "WGBS", "intact Hi-C",
    "in situ Hi-C", "STARR-seq", "MPRA", "CRISPR screen", "eCLIP",
    "..."
  ],
  "count": 80
}
```

Thirteen of the 80 titles are shown, picked from the list.

**What this tells you:** The metadata tool returns canonical assay names that the search
tools expect, preventing typos. This is especially useful where naming varies across the
literature: ENCODE's Hi-C data is mostly `"intact Hi-C"` (366 experiments) and
`"in situ Hi-C"` (129), and only 6 experiments carry the bare title `"Hi-C"`. CRISPR
screens, MPRA and STARR-seq are ENCODE FunctionalCharacterizationExperiment objects rather
than Experiments (12 titles, with their controls); `encode_search_experiments` and
`encode_get_facets` look them up under that type.

**You follow up:**
> "Find CUT&RUN experiments on pancreas."

ENCODE has no released CUT&RUN or CUT&Tag experiments, so neither title is in the list
and Claude does not search for one. Two routes remain:

- **An ENCODE reference for the same mark.** For a histone target, search Histone
  ChIP-seq instead: `encode_search_experiments(assay_title="Histone ChIP-seq", organ="pancreas", target="H3K27me3")`
  (Step 2).
- **Your own CUT&RUN data.** The `pipeline-cutandrun` skill processes your FASTQs
  (Bowtie2 alignment, SEACR peaks, spike-in calibration).

## Step 4: Quality-Aware Selection

ENCODE assigns audit flags at four severity levels: ERROR, NOT_COMPLIANT, WARNING,
and INTERNAL_ACTION. Always check before downloading.

**You ask Claude:**
> "Check the quality of ENCSR133RZO before I use it."

**Claude calls:** `encode_get_experiment(accession="ENCSR133RZO")`

**Result (key fields):**
```json
{
  "accession": "ENCSR133RZO",
  "status": "released",
  "replication_type": "unreplicated",
  "bio_replicate_count": 1,
  "tech_replicate_count": 2,
  "audit_error_count": 0,
  "audit_not_compliant_count": 0,
  "audit_warning_count": 8,
  "audit_internal_action_count": 2,
  "files": [
    {
      "accession": "ENCFF635JIA",
      "file_format": "bed",
      "output_type": "pseudoreplicated peaks",
      "preferred_default": true
    },
    "..."
  ]
}
```

**What this tells you:** Zero errors and zero compliance failures mean this experiment
passed ENCODE's core quality standards. The 8 warnings are typical for primary tissue
and often flag unreplicated design or suboptimal library complexity.

Key considerations:

- **Unreplicated design.** Pair ENCSR133RZO with ENCSR511LIV (the 61-year-old
  donor) as a cross-donor replicate.
- **Bernstein lab.** A leading chromatin lab in the Consortium, adding confidence
  in wet-lab quality.
- **Broad mark.** H3K27me3 (like H3K9me3 and H3K36me3) forms broad domains, but
  ENCODE's histone pipeline writes its peaks in narrowPeak format for every mark
  (ENCFF635JIA is "bed narrowPeak"). Merge nearby peaks, or call broad domains from the
  alignments yourself, when you need domains.
- **File selection.** Filter for preferred default files. Histone ChIP-seq has no
  IDR thresholded peaks (those are for TF ChIP-seq and ATAC-seq only): its peak
  files are "replicated peaks" or "pseudoreplicated peaks"; this single-replicate
  experiment has pseudoreplicated peaks (ENCFF635JIA).

## Skills Demonstrated

- **search-encode** -- Finding experiments by assay, organ, target, and browsing
  available data with faceted counts
- **quality-assessment** -- Evaluating audit status, replication, and lab provenance
- **setup** -- Understanding ENCODE's biosample hierarchy and assay naming conventions

## What's Next

- [Download & Track](02-download-and-track.md) -- Download your selected files and
  track experiments locally for provenance
- [Epigenomics Workflow](03-epigenomics-workflow.md) -- Build a full chromatin
  landscape from histone marks, accessibility, and methylation data
