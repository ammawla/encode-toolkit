# Pipeline: ChIP-seq -- ENCODE-Standard Processing from FASTQ to Peaks

> **Category:** Pipeline Execution | **Tools Used:** `encode_get_experiment`, `encode_list_files`, `encode_download_files`, `encode_log_derived_file`

## What This Skill Does

Runs the ENCODE Toolkit ChIP-seq pipeline, an independent Nextflow DSL2 workflow that follows ENCODE standards: FASTQ quality control, BWA-MEM alignment, filtering and deduplication, MACS2 peak calling, an IDR comparison for every pair of replicates, FRiP calculation, and signal track generation. Outputs narrowPeak or broadPeak files, fold-change and p-value bigWig tracks, and a MultiQC report.

## When to Use This

- You have raw ChIP-seq FASTQs and need peak calls and signal tracks processed to ENCODE's ChIP-seq standards.
- You want to process your own data and ENCODE reference data the same way, then compare them. The workflow follows ENCODE's standards; it is not the ENCODE DCC's own pipeline, so reprocessed ENCODE data will not match the portal's files exactly.

## Example Session

A scientist reprocesses ENCODE's H3K4me3 ChIP-seq of GM12878 (ENCSR000AKA: two biological replicates, single-end 36 bp) with its matched input control (ENCSR000AKJ), to compare it with their own H3K4me3 data run through the same workflow.

### Step 1: Download FASTQs from ENCODE

```
encode_get_experiment(accession="ENCSR000AKA")
```

The response lists `"possible_controls": ["ENCSR000AKJ"]`, the matched input. List the released FASTQs of each experiment:

```
encode_list_files(
    experiment_accession="ENCSR000AKA",
    file_format="fastq", status="released"
)
```

```json
{
  "files": [
    {"accession": "ENCFF000AUB", "file_format": "fastq", "output_type": "reads", "biological_replicates": [1], "file_size_human": "1.8 GB"},
    {"accession": "ENCFF000ASR", "file_format": "fastq", "output_type": "reads", "biological_replicates": [2], "file_size_human": "3.4 GB"}
  ],
  "total": 2,
  "has_more": false,
  "next_offset": null
}
```

The same call on ENCSR000AKJ returns the input FASTQs ENCFF000ARK (replicate 1) and ENCFF000ARO (replicate 2). Without `status="released"`, ENCSR000AKA also lists an archived FASTQ.

```
encode_download_files(
    file_accessions=["ENCFF000AUB", "ENCFF000ASR", "ENCFF000ARK", "ENCFF000ARO"],
    download_dir="/data/chipseq/fastq", organize_by="flat"
)
```

Four FASTQ files downloaded, all MD5-verified: one per ChIP replicate and one per input replicate.

