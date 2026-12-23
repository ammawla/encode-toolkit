---
name: download-encode
description: Download ENCODE genomics files (BED, FASTQ, BAM, bigWig, etc.) to the user's machine. Use when the user wants to download data files from ENCODE experiments.
---

# Download ENCODE Files

## When to Use

- User wants to download ENCODE data files to their local machine
- User asks to "download", "get", or "fetch" ENCODE files
- User needs specific file formats (BED, FASTQ, BAM, bigWig) from experiments
- User wants to batch download files matching search criteria
- User needs to verify file integrity after download (MD5 checksums)
- User asks about organizing downloaded files by experiment or format

Help the user download ENCODE data files to their local machine.

## Download Strategy

1. **Specific files by accession**: Use `encode_download_files` with file accession IDs (e.g., "ENCFF635JIA").

2. **Batch download by criteria**: Use `encode_batch_download` to search and download in one step.
   - Always start with `dry_run=True` (default) to preview what will be downloaded
   - Show the user the file count, total size, and file list
   - Only proceed with `dry_run=False` after user confirms

3. **Download organization options**:
   - `"flat"`: All files in one directory
   - `"experiment"`: Organized by experiment accession (recommended)
   - `"format"`: Organized by file format
   - `"experiment_format"`: Organized by experiment, then format

## Important Notes

- All downloads include MD5 verification by default (`verify_md5=True`)
- Ask the user for a download directory if not specified. `~` is expanded, and a relative `download_dir` starts at the user's project folder (`CLAUDE_PROJECT_DIR`) when the client sets it, otherwise at the server's working directory; an absolute path leaves no doubt
- Each file is written to a temporary `<name>.<random>.part` file and replaces the target only after the MD5 check passes
- Downloads follow redirects only to encodeproject.org and ENCODE's S3 buckets
- Warn about large downloads (>1GB total or >50 files)
- Files already on disk are skipped when their MD5 matches ENCODE's checksum; this check only runs with `verify_md5=True` (the default)
- For restricted files, credentials must be configured first via `encode_manage_credentials`

## Pitfalls & Edge Cases

1. **Disk space**: BAM files can be 5-50GB each; FASTQ files 1-20GB. Before any batch download, warn the user about estimated total size from the dry_run preview. A single ChIP-seq experiment can produce 10-30GB of raw data files.
2. **MD5 verification failures**: If MD5 verification fails, the file may be corrupted or incompletely downloaded. Always re-download rather than skipping verification. Never set `verify_md5=False` unless the user explicitly requests it and understands the risk.
3. **Downloading too much data**: Users often request BAM files when they only need peak calls or signal tracks. Suggest `preferred_default=True` to get ENCODE's recommended files, or filter by `output_type` (e.g., "IDR thresholded peaks" for TF ChIP-seq, "pseudoreplicated peaks" or "replicated peaks" for Histone ChIP-seq, "signal p-value" for signal tracks) to avoid downloading raw data unnecessarily.
4. **Restricted/unreleased data**: Files with status other than "released" may require ENCODE credentials. Use `encode_manage_credentials(action="check")` to verify credentials are configured before attempting to download restricted data.
5. **Mixed assemblies in batch download**: Always specify the `assembly` filter (e.g., "GRCh38") in batch downloads. Without it, you may download files aligned to different genome assemblies (hg19, GRCh38, mm10), making downstream analysis impossible.
6. **Failed transfers are not retried**: `encode_download_files` and `encode_batch_download` use the same downloader (up to 3 files at a time), and neither retries a transfer that times out or fails. Find entries with `"success": false` in `downloaded[]` and re-run those accessions with `encode_download_files`. `encode_batch_download` stops at `limit` files per call (default 100).

## File Type Guide

