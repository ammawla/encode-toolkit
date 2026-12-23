# Downloading ENCODE Files

> Selecting the right files, downloading with integrity verification, and batch retrieval for pancreas H3K27ac ChIP-seq.

**Skill:** `download-encode` | **Tools:** `encode_list_files`, `encode_download_files`, `encode_batch_download`

---

## Scenario

You found experiment **ENCSR520BIM** -- H3K27ac Histone ChIP-seq on human body of pancreas tissue (male adult, 37 years, 2 biological replicates), GRCh38. You need the processed peak files for enhancer analysis, not the raw FASTQs or BAM alignments.

## Step 1: List the Recommended Files for the Experiment

**You ask Claude:** "Which files does ENCODE recommend for ENCSR520BIM?"

**Claude calls:** `encode_list_files(experiment_accession="ENCSR520BIM", assembly="GRCh38", preferred_default=True)`

```json
{"files": [
  {"accession": "ENCFF287BIL", "file_format": "bigBed", "file_type": "bigBed narrowPeak",
   "output_type": "pseudoreplicated peaks", "file_size_human": "3.7 MB", "assembly": "GRCh38",
   "biological_replicates": [1, 2], "preferred_default": true, "date_created": "2020-12-11T19:39:42.588114+00:00"},
  {"accession": "ENCFF731GWD", "file_format": "bed", "file_type": "bed narrowPeak",
   "output_type": "pseudoreplicated peaks", "file_size_human": "1.9 MB", "assembly": "GRCh38",
   "biological_replicates": [1, 2], "preferred_default": true, "date_created": "2020-12-11T19:39:25.677827+00:00"},
  {"accession": "ENCFF629PRJ", "file_format": "bigWig", "file_type": "bigWig",
   "output_type": "signal p-value", "file_size_human": "1.1 GB", "assembly": "GRCh38",
   "biological_replicates": [1, 2], "preferred_default": true, "date_created": "2020-12-11T19:39:15.844734+00:00"},
  {"accession": "ENCFF302GRV", "file_format": "bigBed", "file_type": "bigBed narrowPeak",
   "output_type": "replicated peaks", "file_size_human": "3.9 MB", "assembly": "GRCh38",
   "biological_replicates": [1, 2], "preferred_default": true, "date_created": "2016-10-30T22:11:53.069075+00:00"},
  {"accession": "ENCFF292JKC", "file_format": "bed", "file_type": "bed narrowPeak",
   "output_type": "replicated peaks", "file_size_human": "2.0 MB", "assembly": "GRCh38",
   "biological_replicates": [1, 2], "preferred_default": true, "date_created": "2016-10-30T22:11:48.235627+00:00"},
  {"accession": "ENCFF535JCJ", "file_format": "bigWig", "file_type": "bigWig",
   "output_type": "signal p-value", "file_size_human": "1.1 GB", "assembly": "GRCh38",
   "biological_replicates": [1, 2], "preferred_default": true, "date_created": "2016-10-30T22:08:50.214409+00:00"}],
 "total": 6, "has_more": false, "next_offset": null}
```

Each file record also carries `file_size` (bytes), `output_category`, `technical_replicates`, `status`, `download_url`, `s3_uri`, `md5sum` and the experiment fields; they are left out above.

**What matters:** Six files are `preferred_default: true` because ENCODE processed this experiment twice and both runs stay released: the 2016 ENCODE3 run (replicated peaks ENCFF292JKC and ENCFF302GRV, signal p-value ENCFF535JCJ) and the 2020 ENCODE4 run (pseudoreplicated peaks ENCFF731GWD and ENCFF287BIL, signal p-value ENCFF629PRJ). Tell the runs apart by `date_created` and take peaks and signal from the same run. The histone pipeline does not run IDR, so there are no IDR thresholded peaks here: the peak files are replicated peaks (found in both biological replicates) and pseudoreplicated peaks. Without `preferred_default`, the experiment lists 38 GRCh38 files, including the FASTQs and BAMs you only need to re-align from scratch.

## Step 2: Download Peaks and Signal Track

**You ask Claude:** "Download the ENCODE3 replicated peaks and signal p-value bigWig to /Users/you/data/encode/pancreas"

**Claude calls:**
```python
encode_download_files(
    file_accessions=["ENCFF292JKC", "ENCFF535JCJ"],
    download_dir="/Users/you/data/encode/pancreas",
    organize_by="experiment"
)
```

```json
{"downloaded": [
  {"accession": "ENCFF292JKC", "file_path": "/Users/you/data/encode/pancreas/ENCSR520BIM/ENCFF292JKC.bed.gz",
   "file_size": 2060458, "file_size_human": "2.0 MB", "success": true, "error": "", "md5_verified": true},
  {"accession": "ENCFF535JCJ", "file_path": "/Users/you/data/encode/pancreas/ENCSR520BIM/ENCFF535JCJ.bigWig",
   "file_size": 1143271748, "file_size_human": "1.1 GB", "success": true, "error": "", "md5_verified": true}],
 "errors": [],
 "summary": {"total_requested": 2, "successful": 2, "failed": 0,
   "total_size": 1145332206, "total_size_human": "1.1 GB"}}
```

