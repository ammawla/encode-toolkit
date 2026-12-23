# ENCODE Toolkit API Reference

*Author: Dr. Alex M. Mawla, PhD*

Complete reference for all 20 MCP tools of the ENCODE Toolkit server, an independent client of the ENCODE portal. Each tool includes its full parameter list, return format, and usage examples.

---

## Table of Contents

- [Search & Discovery](#search--discovery)
  - [encode_search_experiments](#encode_search_experiments)
  - [encode_get_facets](#encode_get_facets)
  - [encode_get_metadata](#encode_get_metadata)
- [Experiment Details](#experiment-details)
  - [encode_get_experiment](#encode_get_experiment)
- [File Operations](#file-operations)
  - [encode_list_files](#encode_list_files)
  - [encode_search_files](#encode_search_files)
  - [encode_get_file_info](#encode_get_file_info)
- [Downloads](#downloads)
  - [encode_download_files](#encode_download_files)
  - [encode_batch_download](#encode_batch_download)
- [Experiment Tracking](#experiment-tracking)
  - [encode_track_experiment](#encode_track_experiment)
  - [encode_list_tracked](#encode_list_tracked)
  - [encode_compare_experiments](#encode_compare_experiments)
  - [encode_summarize_collection](#encode_summarize_collection)
  - [encode_export_data](#encode_export_data)
- [Citations & Publications](#citations--publications)
  - [encode_get_citations](#encode_get_citations)
  - [encode_link_reference](#encode_link_reference)
  - [encode_get_references](#encode_get_references)
- [Data Provenance](#data-provenance)
  - [encode_log_derived_file](#encode_log_derived_file)
  - [encode_get_provenance](#encode_get_provenance)
- [Authentication](#authentication)
  - [encode_manage_credentials](#encode_manage_credentials)
- [Data Types & Constants](#data-types--constants)

---

## Search & Discovery

### `encode_search_experiments`

Search ENCODE experiments using 19 filters. Returns paginated results with experiment metadata.

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `assay_title` | string \| null | null | Assay type. See [Assay Types](#assay-types). |
| `organism` | string | `"Homo sapiens"` | Species name. Also: `"Mus musculus"`, `"Drosophila melanogaster"`, `"Caenorhabditis elegans"` |
| `organ` | string \| null | null | Organ or tissue system. See [Organs](#organs). |
| `biosample_type` | string \| null | null | Sample classification: `"tissue"`, `"cell line"`, `"primary cell"`, `"in vitro differentiated cells"`, `"organoid"` |
| `biosample_term_name` | string \| null | null | Specific biosample name (e.g., `"GM12878"`, `"HepG2"`, `"K562"`, `"pancreas"`) |
| `target` | string \| null | null | ChIP-seq target label (e.g., `"H3K27me3"`, `"H3K4me3"`, `"CTCF"`, `"EP300"`) |
| `status` | string | `"released"` | Data status: `"released"`, `"archived"`, `"revoked"` |
| `lab` | string \| null | null | Submitting lab name |
| `award` | string \| null | null | Funding project identifier |
| `assembly` | string \| null | null | Genome assembly: `"GRCh38"`, `"hg19"`, `"mm10"`, `"mm9"` |
| `replication_type` | string \| null | null | `"isogenic"`, `"anisogenic"`, `"unreplicated"` |
| `life_stage` | string \| null | null | `"embryonic"`, `"postnatal"`, `"child"`, `"adult"` |
| `sex` | string \| null | null | `"male"`, `"female"`, `"mixed"` |
| `treatment` | string \| null | null | Treatment name for perturbation experiments |
| `genetic_modification` | string \| null | null | Modification method: `"CRISPR"`, `"RNAi"`, `"TALEN"`, `"site-specific recombination"`, `"mutagen treatment"`, `"homologous recombination"` |
| `perturbed` | bool \| null | null | `true` for perturbation experiments only |
| `search_term` | string \| null | null | Free text search across all fields |
| `date_released_from` | string \| null | null | Start date (`YYYY-MM-DD`) |
| `date_released_to` | string \| null | null | End date (`YYYY-MM-DD`) |
| `limit` | int | 25 | Max results to return (clamped to 1-1000) |
| `offset` | int | 0 | Skip first N results for pagination |

#### Returns

```json
{
  "results": [
    {
      "accession": "ENCSR133RZO",
      "assay_title": "Histone ChIP-seq",
      "target": "H3K27me3",
      "biosample_summary": "Homo sapiens pancreas tissue female child (16 years)",
      "organism": "Homo sapiens",
      "organ": "pancreas",
      "biosample_type": "tissue",
      "status": "released",
      "date_released": "2021-06-24",
      "description": "H3K27me3 ChIP-seq on pancreas tissue female child (16 years)",
      "lab": "Bradley Bernstein, Broad",
      "file_count": 14,
      "replication_type": "unreplicated",
      "life_stage": "child 16 years",
      "assembly": ["GRCh38"],
      "audit_error_count": 0,
      "audit_not_compliant_count": 0,
      "audit_warning_count": 8,
      "audit_internal_action_count": 2,
      "dbxrefs": ["GEO:GSE187091"],
      "url": "https://www.encodeproject.org/experiments/ENCSR133RZO/"
    }
  ],
  "total": 66,
  "limit": 25,
  "offset": 0,
  "has_more": true,
  "next_offset": 25
}
```

This is the first of the 66 records for `assay_title="Histone ChIP-seq", organ="pancreas", biosample_type="tissue"`.

Notes on the shape:

- Audits are four flat integers (`audit_error_count`, `audit_not_compliant_count`, `audit_warning_count`, `audit_internal_action_count`), not a nested object.
- `assembly` is a list of the assemblies seen on the experiment's files.
- `organ` is a comma-joined string when a biosample maps to several organ slims.
- The `life_stage` field holds ENCODE's `life_stage_age` text (`"child 16 years"`); it is not a `life_stage` filter value. Records of CRISPR screens, MPRA and STARR-seq leave it empty.
- `next_offset` is `null` once the result set is exhausted; the key is always present. ENCODE refuses searches that skip results, so the tool reads each page from the top and can page through the first 1000 results only: when more match, `next_offset` is `null` there and a `paging_note` string says to add filters. A page that reaches past result 1000 stops there: it holds fewer results than `limit`, with `has_more: true`, `next_offset: null` and the `paging_note`. An `offset` of 1000 or more is refused.
- `filter_warnings` (array of strings) is added when `assay_title`, `organ`, or `biosample_type` is not one of the known ENCODE values.
- `suggestion` (string) is added when `results` is empty.

#### Examples

```
# Histone ChIP-seq on human pancreas
assay_title="Histone ChIP-seq", organ="pancreas", biosample_type="tissue"

# ATAC-seq on mouse brain
assay_title="ATAC-seq", organism="Mus musculus", organ="brain"

# RNA-seq on a specific cell line
assay_title="total RNA-seq", biosample_term_name="GM12878"

# Free text search
search_term="islet"

# CRISPR screens (ENCODE stores CRISPR screens, MPRA and STARR-seq as
# FunctionalCharacterizationExperiment objects; these assay titles search that type)
assay_title="Flow-FISH CRISPR screen", biosample_term_name="K562"

# Date range
date_released_from="2024-01-01", date_released_to="2024-12-31"
```

---

### `encode_get_facets`

Get live counts showing how many experiments or files exist for each filter value. Use this to explore data availability before searching.

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `search_type` | string | `"Experiment"` | Object type: `"Experiment"`, `"FunctionalCharacterizationExperiment"` or `"File"`. With `"Experiment"` and one of the 12 functional characterization assay titles (see [Assay Types](#assay-types)), the facets of `FunctionalCharacterizationExperiment` are read, as `encode_search_experiments` does |
| `assay_title` | string \| null | null | Pre-filter by assay type |
| `organism` | string \| null | null | Pre-filter by organism |
| `organ` | string \| null | null | Pre-filter by organ |
| `biosample_type` | string \| null | null | Pre-filter by biosample type |

#### Returns

```json
{
  "assay_title": [
    {"term": "Histone ChIP-seq", "count": 73},
    {"term": "DNase-seq", "count": 31},
    {"term": "Control ChIP-seq", "count": 28}
  ],
  "target.label": [
    {"term": "H3K4me3", "count": 14},
    {"term": "H3K27ac", "count": 13},
    {"term": "H3K27me3", "count": 12}
  ],
  "biosample_ontology.classification": [
    {"term": "tissue", "count": 66},
    {"term": "cell line", "count": 7}
  ]
}
```

An excerpt of the reply to `assay_title="Histone ChIP-seq", organ="pancreas"`. The `assay_title` facet lists every assay on pancreas: the portal counts each facet with its own filter left out.

Notes on the shape:

- The top-level keys are ENCODE facet field names taken verbatim from the portal (`assay_title`, `status`, `target.label`, `biosample_ontology.classification`, `biosample_ontology.organ_slims`, `lab.title`, ...). Which ones appear depends on `search_type` and the filters — there is no fixed set and no `"facets"` wrapper.
- Every facet value is an array of `{"term": ..., "count": ...}` objects, most frequent first. Terms with a zero count are dropped, and each facet keeps its 50 most frequent terms.
- `truncated_facets` is added when a facet had more than 50 terms: it maps each cut facet to `{"shown": 50, "total_terms": N}`.
- `filter_warnings` (array of strings) is added when a pre-filter value is not a known ENCODE value.
- The counts cover every status the portal shows (released, archived, revoked); the search tools default to `status="released"`, so their totals can be smaller.
- A `search_type` other than `"Experiment"`, `"FunctionalCharacterizationExperiment"` or `"File"` returns `{"error": "Unknown search_type 'X'. Use 'Experiment', 'FunctionalCharacterizationExperiment' or 'File'."}`, and `organism` together with `search_type="File"` (File objects have no organism field) returns `{"error": ..., "suggestion": ...}`, instead of facets.

#### Examples

```
# What histone marks are available for pancreas?
assay_title="Histone ChIP-seq", organ="pancreas"

# What assays exist for mouse brain?
organism="Mus musculus", organ="brain"

# What organs have ATAC-seq data?
assay_title="ATAC-seq"
```

---

### `encode_get_metadata`

List all valid values for a given filter parameter. Useful for discovering the correct names to use in searches. The lists are static (no API call) and come from the server's own catalog of ENCODE values.

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `metadata_type` | string | *required* | One of: `"assays"`, `"organisms"`, `"organs"`, `"biosample_types"`, `"file_formats"`, `"output_types"`, `"output_categories"`, `"assemblies"`, `"life_stages"`, `"replication_types"`, `"statuses"`, `"file_statuses"` |

#### Returns

```json
{
  "metadata_type": "assays",
  "values": [
    "Histone ChIP-seq",
    "TF ChIP-seq",
    "ATAC-seq",
    "DNase-seq",
    "total RNA-seq",
    "..."
  ],
  "count": 80
}
```

`count` is simply `len(values)`:

| metadata_type | Values |
|---------------|--------|
| assays | 80 |
| organisms | 5 |
| organs | 66 |
| biosample_types | 8 |
| file_formats | 38 |
| output_types | 91 |
| output_categories | 6 |
| assemblies | 17 |
| life_stages | 7 |
| replication_types | 3 |
| statuses | 8 |
| file_statuses | 7 |

---

## Experiment Details

### `encode_get_experiment`

Get complete metadata for a single experiment, including all associated files, controls, replicate counts, and audit counts.

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `accession` | string | *required* | ENCODE experiment accession (e.g., `"ENCSR133RZO"`) |

#### Returns

```json
{
  "accession": "ENCSR133RZO",
  "assay_title": "Histone ChIP-seq",
  "assay_term_name": "ChIP-seq",
  "target": "H3K27me3",
  "biosample_summary": "Homo sapiens pancreas tissue female child (16 years)",
  "description": "H3K27me3 ChIP-seq on pancreas tissue female child (16 years)",
  "status": "released",
  "date_released": "2021-06-24",
  "lab": "Bradley Bernstein, Broad",
  "award": "ENCODE",
  "organism": "Homo sapiens",
  "organ": "pancreas",
  "biosample_type": "tissue",
  "life_stage": "child 16 years",
  "replication_type": "unreplicated",
  "assembly": ["GRCh38"],
  "bio_replicate_count": 1,
  "tech_replicate_count": 2,
  "possible_controls": ["ENCSR618UQQ"],
  "related_series": [],
  "documents": [
    "/documents/75bad2f5-a924-40fe-9c48-ed322649bc31/",
    "..."
  ],
  "url": "https://www.encodeproject.org/experiments/ENCSR133RZO/",
  "files": [
    {
      "accession": "ENCFF635JIA",
      "file_format": "bed",
      "file_type": "bed narrowPeak",
      "output_type": "pseudoreplicated peaks",
      "output_category": "annotation",
      "file_size": 40482,
      "file_size_human": "39.5 KB",
      "assembly": "GRCh38",
      "biological_replicates": [1],
      "technical_replicates": ["1_1", "1_2"],
      "status": "released",
      "download_url": "https://www.encodeproject.org/files/ENCFF635JIA/@@download/ENCFF635JIA.bed.gz",
      "s3_uri": "s3://encode-public/2021/06/23/c5d28a48-3c7c-4b0f-978c-0ab0ec5c6068/ENCFF635JIA.bed.gz",
      "md5sum": "2a41c04233d7ba1cac7b73b912161d50",
      "experiment_accession": "ENCSR133RZO",
      "experiment_assay": "Histone ChIP-seq",
      "biosample_summary": "",
      "preferred_default": true,
      "date_created": "2021-06-23T11:04:10.999047+00:00"
    },
    "..."
  ],
  "audit_error_count": 0,
  "audit_not_compliant_count": 0,
  "audit_warning_count": 8,
  "audit_internal_action_count": 2
}
```

The experiment has 14 files (5 documents); one of each is shown.

Notes on the shape:

- Controls are under `possible_controls` (a list of accessions), not `controls`.
- Audit levels are the four `audit_*_count` integers; there is no nested `audit` object and no per-file audit information.
- `files` holds complete file records — the same 19 fields `encode_get_file_info` returns. Their `biosample_summary` is empty: ENCODE's File objects carry no biosample summary (the experiment's is at the top level). The same holds in every tool that returns file records.
- An unknown or malformed accession raises a tool error rather than returning an `error` field.

#### Accession format

ENCODE accessions follow the pattern `ENC` + 2-4 uppercase letters + 3-8 alphanumeric characters:

- Experiments: `ENCSR` + 6 characters (e.g., `ENCSR133RZO`)
- Files: `ENCFF` + 6 characters (e.g., `ENCFF635JIA`)
- Biosamples: `ENCBS` + 6 characters
- Donors: `ENCDO` + 6 characters

---

## File Operations

### `encode_list_files`

List the files of a specific experiment with optional format, type, and assembly filters.

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `experiment_accession` | string | *required* | Experiment accession (e.g., `"ENCSR133RZO"`) |
| `file_format` | string \| null | null | `"fastq"`, `"bam"`, `"bed"`, `"bigWig"`, `"bigBed"`, `"tsv"`, `"hic"` |
| `file_type` | string \| null | null | `"bed narrowPeak"`, `"bed broadPeak"`, etc. |
| `output_type` | string \| null | null | See [Output Types](#output-types) |
| `output_category` | string \| null | null | `"raw data"`, `"alignment"`, `"signal"`, `"annotation"`, `"quantification"`, `"reference"` |
| `assembly` | string \| null | null | `"GRCh38"`, `"hg19"`, `"mm10"` |
| `status` | string \| null | null | `"released"`, `"archived"`, `"in progress"` |
| `preferred_default` | bool \| null | null | `true` returns only recommended files |
| `limit` | int | 200 | Max files to return (clamped to 1-1000) |
| `offset` | int | 0 | Skip the first N matching files. Pass the previous reply's `next_offset` to continue |

#### Returns

```json
{
  "files": [
    {
      "accession": "ENCFF635JIA",
      "file_format": "bed",
      "file_type": "bed narrowPeak",
      "output_type": "pseudoreplicated peaks",
      "output_category": "annotation",
      "file_size": 40482,
      "file_size_human": "39.5 KB",
      "assembly": "GRCh38",
      "biological_replicates": [1],
      "technical_replicates": ["1_1", "1_2"],
      "status": "released",
      "download_url": "https://www.encodeproject.org/files/ENCFF635JIA/@@download/ENCFF635JIA.bed.gz",
      "s3_uri": "s3://encode-public/2021/06/23/c5d28a48-3c7c-4b0f-978c-0ab0ec5c6068/ENCFF635JIA.bed.gz",
      "md5sum": "2a41c04233d7ba1cac7b73b912161d50",
      "experiment_accession": "ENCSR133RZO",
      "experiment_assay": "Histone ChIP-seq",
      "biosample_summary": "",
      "preferred_default": true,
      "date_created": "2021-06-23T11:04:10.999047+00:00"
    }
  ],
  "total": 1,
  "has_more": false,
  "next_offset": null
}
```

This is `experiment_accession="ENCSR133RZO", file_format="bed"`: the experiment has one BED file (and 14 files in all).

- `files` holds the file records, the same 19 fields `encode_get_file_info` returns.
- `total` is the number of files that match the filters. When it is larger than `offset + limit`, `has_more` is true and `next_offset` is the `offset` for the next call; otherwise `next_offset` is `null`.
- `file_size` is in bytes; `file_size_human` is the formatted version (`"39.5 KB"`). The absolute download link is `download_url` (there is no `href` or `path` field).

---

### `encode_search_files`

Search files across all experiments. Combines experiment filters (assay, organ, target) with file filters (format, output type, assembly).

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `file_format` | string \| null | null | File format filter |
| `file_type` | string \| null | null | Specific file type |
| `output_type` | string \| null | null | Output type filter |
| `output_category` | string \| null | null | Output category filter |
| `assembly` | string \| null | null | Genome assembly |
| `assay_title` | string \| null | null | Assay type of parent experiment |
| `organism` | string \| null | null | Organism of parent experiment |
| `organ` | string \| null | null | Organ of parent experiment |
| `biosample_type` | string \| null | null | Biosample type |
| `target` | string \| null | null | ChIP-seq target label |
| `status` | string | `"released"` | File status |
| `preferred_default` | bool \| null | null | Only recommended files |
| `search_term` | string \| null | null | Free text search |
| `limit` | int | 25 | Max results (clamped to 1-1000) |
| `offset` | int | 0 | Pagination offset |

#### Returns

```json
{
  "results": [
    {
      "accession": "ENCFF186PZN",
      "file_format": "bigWig",
      "file_type": "bigWig",
      "output_type": "fold change over control",
      "output_category": "signal",
      "file_size": 1325853979,
      "file_size_human": "1.2 GB",
      "assembly": "GRCh38",
      "biological_replicates": [1],
      "technical_replicates": ["1_1", "1_2"],
      "status": "released",
      "download_url": "https://www.encodeproject.org/files/ENCFF186PZN/@@download/ENCFF186PZN.bigWig",
      "s3_uri": "s3://encode-public/2021/06/23/b5191082-6b64-4f95-880d-94a9852eb764/ENCFF186PZN.bigWig",
      "md5sum": "a735b39e5a074c39a42db7299767a444",
      "experiment_accession": "ENCSR133RZO",
      "experiment_assay": "Histone ChIP-seq",
      "biosample_summary": "",
      "preferred_default": false,
      "date_created": "2021-06-23T11:04:07.731630+00:00"
    }
  ],
  "total": 34,
  "limit": 25,
  "offset": 0,
  "has_more": true,
  "next_offset": 25
}
```

This is the first of the 34 records for `file_format="bigWig", output_type="fold change over control", assay_title="Histone ChIP-seq", organ="pancreas", target="H3K27me3"`.

Notes on the shape:

- The parent experiment is `experiment_accession` (with `experiment_assay` alongside it); this tool does not emit a `dataset` field.
- Sizes are per file only — nothing here aggregates them. Use `encode_batch_download` with `dry_run=True` for a total.
- `filter_warnings` and `suggestion` behave as in `encode_search_experiments`, and so does paging: only the first 1000 results can be paged through (`paging_note` says when more match).
- Setting `organism` switches the search to a two-step walk (experiments first, then their files). On that path `total` counts the files the walk collected, and a `total_note` string is added when that count is a lower bound: the walk stopped once it held more files than the page needs, or it could not read every matching experiment.

#### Examples

```
# All BED files from pancreas ChIP-seq
file_format="bed", assay_title="Histone ChIP-seq", organ="pancreas"

# Replicated peaks for H3K27me3 in GRCh38. Histone ChIP-seq has no IDR thresholded peaks
# (those exist for TF ChIP-seq and ATAC-seq only); a histone experiment's peak set is
# "replicated peaks" or "pseudoreplicated peaks".
output_type="replicated peaks", target="H3K27me3", assembly="GRCh38"

# BigWig signal tracks from brain ATAC-seq
file_format="bigWig", assay_title="ATAC-seq", organ="brain"
```

---

### `encode_get_file_info`

Get detailed metadata for a single file by accession.

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `accession` | string | *required* | File accession (e.g., `"ENCFF635JIA"`) |

#### Returns

```json
{
  "accession": "ENCFF635JIA",
  "file_format": "bed",
  "file_type": "bed narrowPeak",
  "output_type": "pseudoreplicated peaks",
  "output_category": "annotation",
  "file_size": 40482,
  "file_size_human": "39.5 KB",
  "assembly": "GRCh38",
  "biological_replicates": [1],
  "technical_replicates": ["1_1", "1_2"],
  "status": "released",
  "download_url": "https://www.encodeproject.org/files/ENCFF635JIA/@@download/ENCFF635JIA.bed.gz",
  "s3_uri": "s3://encode-public/2021/06/23/c5d28a48-3c7c-4b0f-978c-0ab0ec5c6068/ENCFF635JIA.bed.gz",
  "md5sum": "2a41c04233d7ba1cac7b73b912161d50",
  "experiment_accession": "ENCSR133RZO",
  "experiment_assay": "Histone ChIP-seq",
  "biosample_summary": "",
  "preferred_default": true,
  "date_created": "2021-06-23T11:04:10.999047+00:00"
}
```

These 19 fields are the complete record (`biosample_summary` is empty; see `encode_get_experiment`). Sequencing details such as run type, read length, or paired-end partner are not included, and quality metrics are not returned by this tool — query the ENCODE portal directly if you need them.

---

## Downloads

### `encode_download_files`

Download specific files by accession to a local directory. Supports MD5 verification and flexible file organization.

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `file_accessions` | list[string] | *required* | File accessions to download |
| `download_dir` | string | *required* | Local directory path. `~` is expanded; a relative path starts at the project folder the client names in `CLAUDE_PROJECT_DIR`, otherwise at the server's working directory |
| `organize_by` | string | `"flat"` | Directory structure (see below) |
| `verify_md5` | bool | `true` | Verify file integrity after download |

#### `organize_by` options

| Value | Structure |
|-------|-----------|
| `"flat"` | All files in `download_dir/` |
| `"experiment"` | `download_dir/ENCSR.../filename` |
| `"format"` | `download_dir/bed/filename` |
| `"experiment_format"` | `download_dir/ENCSR.../bed/filename` |

#### Returns

```json
{
  "downloaded": [
    {
      "accession": "ENCFF635JIA",
      "file_path": "/Users/you/data/ENCFF635JIA.bed.gz",
      "file_size": 40482,
      "file_size_human": "39.5 KB",
      "success": true,
      "error": "",
      "md5_verified": true
    }
  ],
  "errors": [
    {
      "accession": "ENCFF999ZZZ",
      "error": "Client error '404 Not Found' for url 'https://www.encodeproject.org/files/ENCFF999ZZZ/?format=json&frame=object'\nFor more information check: https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/404"
    }
  ],
  "summary": {
    "total_requested": 2,
    "successful": 1,
    "failed": 1,
    "total_size": 40482,
    "total_size_human": "39.5 KB"
  }
}
```

Each file is written to a uniquely named temporary file (`<name>.<random>.part`) beside the target and moved over the target only once the download has finished and, with `verify_md5` (the default) and an MD5 listed by ENCODE, passed the MD5 check, so a failed download leaves an existing file as it was. `errors` holds only accessions whose metadata could not be fetched. A download that fails stays in `downloaded` with `"success": false` and a non-empty `error`. `summary.failed` counts both.

---

### `encode_batch_download`

Search for files and download them all in one step. Defaults to **dry-run mode** (preview only).

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `download_dir` | string | *required* | Local directory path, resolved as in `encode_download_files` |
| `file_format` | string \| null | null | File format filter |
| `output_type` | string \| null | null | Output type filter |
| `output_category` | string \| null | null | Output category |
| `assembly` | string \| null | null | Genome assembly |
| `assay_title` | string \| null | null | Assay type |
| `organism` | string | `"Homo sapiens"` | Organism |
| `organ` | string \| null | null | Organ |
| `biosample_type` | string \| null | null | Biosample type |
| `target` | string \| null | null | ChIP-seq target label |
| `preferred_default` | bool \| null | null | Only recommended files |
| `organize_by` | string | `"experiment"` | File organization |
| `verify_md5` | bool | `true` | Verify checksums |
| `limit` | int | 100 | Max files (safety cap, clamped to 1-1000) |
| `dry_run` | bool | `true` | **Preview only.** Set `false` to download. |
| `offset` | int | 0 | Skip the first N matching files. Pass the previous reply's `next_offset` to continue |

#### Returns (dry_run=true)

```json
{
  "file_count": 100,
  "total_size": 209715200,
  "total_size_human": "200.0 MB",
  "files": [
    {
      "accession": "ENCFF635JIA",
      "file_format": "bed",
      "output_type": "pseudoreplicated peaks",
      "file_size": 40482,
      "file_size_human": "39.5 KB",
      "target_path": "/data/encode/ENCSR133RZO/ENCFF635JIA.bed.gz",
      "already_exists": false
    }
  ],
  "message": "Found 100 files (200.0 MB). Set dry_run=False to download.",
  "search_total": 142,
  "has_more": true,
  "next_offset": 100,
  "total_note": "Lower bound: files collected so far from matching experiments, not the full count"
}
```

Each entry in `files` is an object with those seven keys — `target_path` is where the file would land and `already_exists` says whether it is there already. `search_total` is how many files the underlying walk collected: exact when there is no `total_note`, a lower bound when there is one; `file_count` is how many of them this call would download (at most `limit`).

#### Returns (dry_run=false)

```json
{
  "downloaded": [
    {
      "accession": "ENCFF635JIA",
      "file_path": "/data/encode/ENCSR133RZO/ENCFF635JIA.bed.gz",
      "file_size": 40482,
      "file_size_human": "39.5 KB",
      "success": true,
      "error": "",
      "md5_verified": true
    }
  ],
  "summary": {
    "total_found": 142,
    "total_downloaded": 100,
    "successful": 100,
    "failed": 0,
    "total_size": 209715200,
    "total_size_human": "200.0 MB"
  },
  "has_more": true,
  "next_offset": 100,
  "total_note": "Lower bound: files collected so far from matching experiments, not the full count"
}
```

The summary differs from `encode_download_files`: it reports `total_found` (the same count as `search_total`) and `total_downloaded`, and there is no separate `errors` list — a failed download appears in `downloaded` with `"success": false`. `total_downloaded` counts the files that downloaded successfully, so it equals `successful`.

#### Returns (no matches)

```json
{
  "message": "No files found matching the search criteria.",
  "total": 0,
  "has_more": false,
  "next_offset": null,
  "suggestion": "Try broadening your search filters. Use encode_get_facets to see what data is available for your criteria."
}
```

`organism` always has a value here (it defaults to `"Homo sapiens"` and cannot be null), so the file search always takes its two-step walk over matching experiments. `total_note` appears in any of the three shapes when that walk's count is a lower bound: it stopped once it held more files than the page needs, or it could not read every matching experiment, in which case the note says how many it read. All three shapes also gain `filter_warnings` when a filter value is not a known ENCODE value. When `has_more` is true, call the tool again with `offset` set to `next_offset` to reach the rest; past the first 1000 files `next_offset` is `null` and a `paging_note` says to narrow the filters instead.

---

## Experiment Tracking

### `encode_track_experiment`

Add an experiment to your local library. Automatically fetches and stores associated publications and pipeline information.

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `accession` | string | *required* | Experiment accession |
| `fetch_publications` | bool | `true` | Also fetch publications (PMIDs, DOIs, authors) |
| `fetch_pipelines` | bool | `true` | Also fetch pipeline info (software, versions) |
| `notes` | string | `""` | Optional notes to attach |

#### Returns

```json
{
  "tracking": {
    "accession": "ENCSR425FUS",
    "action": "tracked"
  },
  "auto_linked_references": [
    {"type": "geo_accession", "id": "GSE187594"}
  ],
  "publications_found": 1,
  "publications": [
    {
      "pmid": "35045337",
      "doi": "10.1016/j.neuron.2021.12.019",
      "title": "Genome-wide Identification of the Genetic Basis of Amyotrophic Lateral Sclerosis",
      "authors": "Sai Zhang, Johnathan Cooper-Knock, Annika K. Weimer, ...",
      "journal": "Neuron",
      "year": "2022",
      "abstract": "Amyotrophic lateral sclerosis (ALS) is a complex disease leading to motor neuron ..."
    }
  ],
  "pipelines_found": 1,
  "pipelines": [
    {
      "title": "ENCODE4 v1.9.0 GRCh38",
      "version": "1.9.0",
      "software": [
        {"name": "overlap_peaks.py", "version": "ATAC v1.6.1"},
        {"name": "bedToBigBed", "version": "377"},
        {"name": "MACS", "version": "2.2.4"},
        "..."
      ],
      "status": "released"
    }
  ]
}
```

ENCSR425FUS is a Histone ChIP-seq (H3K27ac) experiment whose ENCODE record cites a publication; `authors`, `abstract` and the 10 `software` entries are shortened here; the other seven are BEDTools 2.29.0, overlap_peaks.py ATAC v1.3.0, Bowtie 2 2.3.4.3, Samtools 1.9, Sambamba 0.6.6, Picard 2.20.7 and cutadapt 2.5. Many experiments cite none: tracking ENCSR133RZO gives `"publications_found": 0` and one pipeline, `"ENCODE4 v1.8.0 GRCh38"`.

Notes on the shape:

- `tracking.action` is `"tracked"` for a new row or `"updated"` when the experiment was already in the library.
- `publications` come from the experiment's `references` on the ENCODE portal; `authors` is the portal's author list as one comma-separated string.
- `pipelines` has one entry per ENCODE analysis of the experiment: `title` and `version` are the analysis's, `software` lists the tools and versions recorded on the analysis's files (the step versions that ran), in the order the files list them.
- `auto_linked_references` appears only when a `GEO:` or `PMID:` cross-reference was newly linked from the experiment's `dbxrefs`.
- `publications_found` / `publications` are present only with `fetch_publications=true`, `pipelines_found` / `pipelines` only with `fetch_pipelines=true`.
- `redirect_note` appears only when the requested accession is an alternate (merged) accession: the experiment and everything stored with it (notes, references, publications, pipelines) are kept under the accession ENCODE returned, which the note names.
- `pipelines_note` appears only when the software lookup of an analysis failed: that pipeline's `software` is `null` in the reply and is not stored. Pipeline info stored by an earlier tracking is left unchanged; on a first tracking the pipelines are stored without that software. `pipelines_found` is the number of pipelines stored either way. Track the experiment again to retry.
- `notes` is stored but not echoed back; read it with `encode_list_tracked`.

#### Storage

Data is stored in a local SQLite database at `~/.encode_connector/tracker.db`. The database uses WAL mode for concurrent read access and includes tables for experiments, publications, pipeline info, quality metrics, derived files, and external references.

---

### `encode_list_tracked`

List all experiments in your local tracker with optional filters.

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `assay_title` | string \| null | null | Filter by assay type (partial match) |
| `organism` | string \| null | null | Filter by organism (partial match) |
| `organ` | string \| null | null | Filter by organ (partial match) |

#### Returns

```json
{
  "experiments": [
    {
      "accession": "ENCSR133RZO",
      "assay_title": "Histone ChIP-seq",
      "target": "H3K27me3",
      "biosample_summary": "Homo sapiens pancreas tissue female child (16 years)",
      "organism": "Homo sapiens",
      "organ": "pancreas",
      "biosample_type": "tissue",
      "status": "released",
      "date_released": "2021-06-24",
      "description": "H3K27me3 ChIP-seq on pancreas tissue female child (16 years)",
      "lab": "Bradley Bernstein, Broad",
      "award": "ENCODE",
      "assembly": "GRCh38",
      "replication_type": "unreplicated",
      "life_stage": "child 16 years",
      "url": "https://www.encodeproject.org/experiments/ENCSR133RZO/",
      "tracked_at": 1790182559.032736,
      "updated_at": 1790182560.283821,
      "notes": "Pancreas H3K27me3 for enhancer analysis",
      "publication_count": 0,
      "derived_file_count": 2
    },
    "..."
  ],
  "count": 3,
  "stats": {
    "tracked_experiments": 3,
    "publications": 1,
    "pipeline_records": 7,
    "quality_metrics": 0,
    "derived_files": 2,
    "external_references": 4,
    "db_path": "/Users/you/.encode_connector/tracker.db"
  }
}
```

The library here holds ENCSR133RZO, ENCSR186QKH (H3K27me3, pancreas, Bing Ren lab; one publication) and ENCSR124NNL (ATAC-seq, liver); one row is shown.

Notes on the shape:

- `tracked_at` and `updated_at` are epoch seconds (floats), not ISO strings.
- `assembly` is the stored text for the experiment; when its files span several assemblies the names are joined into one comma-separated string.
- `count` is the number of rows returned; `stats.tracked_experiments` counts the whole database.
- The raw ENCODE metadata kept in the database is stripped from this output.

---

### `encode_compare_experiments`

Analyze whether two tracked experiments are compatible for combined analysis. Checks organism, assembly, assay type, biosample, organ, target, replication, and lab.

**Prerequisite:** Both experiments must be tracked first via `encode_track_experiment`.

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `accession1` | string | *required* | First experiment accession |
| `accession2` | string | *required* | Second experiment accession |

#### Returns

```json
{
  "experiment_1": {
    "accession": "ENCSR133RZO",
    "assay": "Histone ChIP-seq",
    "biosample": "Homo sapiens pancreas tissue female child (16 years)"
  },
  "experiment_2": {
    "accession": "ENCSR124NNL",
    "assay": "ATAC-seq",
    "biosample": "Homo sapiens liver tissue male adult (67 years)"
  },
  "verdict": "COMPATIBLE_WITH_CAVEATS",
  "recommendation": "These experiments can be compared, but the warnings should be addressed in your analysis.",
  "compatible_aspects": [
    "Same organism: Homo sapiens",
    "Same assembly: GRCh38",
    "Same biosample type: tissue"
  ],
  "issues": [],
  "warnings": [
    "Different assay types: Histone ChIP-seq vs ATAC-seq. Multi-omic integration may be needed.",
    "Different organs/tissues: pancreas vs endocrine gland, exocrine gland, liver.",
    "Different labs: Bradley Bernstein, Broad vs Michael Snyder, Stanford. Batch effects possible."
  ]
}
```

`compatible_aspects`, `issues`, and `warnings` are plain prose strings, not field maps. Organs are compared as sets and printed sorted, so two experiments listing the same organs in a different order get `"Same organ: ..."`, not a warning. If either accession is not tracked, the whole response is `{"error": "Experiment ENCSR124NNL not tracked. Track it first."}`.

#### Verdicts

| Verdict | Meaning |
|---------|---------|
| `"FULLY_COMPATIBLE"` | No issues and no warnings |
| `"COMPATIBLE_WITH_CAVEATS"` | Combinable but review the warnings |
| `"NOT_COMPATIBLE"` | A blocking issue: different organisms, or no shared genome assembly |

---

### `encode_summarize_collection`

Summarize your tracked collection with counts grouped by assay, target, organism, organ, biosample type, and lab.

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `assay_title` | string \| null | null | Filter by assay type (partial match) |
| `organism` | string \| null | null | Filter by organism (partial match) |
| `organ` | string \| null | null | Filter by organ (partial match) |

#### Returns

```json
{
  "total_experiments": 3,
  "total_publications": 1,
  "total_derived_files": 2,
  "total_external_references": 4,
  "by_assay": {"Histone ChIP-seq": 2, "ATAC-seq": 1},
  "by_target": {"H3K27me3": 2, "none": 1},
  "by_organism": {"Homo sapiens": 3},
  "by_organ": {"pancreas": 2, "liver, endocrine gland, exocrine gland": 1},
  "by_biosample_type": {"tissue": 3},
  "by_lab": {"Michael Snyder, Stanford": 1, "Bing Ren, UCSD": 1, "Bradley Bernstein, Broad": 1}
}
```

The keys inside each `by_*` object are values observed in your own tracked rows, sorted by count. Missing values are bucketed as `"unknown"` (as `"none"` for `by_target`), and `by_target`, `by_organ`, and `by_lab` are truncated to their top 20 entries. When nothing matches the filters the response is just `{"total_experiments": 0, "message": "No tracked experiments found matching filters."}`.

---

### `encode_export_data`

Export tracked experiments as a table for Excel, R, or pandas.

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `format` | string | `"csv"` | `"csv"`, `"tsv"`, or `"json"` |
| `assay_title` | string \| null | null | Filter by assay type (partial match) |
| `organism` | string \| null | null | Filter by organism (partial match) |
| `organ` | string \| null | null | Filter by organ (partial match) |

#### Returns (json)

A bare JSON array of rows — the `encode_list_tracked` row fields plus `pmids` and `external_reference_count`.

```json
[
  {
    "accession": "ENCSR133RZO",
    "assay_title": "Histone ChIP-seq",
    "target": "H3K27me3",
    "biosample_summary": "Homo sapiens pancreas tissue female child (16 years)",
    "organism": "Homo sapiens",
    "organ": "pancreas",
    "biosample_type": "tissue",
    "status": "released",
    "date_released": "2021-06-24",
    "description": "H3K27me3 ChIP-seq on pancreas tissue female child (16 years)",
    "lab": "Bradley Bernstein, Broad",
    "award": "ENCODE",
    "assembly": "GRCh38",
    "replication_type": "unreplicated",
    "life_stage": "child 16 years",
    "url": "https://www.encodeproject.org/experiments/ENCSR133RZO/",
    "tracked_at": 1790182559.032736,
    "updated_at": 1790182560.283821,
    "notes": "Pancreas H3K27me3 for enhancer analysis",
    "publication_count": 0,
    "derived_file_count": 2,
    "pmids": "",
    "external_reference_count": 2
  }
]
```

`pmids` joins the PMIDs of the stored publications with `;` (ENCSR186QKH's row has `"32728046"`); references you link with `encode_link_reference` count in `external_reference_count` instead.

#### Returns (csv / tsv)

Raw delimited text, not JSON, with these 17 columns in this order:

```
accession, assay_title, target, organism, organ, biosample_type,
biosample_summary, lab, assembly, status, date_released,
replication_type, life_stage, publication_count, pmids,
derived_file_count, external_reference_count
```

The JSON rows are wider: they also carry `description`, `award`, `url`, `tracked_at`, `updated_at`, and `notes`. Values containing the separator or a quote are double-quoted with `""` escaping.

---

## Citations & Publications

### `encode_get_citations`

Get publications for tracked experiments. Supports export in BibTeX (LaTeX) and RIS (Endnote/Zotero/Mendeley) formats.

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `accession` | string \| null | null | Specific experiment. If null, returns all publications. |
| `export_format` | string | `"json"` | `"json"`, `"bibtex"`, or `"ris"` |

#### Returns (json)

```json
{
  "publications": [
    {
      "id": 1,
      "experiment_accession": "ENCSR186QKH",
      "pmid": "32728046",
      "doi": "10.1038/s41467-020-14743-w",
      "title": "An integrative ENCODE resource for cancer genomics",
      "authors": "Jing Zhang*, Donghoon Lee*, Vineet Dhiman*, ...",
      "journal": "Nature Communications",
      "year": "2020",
      "abstract": "ENCODE comprises thousands of functional genomics datasets, ..."
    }
  ],
  "count": 1
}
```

These are stored database rows, so they carry `id` and `experiment_accession` in addition to the seven fields `encode_track_experiment` reports (`authors` and `abstract` are shortened here). Publications come only from the ENCODE record; ENCSR133RZO cites none, so `accession="ENCSR133RZO"` returns `{"publications": [], "count": 0}`.

#### Returns (bibtex)

Raw BibTeX text (or the plain string `No publications found.`). The citation key is the PMID, falling back to the DOI and then to `encode_<experiment accession>`, with `.` and `/` replaced by `_` and a `_2`, `_3` suffix added when two entries would share a key. `&` and `%` in the title, author and journal fields are written as `\&` and `\%`:

```bibtex
@article{32728046,
  title = {An integrative ENCODE resource for cancer genomics},
  author = {Jing Zhang* and Donghoon Lee* and Vineet Dhiman* and ...},
  journal = {Nature Communications},
  year = {2020},
  doi = {10.1038/s41467-020-14743-w},
  pmid = {32728046},
  note = {ENCODE experiment: ENCSR186QKH},
}
```

#### Returns (ris)

Raw RIS text (or `No publications found.`), one `AU` line per author (author lists are split at commas, ", and" and "&") and an `AB` line with the abstract when there is one:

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
N1  - ENCODE experiment: ENCSR186QKH
AB  - ENCODE comprises thousands of functional genomics datasets, ...
ER  -
```

Neither export format is JSON — do not try to parse them.

---

### `encode_link_reference`

Link an external identifier (PubMed, bioRxiv, ClinicalTrials.gov, GEO) to a tracked experiment.

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `experiment_accession` | string | *required* | Tracked experiment accession |
| `reference_type` | string | *required* | `"pmid"`, `"doi"`, `"nct_id"`, `"preprint_doi"`, `"geo_accession"`, or `"other"` |
| `reference_id` | string | *required* | The identifier value |
| `description` | string | `""` | Why this reference is linked |

#### Returns

```json
{
  "action": "linked",
  "experiment_accession": "ENCSR133RZO",
  "reference_type": "pmid",
  "reference_id": "32728249"
}
```

`action` is `"linked"` for a new link or `"already_linked"` when the same triple exists. `description` is stored but not echoed. If the experiment is not tracked the response is `{"error": "Experiment ENCSR133RZO not tracked. Track it first."}`.

---

### `encode_get_references`

Get external references linked to tracked experiments, ready to hand to PubMed, bioRxiv, or ClinicalTrials.gov tools.

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `experiment_accession` | string \| null | null | Filter by experiment |
| `reference_type` | string \| null | null | Filter by type: `"pmid"`, `"doi"`, `"nct_id"`, `"preprint_doi"`, `"geo_accession"`, `"other"` |

#### Returns

```json
{
  "references": [
    {
      "id": 4,
      "experiment_accession": "ENCSR133RZO",
      "reference_type": "pmid",
      "reference_id": "32728249",
      "description": "ENCODE Phase III encyclopaedia paper",
      "linked_at": 1790182563.4871528
    },
    {
      "id": 1,
      "experiment_accession": "ENCSR133RZO",
      "reference_type": "geo_accession",
      "reference_id": "GSE187091",
      "description": "Auto-extracted from ENCODE dbxrefs",
      "linked_at": 1790182559.034324
    }
  ],
  "count": 2
}
```

References are ordered newest first; `linked_at` is epoch seconds.

---

## Data Provenance

### `encode_log_derived_file`

Log a file you created from ENCODE data. Creates a provenance record linking your derived file back to the original source data.

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `file_path` | string | *required* | Path to your derived file |
| `source_accessions` | list[string] | *required* | ENCODE accessions this was derived from (experiment or file accessions) |
| `description` | string | `""` | What the file contains |
| `file_type` | string | `""` | File type (e.g., `"filtered_peaks"`, `"merged_signal"`, `"differential"`) |
| `tool_used` | string | `""` | Software used (e.g., `"bedtools intersect"`, `"DESeq2"`, `"deepTools"`) |
| `parameters` | string | `""` | Command or parameters used |

#### Returns

```json
{
  "success": true,
  "record_id": 1,
  "file_path": "~/analysis/filtered_peaks.bed",
  "source_accessions": ["ENCSR133RZO", "ENCFF635JIA"],
  "message": "Provenance logged. Use encode_get_provenance to view the full chain."
}
```

`description`, `file_type`, `tool_used`, and `parameters` are stored but not echoed here — read them back with `encode_get_provenance`.

---

### `encode_get_provenance`

View provenance chains from derived files back to original ENCODE source data.

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `file_path` | string \| null | null | Get provenance for a specific derived file |
| `source_accession` | string \| null | null | List all files derived from a specific accession |

Provide one or the other. If `file_path` is null, the tool lists derived files; if `source_accession` is null too, it lists all of them.

#### Returns (file_path)

A single record with its resolved sources:

```json
{
  "id": 1,
  "file_path": "~/analysis/filtered_peaks.bed",
  "source_accessions": ["ENCSR133RZO", "ENCFF635JIA"],
  "description": "H3K27me3 peaks filtered to promoter regions",
  "created_at": 1790182563.487241,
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

A source that is not in your tracker appears as `{"accession": ..., "tracked": false}`. If no record exists for the path, the response is `{"error": "No provenance record for ~/analysis/filtered_peaks.bed"}`.

#### Returns (source_accession)

```json
{
  "derived_files": [
    {
      "id": 1,
      "file_path": "~/analysis/filtered_peaks.bed",
      "source_accessions": ["ENCSR133RZO", "ENCFF635JIA"],
      "description": "H3K27me3 peaks filtered to promoter regions",
      "created_at": 1790182563.487241,
      "file_type": "filtered_peaks",
      "tool_used": "bedtools intersect",
      "parameters": "bedtools intersect -a ENCFF635JIA.bed -b promoters.bed -u",
      "notes": ""
    }
  ],
  "count": 1
}
```

`created_at` is epoch seconds, and the list entries carry no `source_experiments` — ask for a single `file_path` to resolve those.

---

## Authentication

### `encode_manage_credentials`

Manage ENCODE API credentials for accessing restricted or unreleased data. Most ENCODE data is public and needs no authentication.

`ENCODE_ACCESS_KEY` and `ENCODE_SECRET_KEY` (set by the plugin's two credential options) take priority over stored keys; they stay in memory and are never stored. Keys saved with `action="store"` go to your OS keyring (macOS Keychain, Linux Secret Service, Windows Credential Locker), or, without one, to `~/.encode_connector/credentials.enc`, a file only your user account can read whose key is derived from the machine and user name (see Returns (store)).

#### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `action` | string | *required* | `"store"`, `"check"`, or `"clear"` |
| `access_key` | string \| null | null | ENCODE access key (required for `"store"`) |
| `secret_key` | string \| null | null | ENCODE secret key (required for `"store"`) |

#### Returns (check)

```json
{
  "credentials_configured": false,
  "message": "No credentials configured. You can still access all public ENCODE data. Use action='store' with your ENCODE access key pair to access restricted data."
}
```

#### Returns (store)

```json
{
  "success": true,
  "message": "Credentials stored securely in: OS keyring (macOS Keychain / Linux Secret Service / Windows Credential Locker)",
  "note": "The OS keyring encrypts them; they are not written to a file."
}
```

Without an OS keyring the message names the fallback file instead, and the note says what protects it: only your user account can read it, and its key is derived from the machine and user name, which does not protect the keys from someone who can read your files. When neither can be written, the keys are kept in memory for the session.

When `ENCODE_ACCESS_KEY` and `ENCODE_SECRET_KEY` hold a key pair (not empty and not an unfilled `${...}` placeholder), the reply also has an `environment_note`: the stored credentials are used for the rest of the session, but from the next start the environment variables take priority, so unset them to use the stored credentials.

Calling `"store"` without both keys returns `{"error": ..., "help": ...}` instead.

#### Returns (clear)

```json
{
  "success": true,
  "message": "All stored credentials have been removed."
}
```

If the keyring or the fallback file could not be emptied, or a keyring backend exists but could not be reached (a locked keychain, for example), the reply is `{"success": false, "message": ...}` and says what to delete by hand; the leftover keys are not used again in that session.

When `ENCODE_ACCESS_KEY` and `ENCODE_SECRET_KEY` hold a key pair in the server's environment (not empty and not an unfilled `${...}` placeholder), a `note` is added: the server ignores them until it restarts, and then they supply the credentials again (in memory, not stored) unless you unset them.

---

## Data Types & Constants

### Assay Types

The most commonly used assay types (`encode_get_metadata("assays")` returns all 80):

| Category | Assay Titles |
|----------|-------------|
| **Histone/Chromatin** | `"Histone ChIP-seq"`, `"TF ChIP-seq"`, `"Mint-ChIP-seq"`, `"ATAC-seq"`, `"DNase-seq"`, `"MNase-seq"` |
| **Transcription** | `"total RNA-seq"`, `"polyA plus RNA-seq"`, `"small RNA-seq"`, `"long read RNA-seq"`, `"CAGE"`, `"RAMPAGE"`, `"PRO-seq"`, `"PRO-cap"`, `"GRO-cap"` |
| **3D Genome** | `"intact Hi-C"`, `"in situ Hi-C"`, `"dilution Hi-C"`, `"Hi-C"`, `"capture Hi-C"`, `"ChIA-PET"`, `"5C"` |
| **DNA Methylation** | `"WGBS"`, `"RRBS"`, `"MeDIP-seq"`, `"MRE-seq"` |
| **RNA binding** | `"eCLIP"`, `"iCLIP"` |
| **Functional characterization** | `"STARR-seq"`, `"MPRA"`, `"CRISPR screen"`, `"proliferation CRISPR screen"`, `"Flow-FISH CRISPR screen"`, `"FACS CRISPR screen"`, `"Control STARR-seq"`, `"Control MPRA"`, `"Control CRISPR screen"`, `"perturbation followed by scRNA-seq"`, `"perturbation followed by snATAC-seq"`, `"pooled clone sequencing"` |
| **Single Cell** | `"scRNA-seq"`, `"snATAC-seq"`, `"snRNA-seq"`, `"long read scRNA-seq"` |
| **Perturbation** | `"CRISPRi RNA-seq"`, `"shRNA RNA-seq"`, `"siRNA RNA-seq"`, `"CRISPR RNA-seq"` |

`"RNA-seq"` on its own is not an ENCODE assay title — use `"total RNA-seq"` or `"polyA plus RNA-seq"`.

ENCODE's Hi-C experiments are mostly `"intact Hi-C"` (366 released) and `"in situ Hi-C"` (129); only 6 carry the bare title `"Hi-C"`, so search the specific title. The 12 functional characterization assays in that row are ENCODE `FunctionalCharacterizationExperiment` objects, not `Experiment` objects; `encode_search_experiments` and `encode_get_facets` search that object type when `assay_title` is one of them. ENCODE has no released experiments titled CUT&RUN, CUT&Tag, GRO-seq, HiChIP, Micro-C or PLAC-seq; the `pipeline-cutandrun` skill processes your own CUT&RUN/CUT&Tag FASTQs.

### Organs

```
adipose tissue, adrenal gland, arterial blood vessel, blood, blood vessel,
bodily fluid, bone element, bone marrow, brain, breast, bronchus, colon,
connective tissue, ear, embryo, endocrine gland, epithelium, esophagus,
exocrine gland, extraembryonic component, eye, gallbladder, gonad,
hair follicle, heart, immune organ, intestine, kidney, large intestine,
limb, liver, lung, lymph node, lymphatic vessel, lymphoid tissue,
major salivary gland, mammary gland, mouth, musculature of body, nerve,
nose, ovary, pancreas, pericardium, penis, placenta, prostate gland,
skeleton, skin of body, skin of prepuce of penis, small intestine,
spinal cord, spleen, stomach, testis, thymus, thyroid gland, tongue,
tonsil, trachea, ureter, urinary bladder, uterus, vagina, vasculature, vein
```

### File Formats

```
fastq, bam, bed, bigWig, bigBed, tsv, csv, tar, hic, tagAlign, bedpe,
pairs, fasta, gff, gtf, idat, CEL, rcc, sra, csfasta, csqual, 2bit,
database, vcf, bigInteract, idx, txt, h5ad, hdf5, sam, wig, starch,
chain, PWM, btr, cndb, nucle3d, yaml
```

### Output Types

The most commonly used output types (`encode_get_metadata("output_types")` returns all 91):

| Category | Output Types |
|----------|-------------|
| **Raw** | `"reads"`, `"index reads"`, `"filtered reads"` |
| **Alignment** | `"alignments"`, `"unfiltered alignments"`, `"transcriptome alignments"` |
| **Signal** | `"signal of unique reads"`, `"signal of all reads"`, `"signal p-value"`, `"fold change over control"` |
| **Peaks** | `"peaks"`, `"IDR thresholded peaks"`, `"pseudoreplicated peaks"`, `"replicated peaks"`, `"conservative IDR thresholded peaks"`, `"optimal IDR thresholded peaks"`, `"candidate Cis-Regulatory Elements"` |
| **Quantification** | `"gene quantifications"`, `"transcript quantifications"`, `"exon quantifications"` |
| **3D Genome** | `"contact matrix"`, `"mapping quality thresholded contact matrix"`, `"contact domains"`, `"loops"`, `"genome compartments"` |
| **Methylation** | `"methylation state at CpG"`, `"methylation state at CHG"`, `"methylation state at CHH"` |

Chromatin loops are `"loops"` and TADs are `"contact domains"` — ENCODE has no `"chromatin interactions"` or `"topologically associated domains"` output type.

Which peak type an experiment has depends on its assay: only TF ChIP-seq and ATAC-seq have `"IDR thresholded peaks"`. Histone ChIP-seq has `"replicated peaks"` or `"pseudoreplicated peaks"` (the pseudoreplicated set can be the preferred default even for a replicated experiment) and no IDR peaks at all. DNase-seq BED files are `"peaks"`, `"hotspots"`, `"footprints"`, `"FDR cut rate"` or `"DHS peaks"`.

### Genome Assemblies

| Assembly | Organism |
|----------|----------|
| `GRCh38` | Human (current) |
| `hg19` | Human (legacy) |
| `T2T-CHM13` | Human (telomere-to-telomere) |
| `mm10` | Mouse (current) |
| `mm9` | Mouse (legacy) |
| `GRCm39` | Mouse (newest) |
| `dm6` | Fly |
| `ce11` | Worm |

`encode_get_metadata("assemblies")` returns all 17, including the legacy `dm3` and `ce10` builds and the `-minimal` variants.

---

## Rate Limits & Performance

- ENCODE API rate limit: **10 requests per second** (automatically handled)
- Download concurrency: **3 parallel downloads**
- Search results: at most **1000** per call, and only the first **1000** matches of a search can be paged through (add filters to reach the rest)
- Download timeout: **5 minutes** per file
- Metadata and facet responses are cached for **1 hour**
- All downloads verified with **MD5 checksums** by default

## Local Storage

| Path | Contents |
|------|----------|
| `~/.encode_connector/tracker.db` | SQLite database with tracked experiments, publications, pipelines, provenance |
| `~/.encode_connector/credentials.enc` | Fernet-encrypted credentials, used only when no OS keyring is available. The key is derived from the machine and user name, so the protection is the file's 0600 mode |
| `~/.encode_connector/.salt` | PBKDF2 salt for credential encryption fallback (0600 permissions) |
| OS Keyring | Encrypted ENCODE API credentials (macOS Keychain / Linux Secret Service / Windows Credential Locker) |

## Security

- **SSRF prevention**: All API paths validated before requests
- **Path traversal prevention**: Download paths sanitized and resolved
- **Input validation**: Accessions, dates, URLs validated before use
- **Auth header stripping**: Credentials not sent to redirect destinations (S3/CDN); redirects are followed only to encodeproject.org and ENCODE's S3 buckets
- **Rate limiting**: Respects ENCODE's 10 req/sec policy
- **Credential storage**: OS keyring; without one, a 0600 file encrypted with a machine-derived key (PBKDF2 + Fernet), which is not protection against someone who can read your files
- **Certificate verification**: Always enforced (no `verify=False`)
- **SQL injection prevention**: Parameterized queries + LIKE pattern escaping
