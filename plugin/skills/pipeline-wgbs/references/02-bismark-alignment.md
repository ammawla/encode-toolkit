# Bismark Alignment for WGBS

Bisulfite-converted reads require a specialized aligner that accounts for
C-to-T conversion. Bismark handles this by aligning to both C-to-T and G-to-A
converted genomes simultaneously.

## Genome Preparation (one-time prep, outside the workflow)

Build the bisulfite-converted genome index. The directory you prepare is what you pass as
`--genome_dir`, and it must still contain the genome `.fa`, because MethylDackel reads the
FASTA from the same directory later. The workflow stops unless the folder holds exactly one
`*.fa`: `bismark_genome_preparation` also accepts one FASTA per chromosome, but MethylDackel
takes a single FASTA and would silently skip the contigs of the others. For a folder like
that, or one with a spike-in `.fa` next to the genome, pass the whole-genome FASTA with
`--genome_fasta`. The workflow builds the `.fai` index itself (`samtools faidx`, in the
task directory), so the folder can be read-only.

```bash
bismark_genome_preparation \
    --bowtie2 \
    --parallel 4 \
    --verbose \
    /ref/genome/
```

This creates two converted genomes:
- C-to-T converted (for original top strand and complementary to bottom)
- G-to-A converted (for original bottom strand and complementary to top)

Requires approximately 12 GB disk space for human genome.

## Bismark Alignment

This is what the workflow runs, in the task directory:

```bash
mkdir -p tmp
bismark \
    --genome /ref/genome/ \
    --bowtie2 \
    --parallel 4 \
    --score_min L,0,-0.2 \
    --maxins 1000 \
    --temp_dir $PWD/tmp \
    -1 sample_R1_val_1.fq.gz \
    -2 sample_R2_val_2.fq.gz
```

Of the two outputs, only the `*_PE_report.txt` is published (to
`bismark/alignments/`). The raw unsorted BAM stays in the work directory; what reaches
`bismark/alignments/<sample>.sorted.bam` is the deduplicated, coordinate-sorted BAM from
the later step.

### Key Parameters

| Parameter | Value | Reason |
|-----------|-------|--------|
| `--parallel 4` | 4 instances | Each instance already uses several cores (Bismark itself, 2 or 4 Bowtie2 threads, samtools, gzip, per the Bismark help), so the 8 CPUs the task requests are shared; compute and memory grow linearly with `--parallel` |
| `--score_min L,0,-0.2` | Linear penalty | Bismark's default for end-to-end alignment, written out; allows about one mismatch per 30 bp |
| `--maxins 1000` | 1000 bp | Maximum insert size for paired reads |

Only concordant pairs are reported: for every paired-end run Bismark passes `--no-mixed` and
`--no-discordant` to Bowtie2 itself. They are Bowtie2 options, not Bismark ones; given to
Bismark as `--no_mixed`/`--no_discordant`, Bismark 0.24.2 stops with "Unknown option".

### Memory Requirements

Bismark parallel mode runs several Bowtie2 instances, each holding its own copy of a
converted genome index. `nextflow.config` allocates 48 GB to `BISMARK_ALIGN` with
`--parallel 4` on a human genome, and multiplies it by the attempt number on a retry,
capped by `--max_memory` (64 GB by default, so a retry gets 64 GB). Budget for the 48 GB
figure rather than a per-instance estimate.

## Alternative: bwa-meth

bwa-meth is not part of the bundled workflow or container image. The commands below are for
running it by hand when Bismark is too slow or memory-hungry for your genome.

bwa-meth is faster than Bismark for large genomes and uses less memory:

```bash
# Index genome (one-time)
bwameth.py index /ref/genome/genome.fa

# Align
bwameth.py \
    --threads 8 \
    --reference /ref/genome/genome.fa \
    sample_R1_val_1.fq.gz \
    sample_R2_val_2.fq.gz \
    | samtools sort -@ 4 -o sample_bwameth.bam

samtools index sample_bwameth.bam
```

### Bismark vs bwa-meth Comparison

| Feature | Bismark | bwa-meth |
|---------|---------|----------|
| Speed | Slower (~2x) | Faster |
| RAM | 48 GB allocated (parallel) | ~16 GB |
| Accuracy | Gold standard | Comparable |
| This workflow | The only aligner it runs | Not available; manual only |
| Methylation calling | Built-in | Requires MethylDackel |

Recommendation: Use Bismark, the aligner this workflow runs (ENCODE3's dna-me-pipeline also used Bismark; ENCODE4 uses gemBS, so neither aligner reproduces ENCODE's current files). Use bwa-meth outside this workflow
when processing many samples and speed is critical.

## Lambda/pUC19 Spike-in Alignment (not run by this workflow)

If spike-in DNA was used, align to the spike-in genome by hand to measure the conversion
rate. The workflow does not do this and reports no conversion rate:

```bash
bismark \
    --genome /ref/lambda/ \
    --bowtie2 \
    -1 sample_R1_val_1.fq.gz \
    -2 sample_R2_val_2.fq.gz \
    --output_dir lambda_out/ \
    --unmapped
```

The inputs are the Trim Galore outputs (`*_val_1.fq.gz`, `*_val_2.fq.gz`). Bismark names the
BAM after read 1, so this writes `lambda_out/sample_R1_val_1_bismark_bt2_pe.bam`;
`05-qc-metrics.md` sorts it and computes the conversion rate from it.

The lambda genome is fully unmethylated, so any detected methylation represents
incomplete bisulfite conversion. Expect conversion rate ≥98%.

## Alignment QC Checks

After alignment, verify in the Bismark report (`bismark/alignments/*_PE_report.txt`,
also parsed into the MultiQC report):
- **Mapping efficiency**: >70% for WGBS (lower than standard WGS due to conversion)
- **Unique alignments**: Should dominate over multimappers
- **C methylated in CpG context**: Typically 70-85% for mammalian somatic tissue
- **C methylated in CHG context**: Should be <1% in somatic tissue (>5% in plants/ESCs)
- **C methylated in CHH context**: Should be <1% in somatic tissue
