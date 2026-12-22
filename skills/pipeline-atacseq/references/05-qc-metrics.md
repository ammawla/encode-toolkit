# Stage 5: Signal Tracks and QC Report

Stage 5 of the workflow does three things: it builds one bigWig signal track per sample, it
computes FRiP, and it runs MultiQC over the logs collected in earlier stages. The sections
marked "manual step" below are **not run by the workflow**.

## Signal Track Generation (workflow)

The workflow runs `bamCoverage` once per sample, on the blacklist-filtered BAM
(`filtered/<sample>.final.bam`, all fragments), and publishes
`signal/<sample>.signal.bw`:

```bash
bamCoverage -b final.bam -o sample.signal.bw \
  --normalizeUsing RPKM --binSize 10 \
  --numberOfProcessors 4 --extendReads
```

There is no NFR-only signal track. If you want one, run the same command manually against
`filtered/nfr/<sample>.nfr.bam`:

```bash
bamCoverage -b results/filtered/nfr/sample.nfr.bam -o sample_nfr_signal.bw \
  --normalizeUsing RPKM --binSize 10 \
  --numberOfProcessors 8 --extendReads
```

## FRiP (workflow)

The workflow computes the fraction of reads in peaks for every sample and publishes
`qc/<sample>.frip_mqc.tsv`. The denominator is the blacklist-filtered BAM (all fragments),
and the peaks are the ones called on the nucleosome-free fragments:

```bash
TOTAL_READS=$(samtools view -c results/filtered/sample.final.bam)
READS_IN_PEAKS=$(bedtools intersect -u -a results/filtered/sample.final.bam \
  -b results/peaks/narrow/sample_peaks.narrowPeak | samtools view -c -)
awk -v a=$READS_IN_PEAKS -v b=$TOTAL_READS 'BEGIN{printf "%.4f\n", a/b}'
```

The division uses `awk`; no `bc` is involved. The published file carries a MultiQC header
and one row per peak file, so MultiQC renders it as the section "Fraction of reads in
peaks":

| Column | Meaning |
|--------|---------|
| `Peak set` | Name of the peak file the row was computed from |
| `FRiP` | `reads_in_peaks / total_reads`, printed to four decimals |
| `reads_in_peaks` | Alignments of the final BAM overlapping a peak (`bedtools intersect -u`) |
| `total_reads` | All alignments of the final BAM (`samtools view -c`) |

FRiP here is a fraction, not a percentage: the ATAC-seq expectation of >=0.3 is read
directly off the `FRiP` column. To score the nucleosome-free fragments alone instead, run
the same commands against `results/filtered/nfr/sample.nfr.bam`.

## MultiQC Aggregated Report (workflow)

```bash
multiqc --title "ENCODE Toolkit ATAC-seq pipeline" --filename multiqc_report -o . -f .
```

Published as `qc/multiqc/multiqc_report.html` with `qc/multiqc/multiqc_report_data/`. The workflow
feeds it exactly these inputs:

- FastQC reports for raw reads
- FastQC reports for trimmed reads (from `trim_galore --fastqc`)
- Trim Galore trimming reports
- The Bowtie2 alignment log
- `qc/<sample>.idxstats.txt`, read by MultiQC's samtools module, which plots mapped reads
  per contig (its normalised view shows the chrM share)
- Picard MarkDuplicates metrics
- `samtools flagstat` from the blacklist-filtered BAM
- `qc/<sample>.frip_mqc.tsv` from the FRiP step, shown as "Fraction of reads in peaks"

MACS2 output is not passed to MultiQC.

## Comprehensive QC Metrics Table