**What matters:** MD5 verification is on by default -- both checksums matched ENCODE's, so neither file is corrupted. The `organize_by="experiment"` option nests files under the experiment accession, keeping your directory clean across multiple experiments. `~` in `download_dir` is expanded, and a relative path starts at your project folder when Claude Code sets `CLAUDE_PROJECT_DIR` (otherwise at the server's working directory). The signal p-value bigWig is the track ENCODE marks as preferred_default; the same run also releases a fold change over control bigWig if you prefer that for heatmaps.

## Step 3: Batch Download with Dry Run Preview

Now you want the H3K27ac replicated peaks of every pancreas tissue experiment in one step.

**You ask Claude:** "Download all H3K27ac replicated peaks for pancreas tissue, GRCh38"

**Claude calls (preview first):**
```python
encode_batch_download(
    download_dir="/Users/you/data/encode/pancreas",
    output_type="replicated peaks",
    file_format="bed",
    target="H3K27ac",
    organ="pancreas",
    biosample_type="tissue",
    assembly="GRCh38",
    assay_title="Histone ChIP-seq",
    organize_by="experiment",
    dry_run=True
)
```

```json
{"file_count": 3, "total_size": 5147086, "total_size_human": "4.9 MB",
 "files": [
  {"accession": "ENCFF906FPM", "file_format": "bed", "output_type": "replicated peaks",
   "file_size": 1260136, "file_size_human": "1.2 MB",
   "target_path": "/Users/you/data/encode/pancreas/ENCSR029SIG/ENCFF906FPM.bed.gz", "already_exists": false},
  {"accession": "ENCFF412SNU", "file_format": "bed", "output_type": "replicated peaks",
   "file_size": 1826492, "file_size_human": "1.7 MB",
   "target_path": "/Users/you/data/encode/pancreas/ENCSR520BIM/ENCFF412SNU.bed.gz", "already_exists": false},
  {"accession": "ENCFF292JKC", "file_format": "bed", "output_type": "replicated peaks",
   "file_size": 2060458, "file_size_human": "2.0 MB",
   "target_path": "/Users/you/data/encode/pancreas/ENCSR520BIM/ENCFF292JKC.bed.gz", "already_exists": true}],
 "message": "Found 3 files (4.9 MB). Set dry_run=False to download.",
 "search_total": 3, "has_more": false, "next_offset": null}
```

**What matters:** 12 released H3K27ac experiments match pancreas tissue, but only 2 of them (ENCSR029SIG and ENCSR520BIM) have two biological replicates, so only they have replicated peaks. To cover all 12, ask for `output_type="pseudoreplicated peaks"` instead. ENCSR520BIM appears twice because both processing runs released replicated peaks (ENCFF412SNU is the 2020 ENCODE4 file). ENCFF292JKC is already on disk from Step 2.

**You confirm:** "Looks good, download them"

**Claude calls:** Same parameters with `dry_run=False`

```json
{"downloaded": [
  {"accession": "ENCFF906FPM", "file_path": "/Users/you/data/encode/pancreas/ENCSR029SIG/ENCFF906FPM.bed.gz",
   "file_size": 1260136, "file_size_human": "1.2 MB", "success": true, "error": "", "md5_verified": true},
  {"accession": "ENCFF412SNU", "file_path": "/Users/you/data/encode/pancreas/ENCSR520BIM/ENCFF412SNU.bed.gz",
   "file_size": 1826492, "file_size_human": "1.7 MB", "success": true, "error": "", "md5_verified": true},
  {"accession": "ENCFF292JKC", "file_path": "/Users/you/data/encode/pancreas/ENCSR520BIM/ENCFF292JKC.bed.gz",
   "file_size": 2060458, "file_size_human": "2.0 MB", "success": true, "error": "", "md5_verified": true}],
 "summary": {"total_found": 3, "total_downloaded": 3, "successful": 3, "failed": 0,
   "total_size": 5147086, "total_size_human": "4.9 MB"},
 "has_more": false, "next_offset": null}
```

**What matters:** The dry run showed exactly what would happen before any bytes were transferred. ENCFF292JKC was not downloaded again: its MD5 matched ENCODE's checksum, so it is reported as a success without a transfer (there is no separate "skipped" count). Always specify `assembly="GRCh38"` in batch downloads to avoid mixing genome builds.

## File Selection Quick Reference

| You need | Filter by | Typical size |
|----------|-----------|-------------|
| Histone ChIP-seq peaks | `output_type="pseudoreplicated peaks"` or `"replicated peaks"` | 0.5-5 MB |
| TF ChIP-seq or ATAC-seq peaks | `output_type="IDR thresholded peaks"` | 0.5-5 MB |
| Browser signal tracks | `file_format="bigWig"`, `output_type="signal p-value"` or `"fold change over control"` | 0.5-2 GB |
| Gene expression tables | `output_type="gene quantifications"` | 5-50 MB |
| Re-alignment from raw | `file_format="fastq"` | 1-20 GB per file |
| ENCODE recommendations | `preferred_default=True` | varies |

## Pitfalls

- **BAM files are large.** A single ChIP-seq BAM can be 5-50 GB. Never batch download BAMs without checking total size via dry run first.
- **Always specify assembly.** Without `assembly="GRCh38"`, a batch download may pull files from both hg19 and GRCh38, breaking downstream analysis.
- **Two processing runs.** Many experiments have released files from both an ENCODE3 and an ENCODE4 run; keep peaks and signal from the same run.
- **MD5 failures mean re-download.** Each file is written to a temporary `<name>.<random>.part` file and replaces the target only after its MD5 matches; if verification fails, that temporary file is deleted. Re-download rather than disabling verification.

---

*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