When users request "files" without specifying a type, use this priority to suggest the right output_type:
- **Peak analysis**: `output_type="IDR thresholded peaks"` for TF ChIP-seq and ATAC-seq; `output_type="pseudoreplicated peaks"` or `"replicated peaks"` for Histone ChIP-seq (the histone pipeline does not run IDR, so IDR thresholded peaks barely exist for histone marks)
- **Signal visualization**: `file_format="bigWig"`, `output_type="signal p-value"` (the track ENCODE marks preferred_default for ChIP-seq and ATAC-seq) or `"fold change over control"` (for genome browser tracks)
- **Gene expression**: `output_type="gene quantifications"` (for RNA-seq TPM/FPKM tables)
- **Raw data reprocessing**: `file_format="fastq"` (only when user needs to run their own pipeline)
- **Quick defaults**: `preferred_default=True` (ENCODE's recommended files for any experiment)

### What to Download for Each Analysis

| Analysis Goal | File Format | Output Type | Why This File |
|---|---|---|---|
| Peak locations (TF ChIP-seq, ATAC-seq) | bed narrowPeak | IDR thresholded peaks | Peaks passing the irreproducible discovery rate threshold across replicates |
| Peak locations (Histone ChIP-seq) | bed narrowPeak | pseudoreplicated peaks or replicated peaks | The histone pipeline uses peak overlap, not IDR; replicated peaks exist only for experiments with 2+ replicates |
| Broad domain marks (H3K27me3, H3K9me3) | bed narrowPeak | pseudoreplicated peaks or replicated peaks | ENCODE releases histone peaks as narrowPeak, broad marks included; if you need broad domains, call them yourself (e.g., MACS2 `--broad`) from the ENCODE alignments |
| Signal visualization | bigWig | fold change over control | Normalized signal track for genome browser display |
| Signal statistics | bigWig | signal p-value | Statistical significance of signal over background; ENCODE's preferred_default signal track for ChIP-seq and ATAC-seq |
| Raw data reprocessing | fastq | reads | Starting from scratch with your own pipeline |
| Alignment inspection | bam | alignments | Check read mapping quality, fragment sizes, duplicates |
| Browser-compatible peaks | bigBed | same output type as the bed peaks (e.g., replicated peaks) | UCSC/IGV-compatible binary peak format |
| Gene expression levels | tsv | gene quantifications | TPM/FPKM tables for RNA-seq differential expression |
| Transcript isoforms | tsv | transcript quantifications | Isoform-level expression for splicing analysis |
| 3D genome contacts | hic | contact matrix | Hi-C interaction matrices for loop/TAD calling |
| Methylation levels | bed | methylation state at CpG | Per-CpG methylation fractions for WGBS |

### Assay-Specific Recommendations

| Assay | Primary Download | Secondary Download |
|---|---|---|
| Histone ChIP-seq | pseudoreplicated peaks or replicated peaks (bed) | signal p-value or fold change over control (bigWig) |
| TF ChIP-seq | IDR thresholded peaks (bed) | signal p-value or fold change over control (bigWig) |
| ATAC-seq | IDR thresholded peaks, or pseudoreplicated / replicated peaks (bed) | signal p-value or fold change over control (bigWig) |
| DNase-seq | peaks (bed) | read-depth normalized signal (bigWig) |
| RNA-seq | gene quantifications (tsv) | plus strand / minus strand signal of unique reads (bigWig); older unstranded libraries: signal of unique reads |
| WGBS | methylation state at CpG (bed) | signal (bigWig) |
| Hi-C (in situ Hi-C, intact Hi-C) | contact matrix or mapping quality thresholded contact matrix (hic) | contact domains (bedpe) |
| eCLIP | peaks (bed) | plus strand / minus strand signal of unique reads (bigWig) |
| CUT&RUN, CUT&Tag | none: ENCODE has no released CUT&RUN or CUT&Tag experiments | use the `pipeline-cutandrun` skill for your own data |

## File Selection Priority

When multiple files exist for the same experiment, choose files in this priority order:

1. **preferred_default=True**: ENCODE curators mark recommended files. Always prefer these when available. Use `encode_list_files(experiment_accession="ENCSR...", preferred_default=True)` to find them.

2. **Peak file hierarchy** (depends on the assay):
   - TF ChIP-seq and ATAC-seq (IDR):
     - conservative IDR thresholded peaks — the IDR set from true biological replicates (the replicate pair with the most peaks)
     - optimal IDR thresholded peaks — whichever of the true-replicate IDR set and the pooled-pseudoreplicate IDR set has more peaks
     - IDR thresholded peaks — IDR-filtered peaks; ENCODE marks these preferred_default in most TF ChIP-seq experiments
   - Histone ChIP-seq (peak overlap, no IDR):
     - replicated peaks — pooled peaks found in both biological replicates (experiments with 2+ replicates only)
     - pseudoreplicated peaks — peaks found in both pseudoreplicates of the pooled data (or of the single replicate); exists for every experiment, and ENCODE4 processing usually marks it preferred_default
   - ATAC-seq releases both kinds; ENCODE marks the overlap sets (pseudoreplicated / replicated peaks) as preferred_default

3. **Signal track hierarchy** (ENCODE marks signal p-value as the preferred_default track for ChIP-seq and ATAC-seq; fold change over control is released alongside it):
   - fold change over control — normalized signal, best for comparing across experiments
   - signal p-value — statistical significance of enrichment
   - signal of unique reads — uniquely mapped read signal
   - signal of all reads — includes multi-mapped reads (noisier)

4. **Assembly preference**:
   - GRCh38 for human (current standard) — always use this
   - hg19 for human (legacy) — only if collaborators require it
   - mm10 for mouse (current standard)
   - Never mix assemblies within an analysis

5. **Replicate preference**:
   - Replicated files (combined replicates) over single-replicate files
   - Biological replicates over technical replicates
   - Isogenic replication over anisogenic

6. **Status preference**:
   - released — fully validated, use these
   - archived — older versions, avoid unless specifically needed
   - revoked — quality issues found, never use

## Storage Estimates

Plan disk space before downloading. Use `dry_run=True` to get exact sizes for your query.

| File Type | Typical Size per File | 10 Experiments | 50 Experiments |
|---|---|---|---|
| BED peaks (narrowPeak) | 1-10 MB | 10-100 MB | 50-500 MB |
| bigWig signal tracks | 200 MB - 2 GB | 2-20 GB | 10-100 GB |
| bigBed peaks | 1-20 MB | 10-200 MB | 50 MB - 1 GB |
| TSV quantifications | 5-50 MB | 50-500 MB | 250 MB - 2.5 GB |
| BAM alignments | 2-50 GB | 20-500 GB | 100 GB - 2.5 TB |
| FASTQ reads | 5-100 GB | 50 GB - 1 TB | 250 GB - 5 TB |
| HiC contact matrices | 500 MB - 5 GB | 5-50 GB | 25-250 GB |

**Rule of thumb**: Peak files and quantifications are small (MB). Signal tracks are medium (hundreds of MB). Alignments and raw reads are large (GB to tens of GB). Always preview with `dry_run=True` before committing to a large download.

## Walkthrough: Downloading a Complete ChIP-seq Dataset

This walkthrough shows the full process for downloading H3K27ac ChIP-seq data from human pancreas tissue.

### Step 1: Find the experiment

```
encode_search_experiments(
  assay_title="Histone ChIP-seq",
  target="H3K27ac",
  organ="pancreas",
  biosample_type="tissue",
  assembly="GRCh38"
)
  -> Returns experiments, e.g., ENCSR520BIM (body of pancreas, male adult, 37 years, 2 biological replicates)
```

### Step 2: List available files

```
encode_list_files(
  experiment_accession="ENCSR520BIM",
  assembly="GRCh38"
)
  -> Returns all files: FASTQs, BAMs, peaks, signals
  -> Note the file accessions for the files you need
```

### Step 3: Identify the right files

Filter to what you actually need — usually peaks + signal tracks:

```
encode_list_files(
  experiment_accession="ENCSR520BIM",
  assembly="GRCh38",
  preferred_default=True
)
  -> Returns ENCODE-recommended files only
  -> For histone experiments: pseudoreplicated or replicated peaks (bed + bigBed) plus a signal p-value bigWig
  -> ENCSR520BIM was processed twice, so this returns 6 files: replicated peaks
     (ENCFF292JKC bed, ENCFF302GRV bigBed) and signal p-value ENCFF535JCJ from the
     2016 ENCODE3 run, plus pseudoreplicated peaks (bed, bigBed) and signal p-value
     ENCFF629PRJ from the 2020 ENCODE4 run. Tell the runs apart by date_created and
     take peaks and signal from the same run.
```

Or be specific about output types:

```
encode_list_files(
  experiment_accession="ENCSR520BIM",
  output_type="replicated peaks",
  file_format="bed",
  assembly="GRCh38"
)
  -> Returns ENCFF292JKC (ENCODE3 run, preferred_default) and ENCFF412SNU (ENCODE4 run)
```

### Step 4: Download with MD5 verification

```
encode_download_files(
  file_accessions=["ENCFF292JKC", "ENCFF535JCJ"],
  download_dir="/Users/you/data/encode/h3k27ac_pancreas",
  organize_by="experiment",
  verify_md5=True
)
  -> Downloads files with integrity verification (the bigWig is about 1.1 GB)
  -> Creates: download_dir/ENCSR520BIM/ENCFF292JKC.bed.gz
              download_dir/ENCSR520BIM/ENCFF535JCJ.bigWig
```

### Step 5: Verify the download results

Check the returned JSON for:
- `summary.successful` — number of files downloaded
- `summary.failed` — should be 0
- `summary.total_size_human` — total bytes downloaded
- Each file's `md5_verified` — should be True for all files

If any file fails MD5 verification, re-download that specific file. Do not proceed with a corrupted file.

### Step 6: Log provenance

Track the experiment and log where the data came from:

```
encode_track_experiment(
  accession="ENCSR520BIM",
  notes="H3K27ac ChIP-seq, pancreas tissue, downloaded for enhancer analysis"
)
  -> Stores experiment metadata, publications, and pipeline info locally
```

If you create derived files later (e.g., filtered peaks), log them too:

```
encode_log_derived_file(
  file_path="/Users/you/data/encode/h3k27ac_pancreas/filtered_peaks.bed",
  source_accessions=["ENCSR520BIM", "ENCFF292JKC"],
  description="H3K27ac peaks filtered against ENCODE Blacklist v2",
  file_type="filtered_peaks",
  tool_used="bedtools intersect v2.31.0",
  parameters="bedtools intersect -v -a ENCFF292JKC.bed.gz -b hg38-blacklist.v2.bed"
)
```

## Walkthrough: Batch Download for Multi-Experiment Analysis

Use `encode_batch_download` when downloading data across multiple experiments, such as collecting all H3K4me3 peaks across many tissues.

### Step 1: Preview with dry run

Always start with `dry_run=True` to see what will be downloaded:

```
encode_batch_download(
  download_dir="/Users/you/data/encode/h3k4me3_multi_tissue",
  output_type="replicated peaks",
  file_format="bed",
  target="H3K4me3",
  assembly="GRCh38",
  assay_title="Histone ChIP-seq",
  biosample_type="tissue",
  organize_by="experiment",
  dry_run=True
)
  -> Preview: file count, total size, and each file's accession, size and target path
  -> replicated peaks leave out single-replicate experiments; use "pseudoreplicated peaks" to include them
```

### Step 2: Review and confirm

Present the dry run results to the user:
- Total file count and size
- Breakdown by experiment or tissue
- Any unexpected files (wrong assembly, archived status)
- Two files for the same experiment: ENCODE reprocessed many experiments, and both runs' files stay released (see Gotcha 9)

If the count is too large, narrow with additional filters (e.g., add `organ="pancreas"`).

### Step 3: Execute the download

```
encode_batch_download(
  download_dir="/Users/you/data/encode/h3k4me3_multi_tissue",
  output_type="replicated peaks",
  file_format="bed",
  target="H3K4me3",
  assembly="GRCh38",
  assay_title="Histone ChIP-seq",
  biosample_type="tissue",
  organize_by="experiment",
  dry_run=False
)
  -> Downloads the previewed files with MD5 verification
  -> Creates: download_dir/ENCSR.../ENCFF....bed.gz (up to two per experiment when it was processed twice)
```

### Step 4: Handle failed downloads

If some files fail:
- `encode_batch_download` has no `errors` array: look in `downloaded[]` for entries with `"success": false` and read their `error` string (`encode_download_files` does add a separate `errors` array, for accessions whose metadata could not be fetched at all)
- Network timeouts: retry the failed accessions with `encode_download_files`
- MD5 mismatches: re-download the specific files
- 403/404 errors: the file may be restricted or withdrawn from ENCODE

```
encode_download_files(
  file_accessions=["ENCFF_FAILED_1", "ENCFF_FAILED_2"],
  download_dir="/Users/you/data/encode/h3k4me3_multi_tissue",
  organize_by="experiment",
  verify_md5=True
)
```

### Organization strategies

Choose `organize_by` based on your analysis plan:

| Strategy | Directory Structure | Best For |
|---|---|---|
| `"experiment"` | `download_dir/ENCSR.../files` | Comparing files within experiments |
| `"format"` | `download_dir/bed/files`, `download_dir/bigWig/files` | Running format-specific pipelines |
| `"experiment_format"` | `download_dir/ENCSR.../bed/files` | Large multi-format downloads |
| `"flat"` | `download_dir/files` | Small downloads, quick access |

## Gotchas

1. **Assembly mismatch**: Always specify `assembly="GRCh38"` for human or `assembly="mm10"` for mouse. Omitting this in batch downloads can produce a mix of GRCh38 and hg19 files that cannot be compared. There is no automated liftover in the download tools — you must use the `liftover-coordinates` skill separately if you need to convert between assemblies.

2. **File status matters**: Only `status="released"` files are fully validated by ENCODE. Archived files may have been superseded by newer processing. Revoked files had quality issues discovered after release. Always check file status before using data in analysis.

3. **MD5 verification is not optional**: Corrupted files produce silent errors in downstream analysis — wrong peak counts, shifted signal tracks, truncated alignments. The few extra seconds for MD5 verification prevents hours of debugging. Keep `verify_md5=True`: the same check is what lets the tools skip files already on disk, so with `verify_md5=False` every file is downloaded again.

4. **Streaming for large files**: Both download tools stream every file to disk instead of loading it into memory. Each file is written to a temporary `<name>.<random>.part` file and moved over the target only after the MD5 check; a failed transfer or an MD5 mismatch deletes that temporary file and leaves the target as it was. Re-running the same command downloads it again while skipping files that already finished and pass the MD5 check.

5. **The 100-file safety limit**: `encode_batch_download` defaults to `limit=100` to prevent accidentally downloading thousands of files. If more files match, the reply has `has_more=true` and a `next_offset`; pass it as `offset` to fetch the next batch, or narrow your filters. You can raise `limit` (up to 1000) if you have confirmed the download is intentional.

6. **preferred_default may return nothing**: Not all experiments have files marked as `preferred_default=True`. If this filter returns empty results, fall back to filtering by specific `output_type` and `assembly` instead.

7. **Credential requirements**: Files with status "in progress" or "submitted" require ENCODE DCC credentials. `encode_batch_download` only searches released files, so fetch an unreleased file by passing its accession to `encode_download_files`. Use `encode_manage_credentials(action="check")` before attempting restricted downloads. Contact the ENCODE DCC for access to unreleased data.

8. **Duplicate files across experiments**: When downloading the same file type across many experiments, some control files (e.g., input ChIP-seq) may be shared between experiments. The download tools skip files already on disk whose MD5 matches (with `verify_md5=True`), so shared controls will not be downloaded twice.

9. **Two processing runs per experiment**: Many experiments were processed by the ENCODE3 pipeline and again by the ENCODE4 pipeline, and both runs' files stay released. A query by `output_type` can therefore return two peak files and two signal tracks for one experiment. ENCODE4 runs usually mark the pooled pseudoreplicated peaks as preferred_default, while ENCODE3 runs marked replicated peaks for replicated experiments. Compare `date_created` with `encode_list_files` and keep peaks and signal from the same run.

## Code Examples

### 1. Smart download: "Download H3K4me3 ChIP-seq peaks in GRCh38"

```
Step 1: Preview with dry run
  encode_batch_download(
    download_dir="/Users/you/data/encode",
    output_type="replicated peaks",
    file_format="bed",
    target="H3K4me3",
    assembly="GRCh38",
    assay_title="Histone ChIP-seq",
    dry_run=True
  )
  -> Shows: file count, total size (peak files are a few MB each), search_total and has_more
  -> Present file list to user for confirmation

Step 2: Confirm and download
  encode_batch_download(
    download_dir="/Users/you/data/encode",
    output_type="replicated peaks",
    file_format="bed",
    target="H3K4me3",
    assembly="GRCh38",
    assay_title="Histone ChIP-seq",
    dry_run=False
  )
  -> Downloads with MD5 verification, skips already-downloaded files
```

### 2. Batch download with preview: "Download all ATAC-seq bigWig signal tracks for pancreas"

```
Step 1: Dry run to see what's available
  encode_batch_download(
    download_dir="/Users/you/data/encode/atac_pancreas",
    file_format="bigWig",
    assay_title="ATAC-seq",
    organ="pancreas",
    assembly="GRCh38",
    organize_by="experiment",
    dry_run=True
  )
  -> Review: file count, total size and target paths
  -> Each experiment has several bigWigs (fold change over control and signal p-value); add output_type to keep one kind

Step 2: Download after user confirms
  (same call with dry_run=False)
```

### 3. Organized download: "Download files organized by experiment and format"

```
Step 1: Download specific files with organization
  encode_download_files(
    file_accessions=["ENCFF292JKC", "ENCFF535JCJ"],
    download_dir="/Users/you/data/encode",
    organize_by="experiment_format"
  )
  -> Creates: download_dir/ENCSR520BIM/bed/ENCFF292JKC.bed.gz
             download_dir/ENCSR520BIM/bigWig/ENCFF535JCJ.bigWig
```

### 4. ENCODE-recommended defaults: "Just get the recommended files for this experiment"

```
encode_batch_download(
  download_dir="/Users/you/data/encode/defaults",
  preferred_default=True,
  assembly="GRCh38",
  assay_title="Histone ChIP-seq",
  target="H3K27me3",
  organ="liver",
  organize_by="experiment",
  dry_run=True
)
  -> Returns only ENCODE-curated default files: pseudoreplicated or replicated peaks
     (bed + bigBed) and signal p-value bigWigs, from each run that processed the experiment
```

### 5. RNA-seq expression data: "Download gene quantification tables"

```
encode_batch_download(
  download_dir="/Users/you/data/encode/rnaseq_brain",
  output_type="gene quantifications",
  assay_title="total RNA-seq",
  organ="brain",
  assembly="GRCh38",
  organize_by="experiment",
  dry_run=True
)
  -> Preview: TSV files with TPM/FPKM values, typically 5-20MB each
```

## Integration

| This skill produces... | Feed into... | Purpose |
|---|---|---|
| Downloaded FASTQ files | **pipeline-chipseq**, **pipeline-atacseq**, **pipeline-rnaseq**, **pipeline-wgbs**, **pipeline-hic**, **pipeline-dnaseseq** | Raw data for pipeline processing (ENCODE has no CUT&RUN/CUT&Tag reads for **pipeline-cutandrun**) |
| Downloaded BED peak files | **peak-annotation** | Peak files for gene assignment |
| Downloaded bigWig signals | **visualization-workflow** | Signal tracks for genome browser |
| MD5-verified files | **data-provenance** | Verified file acquisition for audit trail |
| Downloaded BED files | **histone-aggregation** | Peak files for cross-experiment merge |
| Downloaded methylation files | **methylation-aggregation** | CpG methylation data for aggregation |
| File download metadata | **track-experiments** | Record which files were downloaded |
| Downloaded reference data | **bioinformatics-installer** | Reference genomes and annotations |

## Presenting Results

When presenting download results to the user:
- Show a download summary table: **filename** | **size** | **format** | **MD5 status** | **path**
- For `dry_run=True`, present what WOULD be downloaded with total size estimate and file count
- Report any failures separately with error messages
- After successful downloads, suggest next steps:
  - "Would you like to log these as tracked experiments?" (use `encode_track_experiment`)
  - "Would you like to log any derived files for provenance?" (use `encode_log_derived_file`)
- For large batch downloads, summarize by experiment and format rather than listing every file

## Key Literature

- **ENCODE Phase 3**: ENCODE Project Consortium 2020 (Nature, ~2,000 citations) DOI: 10.1038/s41586-020-2493-4 — Source catalog for all downloadable genomic data.
- **FAIR Principles**: Wilkinson et al. 2016 (Scientific Data, ~5,000 citations) DOI: 10.1038/sdata.2016.18 — Findable, Accessible, Interoperable, Reusable data principles that ENCODE's download infrastructure supports.
- **IDR Framework**: Li et al. 2011 (Annals of Applied Statistics) DOI: 10.1214/11-AOAS466 — Irreproducible Discovery Rate method used for TF ChIP-seq and ATAC-seq peak thresholding in ENCODE.
- **ENCODE Blacklist**: Amemiya et al. 2019 (Scientific Reports, ~1,400 citations) DOI: 10.1038/s41598-019-45839-z — Regions to exclude from downloaded peak files before analysis.

## Related Skills

| Skill | When to Use Instead/Additionally |
|-------|--------------------------------|
| `search-encode` | Finding experiments and files before downloading |
| `track-experiments` | Tracking downloaded experiments locally |
| `data-provenance` | Logging derived files created from downloaded data |
| `quality-assessment` | Evaluating experiment quality before downloading |
| `publication-trust` | Evaluating the provenance and trustworthiness of linked publications |
| `liftover-coordinates` | Converting between genome assemblies if you downloaded hg19 data |
| `batch-analysis` | Running analyses across multiple downloaded experiments |

## For the request: "$ARGUMENTS"
