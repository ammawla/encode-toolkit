# Pipeline WGBS -- From FASTQ to Methylation Calls

> **Category:** Pipeline Execution | **Tools Used:** `encode_search_experiments`, `encode_list_files`, `encode_download_files`, `encode_log_derived_file`

## What This Skill Does

Runs the ENCODE Toolkit WGBS pipeline, an independent Nextflow workflow, from raw paired-end FASTQ files to per-CpG methylation calls in the ENCODE bedMethyl layout. The workflow runs FastQC, Trim Galore (bisulfite-aware trimming), Bismark with Bowtie2 (alignment), `deduplicate_bismark` (deduplication), samtools (sort and index) and MethylDackel (M-bias and extraction). Outputs are strand-merged per-CpG methylation percentages with read coverage, ready for DMR analysis or aggregation. It is not ENCODE's own pipeline: ENCODE4 processes WGBS with gemBS, so the calls will not match ENCODE's processed files exactly.

## When to Use This

- You have paired-end WGBS FASTQ files (from ENCODE or your own lab) and need per-CpG methylation calls.
- You want processing to ENCODE's standards with auditable provenance for every step.
- You need to check bisulfite conversion (lambda spike-in or the CHH proxy, done outside the workflow) before trusting the data.

## Example Session

### Scientist's Request

> "Run the ENCODE Toolkit WGBS pipeline on two human pancreas samples I downloaded. Check bisulfite conversion quality and make sure coverage is sufficient for DMR calling."

### Step 1: Find and Download FASTQ Files

```
encode_search_experiments(
    assay_title="WGBS", organ="pancreas",
    biosample_type="tissue", organism="Homo sapiens", limit=10
)
```

Four released experiments are found. Two are paired-end, which is what this workflow takes: ENCSR344YUA (body of pancreas, male, 54 years) and ENCSR996BJT (body of pancreas, male, 37 years). The other two, ENCSR781LIC and ENCSR405XVT, are single-end. List the FASTQs of each paired-end experiment:

```
encode_list_files(experiment_accession="ENCSR344YUA", file_format="fastq")
```

Fields abridged:

```json
{
  "files": [
    {"accession": "ENCFF825LGU", "file_format": "fastq", "output_type": "reads", "file_size_human": "77.8 GB", "biological_replicates": [1], "status": "released"},
    {"accession": "ENCFF306NRI", "file_format": "fastq", "output_type": "reads", "file_size_human": "76.5 GB", "biological_replicates": [1], "status": "released"}
  ],
  "total": 2,
  "has_more": false,
  "next_offset": null
}
```

ENCSR996BJT has two more (ENCFF654DWV and ENCFF230TGB). Download all four:

```
encode_download_files(
    file_accessions=["ENCFF306NRI", "ENCFF825LGU", "ENCFF654DWV", "ENCFF230TGB"],
    download_dir="/data/pancreas_wgbs"
)
```

ENCODE names every FASTQ after its accession, with no `_R1`/`_R2`, so link each pair to `<sample>_R1.fastq.gz` / `<sample>_R2.fastq.gz` before the run. Which mate a file is comes from its record on encodeproject.org (`paired_end`, `paired_with`), which the MCP file tools do not return:

```bash
cd /data/pancreas_wgbs
ln -s ENCFF306NRI.fastq.gz donor1_R1.fastq.gz   # ENCSR344YUA, paired_end 1
ln -s ENCFF825LGU.fastq.gz donor1_R2.fastq.gz
ln -s ENCFF654DWV.fastq.gz donor2_R1.fastq.gz   # ENCSR996BJT, paired_end 1
ln -s ENCFF230TGB.fastq.gz donor2_R2.fastq.gz
```

### Step 2: Execute the Pipeline

```bash
nextflow run skills/pipeline-wgbs/scripts/main.nf \
    -profile local \
    --reads '/data/pancreas_wgbs/*_R{1,2}.fastq.gz' \
    --genome_dir '/ref/bismark_index' \
    --min_coverage 5 \
    --outdir results/ \
    -resume
```

`--genome_dir` is the folder made by `bismark_genome_preparation`, and it must hold exactly one `*.fa`, the genome MethylDackel reads; the workflow stops if it holds none or several. If the genome was prepared from one FASTA per chromosome, or a spike-in `.fa` sits next to it, pass the whole-genome FASTA with `--genome_fasta`. The workflow indexes the FASTA itself, so the folder can be read-only. It has no bisulfite conversion-rate stage: it does not align to lambda, so conversion QC is a separate, manual check (next step).

### Step 3: Check Bisulfite Conversion (Manual; Lambda Spike-in)

This is not computed by the workflow. If the library carries a lambda spike-in, align the trimmed reads to a Bismark index of the lambda genome yourself and extract methylation there: since lambda DNA is unmethylated, all methylation calls on lambda represent conversion failures. The values below are illustrative.

| Sample | Lambda CpG Methylation | Conversion Rate | Status |
|--------|----------------------|-----------------|--------|
| Pancreas Donor 1 | 0.3% | 99.7% | Pass |
| Pancreas Donor 2 | 1.4% | 98.6% | Warning |

