# Stage 2: Alignment

## Tools
- **BWA-MEM 0.7.18** (image version): Primary aligner for ChIP-seq (Li 2013, arXiv:1303.3997; BWA: Li & Durbin 2009)
- **Samtools 1.19** (image version): BAM conversion, sorting, indexing, and statistics

## Reference Genome

The workflow does not download or build an index. It expects a directory (`--bwa_index`,
default `./<genome>_index`) that already contains the FASTA and its BWA index files,
because BWA is invoked as `bwa mem ... <dir>/<genome>.fa`:

```
GRCh38_index/
  GRCh38.fa
  GRCh38.fa.amb
  GRCh38.fa.ann
  GRCh38.fa.bwt
  GRCh38.fa.pac
  GRCh38.fa.sa
```

Build it once from the ENCODE "no alt" analysis-set FASTA:

| Organism | Assembly | FASTA source |
|----------|----------|--------------|
| Human | GRCh38 (hg38) | `https://www.encodeproject.org/files/GRCh38_no_alt_analysis_set_GCA_000001405.15/` |
| Mouse | mm10 (GRCm38) | `https://www.encodeproject.org/files/mm10_no_alt_analysis_set_ENCODE/` |

```bash
mkdir -p GRCh38_index
cp GRCh38_no_alt_analysis_set_GCA_000001405.15.fasta GRCh38_index/GRCh38.fa
bwa index GRCh38_index/GRCh38.fa

# Chromosome sizes for --chrom_sizes (Stage 5 needs them)
samtools faidx GRCh38_index/GRCh38.fa
cut -f1,2 GRCh38_index/GRCh38.fa.fai > GRCh38.chrom.sizes
```

**Important**: Use the ENCODE "no alt" analysis set which excludes alternate haplotype
contigs and decoy sequences. This prevents ambiguous multi-mapping to alternate loci.

## Parameters

| Parameter | Value | Notes |
|-----------|-------|-------|
| BWA algorithm | mem | Recommended for reads >70bp |
| BWA threads (`-t`) | 8 | `BWA_MEM` is configured with 8 CPUs in `nextflow.config` |
| BWA `-M` flag | yes | Mark shorter split hits as secondary (Picard compatible) |
| MAPQ filter | none here | The aligned BAM keeps every record; the MAPQ >= 30 and flag filters run in Stage 3 (`FILTER_SORT`) |
| Sort order | coordinate | Required for Picard and peak calling |
| Sort memory | (task memory - 16 GB) / threads, at least 256 MB | 2048 MB per thread at the default 32 GB; the buffer shrinks when `--max_memory` lowers the task's memory, leaving 16 GB for `bwa mem` and its index |

## Commands

The workflow runs the equivalent of (sort memory shown for the default 32 GB task):

```bash
# Paired-end alignment
bwa mem -t 8 -M GRCh38_index/GRCh38.fa trimmed_R1.fq.gz trimmed_R2.fq.gz | \
  samtools view -@ 8 -bS - | \
  samtools sort -@ 8 -m 2048M -o aligned.bam -
samtools index aligned.bam

# Single-end alignment (--single_end)
bwa mem -t 8 -M GRCh38_index/GRCh38.fa trimmed.fq.gz | \
  samtools view -@ 8 -bS - | \
  samtools sort -@ 8 -m 2048M -o aligned.bam -
samtools index aligned.bam

# Alignment statistics (the workflow runs flagstat only)
samtools flagstat aligned.bam > flagstat.txt
```

`samtools idxstats` and `samtools stats` are useful manual follow-ups but are not run by
the workflow.

## Expected Output
- `aligned/<sample>.bam` + `.bam.bai` -- coordinate-sorted, indexed BAM with every alignment
  record, unmapped and low-MAPQ reads included
- `aligned/<sample>.flagstat.txt` -- alignment summary of that BAM (total, mapped, paired,
  properly paired), so its mapped percentage is the mapping rate

When `--control` is given, the control libraries appear here too, prefixed `CONTROL_`.

## QC Checkpoints

| Check | Threshold | Action if Failed |
|-------|-----------|------------------|
| Mapping rate | >80% (`aligned/<sample>.flagstat.txt`) | Check genome build match, contamination |
| Mapped reads | Record; depth is judged on usable fragments in `filtered/<sample>.final.flagstat.txt` (>=20M TF and narrow histone, >=45M broad histone) | Sequence more or pool |
| MAPQ>=30 fraction | >70% of mapped reads (manual: `samtools view -c -F 260 -q 30 aligned.bam` over `samtools view -c -F 260 aligned.bam`) | Check for repetitive regions enrichment |
| Properly paired (PE) | >90% of mapped | Check library preparation |
| Mitochondrial reads | <5% (manual, via `samtools idxstats`) | Not measured or filtered by this workflow |

## Notes

- The MAPQ 30 filter, applied in Stage 3, removes reads mapping to multiple locations. For
  repetitive element analysis, consider relaxing this threshold (it is fixed in
  `FILTER_SORT` in `main.nf`).
- BWA-MEM is preferred over BWA-ALN for reads longer than 70bp. For older datasets with
  shorter reads, BWA-ALN may be more appropriate.
- The `-M` flag ensures compatibility with Picard MarkDuplicates in Stage 3.
- This workflow performs no mitochondrial filtering at any stage.