ENCODE names every FASTQ after its accession (`ENCFF000AUB.fastq.gz`), so a glob cannot tell ChIP from input. These files are single-end (each file's page on encodeproject.org shows `run_type` and `read_length`; no `encode_*` tool reports them), so each file is one sample. Link them under `chip_` and `input_` prefixes:

```bash
cd /data/chipseq/fastq
ln -s ENCFF000AUB.fastq.gz chip_rep1.fq.gz
ln -s ENCFF000ASR.fastq.gz chip_rep2.fq.gz
ln -s ENCFF000ARK.fastq.gz input_rep1.fq.gz
ln -s ENCFF000ARO.fastq.gz input_rep2.fq.gz
```

The workflow stops at startup when a FASTQ file name occurs more than once across `--reads` and `--control`, because FastQC, Trim Galore and MultiQC name their outputs after the file; the `chip_`/`input_` prefixes keep every name distinct and keep the two globs from matching the same files. For paired-end data, take each file's mate from its page (`paired_end` is 1 or 2, `paired_with` names the other accession) and link the mates as `chip_rep1_R1.fq.gz` / `chip_rep1_R2.fq.gz`.

### Step 2: Build the Container Image

The default image is not published to any registry, so build it once:

```bash
docker build -t encode-toolkit/pipeline-chipseq:1.0.0 skills/pipeline-chipseq/scripts/
```

The `nextflow.config` ships with four profiles (local, slurm, gcp, aws). Process resources are the same in every profile: 8 CPUs / 32 GB for BWA-MEM, 4 CPUs / 16 GB for deduplication, 2 CPUs / 8 GB for MACS2 peak calling and for the signal tracks, 1 CPU / 4 GB for MultiQC, and a 4-CPU / 16 GB default for everything else. On a machine with less than 32 GB of memory, pass a lower `--max_memory` (default `64.GB`): it caps every task, and the alignment task's `samtools sort` buffer shrinks with it while 16 GB stay reserved for `bwa mem`.

### Step 3: Run the Pipeline

```bash
nextflow run skills/pipeline-chipseq/scripts/main.nf \
  -profile local \
  --reads '/data/chipseq/fastq/chip_*.fq.gz' \
  --control '/data/chipseq/fastq/input_*.fq.gz' \
  --single_end \
  --genome GRCh38 \
  --peak_type narrow \
  --bwa_index /data/reference/GRCh38_index \
  --chrom_sizes /data/reference/GRCh38.chrom.sizes \
  --outdir /data/chipseq/results
```

H3K4me3 is a narrow active mark, so `--peak_type narrow` invokes `macs2 callpeak --call-summits` at q-value 0.05; with `--single_end`, MACS2 reads the BAM as single-end and extends every read to 200 bp. IDR does not use those q < 0.05 peaks: each sample gets a second, relaxed MACS2 call (`-p 0.01`, top 500,000 peaks by p-value) as IDR input. For broad marks (H3K27me3, H3K36me3, H3K9me3), use `--peak_type broad`, which adds `--broad --broad-cutoff 0.1` and skips IDR and the relaxed call. `--chrom_sizes` is required (`bedGraphToBigWig` needs it) and the BWA index directory must already hold `GRCh38.fa` plus its index files -- the workflow builds neither. Only the ENCODE blacklist v2 is downloaded on first run, when `--blacklist` is omitted; a `--blacklist` file that does not exist stops the run at startup.

### Step 4: Interpret QC Output

Open `results/qc/multiqc/multiqc_report.html`. Total reads are the counts ENCODE records for the two ChIP FASTQs; the other values are illustrative of a passing run, not measured on these files:

```
Metric                      Rep1       Rep2       Threshold          Verdict
----------------------------------------------------------------------------
Total reads                 49.1M      95.7M      --                 --
Usable fragments            35.9M      65.3M      >=20M (narrow)     PASS
Mapping rate                93.1%      92.4%      >80%               PASS
Duplication rate            12.6%      17.9%      <30%               PASS
FRiP                        0.214      0.187      >=0.01             PASS
MACS2 peaks (q<0.05)       38,904     41,377      --                 --
IDR peaks (0.05 threshold)  27,512     --         >20,000 is TF-only --
```

**FRiP** is written as a fraction to `results/qc/<sample>.frip_mqc.tsv`, one row per peak set, and MultiQC picks that table up; values far above 0.01 indicate strong enrichment. The mapping rate comes from `aligned/<sample>.flagstat.txt`, which describes every alignment before the MAPQ and duplicate filters. Sequencing depth is judged on usable fragments, read from `filtered/<sample>.final.flagstat.txt` after those filters: ENCODE asks for 20M per replicate for TF and narrow histone marks such as H3K4me3, and 45M for broad marks. Red flags: FRiP below 0.01 (weak enrichment or antibody failure) or a duplication rate above 30% (PCR bottleneck).

NRF/PBC1/PBC2 (ENCODE standards) and the NSC/RSC strand-correlation metrics (Landt et al. 2012) are not computed by this workflow -- phantompeakqualtools is not in the image. Compute NRF/PBC from the pre-deduplication `aligned/<sample>.bam` and NSC/RSC from `filtered/<sample>.final.bam` if you need them, and say so when reporting.

### Step 5: Key Output Files

Use IDR peaks as your reproducible peak set, and the fold-change bigWig for browser visualization. ENCODE's own histone pipeline does not use IDR (its histone peak sets are replicated or pseudoreplicated peaks), so compare this file with your own data run through the same workflow, not with ENCODE's H3K4me3 peak files.

```
results/peaks/idr/chip_rep1_vs_chip_rep2.idr_peaks.txt  # peaks reproducible at IDR 0.05
results/peaks/narrow/                                    # Per-replicate narrowPeak, summits, bedGraphs
results/signal/chip_rep1.fc.bw                           # Fold-change-over-control bigWig
results/signal/chip_rep1.pval.bw                         # Signal p-value bigWig
results/qc/chip_rep1.frip_mqc.tsv                        # FRiP per peak set
results/qc/multiqc/multiqc_report.html                   # Aggregated QC report
```

IDR writes one file per pair of replicates, so two replicates give one file and three would give three. The control libraries pass through `aligned/` and `filtered/` under a `CONTROL_` prefix, and through `fastqc/` and `trimmed/` under their own FASTQ file names (`input_rep1`, `input_rep2`); they are never peak-called.

### Step 6: Log Provenance

```
encode_log_derived_file(
    file_path="/data/chipseq/results/peaks/idr/chip_rep1_vs_chip_rep2.idr_peaks.txt",
    source_accessions=["ENCFF000AUB", "ENCFF000ASR", "ENCFF000ARK", "ENCFF000ARO"],
    description="IDR peaks from the ENCODE Toolkit ChIP-seq pipeline, 2 H3K4me3 GM12878 replicates (ENCSR000AKA) with the matched input (ENCSR000AKJ)",
    file_type="idr_peaks",
    tool_used="pipeline-chipseq 1.0.0 (BWA 0.7.18, MACS2 2.2.9.1, IDR 2.0.4.2)",
    parameters="--genome GRCh38 --peak_type narrow --single_end; macs2 qvalue=0.05; idr on relaxed calls (p=0.01, top 500,000), threshold=0.05"
)
```

The source accessions are the ENCODE FASTQs the run consumed, which is what the peaks were derived from.

## Cloud Cost Estimates

| Platform | Instance | Cost/Sample | Wall Time | Notes |
|----------|----------|-------------|-----------|-------|
| Local | 8 cores, 32 GB | $0 | 3-6 hours | Docker required |
| GCP | n1-standard-8 | ~$2-5 | 2-4 hours | Spot VMs enabled in the `gcp` profile |
| AWS | m5.2xlarge (spot) | ~$2-5 | 2-4 hours | Spot instances recommended |
| SLURM | 8 cores, 32 GB | Varies | 2-4 hours | Singularity image (`.sif`) required |

A 2-replicate experiment (~50M reads each, ~40 GB total) stays under $10 on preemptible/spot.

## Related Skills

- **pipeline-guide** (parent) -- Pipeline selection and resource planning.
- **quality-assessment** -- Deep-dive QC beyond the traffic-light summary.
- **histone-aggregation** -- Merge peaks across experiments after peak calling.

---
*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