Donor 1 passes at 99.7% (pass is >=99%). Donor 2 at 98.6% is in this skill's 98-99% warning band (it still meets ENCODE's 98% floor): at 1.4% unconverted cytosines, up to ~390,000 of the ~28 million CpGs (1.4%) can read as methylated, all of them among the truly unmethylated sites. Flag it, and leave it out of quantitative DMR calls unless it is re-prepared. Below 98% a library fails.

If no lambda spike-in is available, use CHH methylation as a proxy: the Bismark alignment report in `bismark/alignments/` gives "C methylated in CHH context", and the same number can be recomputed from the unfiltered `bismark/methylation/<sample>_CHH.bedGraph`. Somatic tissues should show CHH below 1%. Values above that indicate conversion problems (exception: neurons and ESCs have genuine non-CpG methylation at 2--5%).

### Step 4: Evaluate CpG Coverage for DMR Calling

DMR analysis requires reliable per-CpG estimates, which demands sufficient read depth. The coverage figures come from `coverage/<sample>.coverage_stats.txt`, the mapping rate from the Bismark report in `bismark/alignments/`, and the duplication rate from `bismark/dedup_reports/`. The values below are illustrative.

| Metric | Donor 1 | Pass threshold |
|--------|---------|-----------------|
| Mean coverage of covered CpGs | 18.4x | >10x |
| Covered CpGs at >=5x | 89.2% | >80% |
| Covered CpGs at >=10x | 74.6% | reported; no fixed band |
| Mapping rate | 76.1% | >70% |
| Duplication rate | 22.3% | <30% |

Donor 1 passes every threshold in this table, which are the skill's working bands. The coverage percentages are of CpGs that received at least one read, not of all CpGs in the genome. The 18.4x mean coverage clears the 10x this skill uses as the floor for quantitative DMR analysis (ENCODE computes its replicate-correlation standard on CpGs with at least 10x), but it is below the 30x per replicate that ENCODE's WGBS standards ask for, so say so when the data are compared with ENCODE's. Below 10x, beta values are too noisy for detecting small methylation differences.

### Step 5: Review M-bias and Re-extract if Needed

MethylDackel writes M-bias plots showing methylation by read position (`bismark/mbias/`, with the suggested bounds in `<sample>_mbias_report.txt`). End-repair artifacts inflate methylation at the 5' end of read 2; the trimming step already removes its first 10 bases (`--clip_R2 10`), and extraction excludes no further positions. If the plots still show a spike there, re-run the extraction by hand on the published BAM:

```bash
MethylDackel extract --mergeContext --nOT 0,0,0,10 --nOB 0,0,10,0 \
    --opref donor1_mbias_trimmed \
    /ref/bismark_index/genome.fa results/bismark/alignments/donor1.sorted.bam
```

`--nOT` and `--nOB` take four numbers: bases to ignore at the left and right of read 1's alignment, then at the left and right of read 2's alignment, in reference coordinates. On the original top strand read 2 aligns in reverse, so its 5' end is the fourth slot (`--nOT 0,0,0,10`); on the original bottom strand it aligns forward, so it is the third (`--nOB 0,0,10,0`). MethylDackel 0.6.1 can reject a bounds string that contains a 0 (seen on a macOS build): it prints "Invalid bounds string" to stderr, ignores the option and still exits 0. Check stderr for that message and confirm that the new bedGraph differs from the published one.

### Step 6: Log Provenance
```
encode_log_derived_file(
    file_path="results/bismark/methylation/donor1.CpG.bedMethyl.gz",
    source_accessions=["ENCSR344YUA", "ENCFF306NRI", "ENCFF825LGU"],
    description="CpG methylation calls, bisulfite conversion 99.7%, mean 18.4x coverage",
    file_type="bedMethyl",
    tool_used="Bismark 0.24.2 + MethylDackel 0.6.1",
    parameters="--merge_context true, --min_coverage 5; lambda conversion 99.7% from a separate alignment"
)
```

## Key Pitfalls

- **Never skip conversion QC.** A library at 98% conversion can turn up to ~560,000 of the ~28 million human CpGs into false methylation calls (2% of them; in practice only the unmethylated ones are affected). Always use lambda spike-in or CHH proxy.
- **Do not mix RRBS and WGBS.** RRBS covers ~10% of CpGs near MspI sites. This workflow is not set up for RRBS: `--skip_dedup true` skips deduplication, but the trimming is hardcoded for WGBS, so run RRBS trimming and alignment by hand (`references/01-qc-trimming.md`).
- **Paired-end only.** The workflow takes read pairs; single-end WGBS experiments such as ENCSR781LIC need a different route.
- **Always merge CpG strands.** Forward and reverse reads at a CpG dinucleotide measure the same site. Keep the workflow's default `--merge_context true` (MethylDackel `--mergeContext`) to avoid double-counting and halving apparent coverage.
- **Coverage thresholds depend on the question.** 5x is adequate for binary calls (methylated vs. unmethylated). 10x is the minimum for quantitative DMR detection. 30x is needed for allele-specific methylation.

## Related Skills

- **methylation-aggregation** -- Combine bedMethyl outputs across donors into tissue-level maps.
- **quality-assessment** -- Evaluate pipeline outputs against ENCODE audit standards.
- **pipeline-guide** -- Parent skill for compute resource planning and cloud deployment.
- **data-provenance** -- Full lineage tracking from FASTQ accessions to final bedMethyl.
- **epigenome-profiling** -- Layer methylation with histone marks and accessibility for chromatin state classification.

---

*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