| Metric | Tool | Threshold | Computed by the workflow? |
|--------|------|-----------|---------------------------|
| Non-duplicate, non-mito aligned reads | `filtered/<sample>.final.flagstat.txt` | >=50M reads (25M fragments; ENCODE) | yes |
| Mapping rate | "overall alignment rate" in `aligned/<sample>.bowtie2.log` | >95% (>80% acceptable; ENCODE) | yes |
| Mitochondrial fraction | `qc/<sample>.idxstats.txt` | <20% | yes |
| Duplication rate | Picard | <30% | yes |
| IDR peaks | IDR | >70,000 (>50,000 acceptable; ENCODE) | yes (one file per replicate pair) |
| TSS enrichment | deeptools + TSS BED | >=5 | no |
| FRiP | bedtools + samtools (`qc/<sample>.frip_mqc.tsv`) | >=0.3 | yes |
| NFR fraction | fragment size distribution | >40% | no |
| NRF / PBC1 / PBC2 | pre-dedup BAM | NRF >0.9, PBC1 >0.9, PBC2 >3 (ENCODE) | no |

Neither flagstat file gives the mapping rate: `aligned/<sample>.flagstat.txt` counts reads
after the MAPQ >= 30 and proper-pair filter, and `filtered/<sample>.final.flagstat.txt`
after mitochondrial, duplicate and blacklist removal as well, so both report 100% mapped.
Raw read counts are in the FastQC reports and the Bowtie2 log.

## Manual step: TSS Enrichment Score

The most important ATAC-seq quality metric, and **not computed by this workflow**: there is
no TSS BED parameter and no `computeMatrix`/`plotProfile` step. deeptools 3.5.5 is in the
image, so this can be run against the published bigWig with a TSS BED you supply (for
example, a GENCODE TSS BED for your assembly):

```bash
computeMatrix reference-point -S results/signal/sample.signal.bw \
  -R tss.bed -a 2000 -b 2000 \
  --referencePoint TSS -o tss_matrix.gz

plotProfile -m tss_matrix.gz -o tss_enrichment.pdf \
  --perGroup --refPointLabel TSS

# TSS enrichment score = max(TSS signal) / mean(flanking signal)
```

| TSS Score | Quality | ENCODE Standard |
|-----------|---------|-----------------|
| >=7 | Excellent | Pass |
| 5-7 | Good | Pass (ENCODE minimum = 5 for GRCh38) |
| 3-5 | Marginal | Borderline |
| <3 | Poor | Fail |

## Manual step: Fragment Size Distribution

**Not computed or plotted by this workflow.** deeptools is in the image; Picard
`CollectInsertSizeMetrics` also needs R, which the image does not have, so prefer
`bamPEFragmentSize`:

```bash
bamPEFragmentSize -b results/filtered/sample.final.bam -o fragment_sizes.pdf \
  --maxFragmentLength 1000 --numberOfProcessors 4
```

Expected pattern: a sub-nucleosomal peak below ~150 bp (NFR, typically ~50-100 bp; the
workflow's `--nfr_max` cut is 150), then a periodic ladder at ~200 bp (mono-nucleosome),
~400 bp (di-nucleosome) and ~600 bp (tri-nucleosome).

## Manual step: ataqv (ATAC-seq QC)

Comprehensive ATAC-seq-specific QC tool from Parker Lab (Orchard et al. 2020). **ataqv is
not in the pipeline image, not in `atacseq-env.yml`, and is never invoked by the
workflow.** Install it separately, for example with `conda install -c bioconda ataqv`:

```bash
ataqv --peak-file results/peaks/narrow/sample_peaks.narrowPeak --tss-file tss.bed \
  --name sample_name --metrics-file sample.ataqv.json \
  human results/filtered/sample.final.bam

# Generate HTML report
mkarv my_ataqv_report/ sample.ataqv.json
```

ataqv reports TSS enrichment, fragment length distribution, peak metrics,
mitochondrial fraction, and duplicate rate in a single interactive report. On
`filtered/<sample>.final.bam` the mitochondrial and duplicate figures are near zero, because
those reads were already removed; take them from `qc/<sample>.idxstats.txt` and the Picard
`dup_metrics.txt` instead.
