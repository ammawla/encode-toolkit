# TF Footprinting Analysis for DNase-seq

Transcription factor footprinting detects protein-DNA interactions from
DNase-seq cleavage patterns. Bound TFs protect DNA from cleavage, creating
a "footprint" -- a local depression in the DNase-seq signal.

## Prerequisites

Reliable footprinting requires:
- **Deep sequencing**: >100 million uniquely mapped reads
- **Paired-end data**: Better resolution than single-end
- **High SPOT score**: >0.4 (clean signal)
- **Peak calls**: DHS regions from Hotspot2
- **An RGT data directory**: HINT reads genome sequence and annotation from
  `$RGTDATA`; the workflow stages the directory passed with `--rgt_data`

## HINT Footprinting (DNase-seq mode)

HINT (from the Regulatory Genomics Toolbox) works for both DNase-seq and
ATAC-seq data. This is what the workflow runs:

```bash
mkdir -p footprints              # HINT does not create --output-location
rgt-hint footprinting \
    --dnase-seq \
    --organism hg38 \
    --output-location footprints/ \
    --output-prefix sample \
    sample.filtered.bam \
    sample.peaks.narrowPeak
```

It writes `footprints/sample.bed` and `footprints/sample.info` (read, peak, tag
and footprint counts). The workflow publishes only the BED, as
`results/footprints/sample.footprints.bed`, cut to its first six columns:
chromosome, start, end, name, the footprint's tag count (column 5) and strand
(`.`). HINT ends each line of its own BED with an extra TAB, which bedtools
rejects; the published file does not have it.

### Key Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `--dnase-seq` | Flag | Use HINT's DNase-seq HMM (not the ATAC-seq model) |
| `--organism` | hg38 | Genome in the RGT data directory to read the sequence and annotation from |
| `--output-location` | footprints/ | Output directory; it must already exist |
| `--output-prefix` | sample | Base name of the output BED and `.info` files |

The workflow calls footprints from **uncorrected** DNase-seq signal. Without
`--bias-correction`, `--dnase-seq` uses HINT's default DNase HMM and applies no
cleavage-bias model. `--paired-end` only affects ATAC-seq mode, so the workflow
does not pass it.

**Important**: Use `--dnase-seq` for DNase-seq data and `--atac-seq` for
ATAC-seq data. ATAC-seq mode uses a different HMM and applies the Tn5 bias
table and read shifts by default, which silently produces wrong footprints on
DNase-seq reads.

## Motif Matching in Footprints (manual, optional)

Motif matching is not part of the workflow. To run it afterwards, note that
`rgt-motifanalysis matching --motif-dbs` takes **directories of `.pwm` files**
in the pre-2016 JASPAR format, not a `.meme` file. The RGT data directory ships
such directories under `motifs/`:

```bash
export RGTDATA=/ref/rgtdata

rgt-motifanalysis matching \
    --organism hg38 \
    --input-files results/footprints/sample.footprints.bed \
    --output-location motif_matches/ \
    --motif-dbs /ref/rgtdata/motifs/jaspar_vertebrates
```

To use a motif collection RGT does not ship, convert it to `.pwm` files in
their own directory first with RGT's `createPwm.py`, then point `--motif-dbs`
at that directory.

## Wellington Footprinting (alternative, manual)

Wellington (pyDNase) uses a different statistical approach. It is **not** in the
pipeline image or in `dnaseseq-env.yml`; install it separately with
`pip install pyDNase`.

```bash
wellington_footprints.py \
    -p 20 \
    -fdr 0.01 \
    sample.peaks.narrowPeak \
    sample.filtered.bam \
    wellington_out/
```

### HINT vs Wellington Comparison

| Feature | HINT | Wellington |
|---------|------|-----------|
| Bias correction | Sequence-specific (`--bias-correction`; not used by the workflow) | Position-based |
| Speed | Moderate | Fast |
| Sensitivity | Higher | More conservative |
| DNase + ATAC | Both | Both |
| Active development | Yes | Limited |
| In the pipeline image | Yes (RGT 1.0.2) | No (`pip install pyDNase`) |

## Footprint Quality Assessment

None of the checks below are computed by the workflow; run them on the
published footprint BED.

### Per-Motif Footprint Depth

```bash
# Mean tag count (column 5) of the footprints that overlap known CTCF sites
bedtools intersect \
    -a results/footprints/sample.footprints.bed \
    -b CTCF_motif_sites.bed \
    -u \
    | awk '{sum+=$5; n++} END {if (n) print "Mean CTCF footprint tag count:", sum/n}'
```

HINT's BED carries a tag count, not a footprint score. To run this on HINT's
own `footprints/sample.bed`, first remove the trailing TAB with `cut -f1-6`.

### Footprint vs Background Signal Ratio

Good footprints show:
- Clear signal depression at the motif center
- Flanking shoulders of higher cleavage
- Depth-to-flank ratio > 1.5

### Expected Footprint Counts

| Sequencing Depth | Expected Footprints |
|------------------|---------------------|
| 50M reads | Unreliable |
| 100M reads | 50,000-100,000 |
| 200M reads | 100,000-200,000 |
| 500M reads | 200,000-400,000 |

## Aggregate Footprint Visualization (manual)

Generate aggregate footprint profiles across all instances of a motif. This
needs the motif matches from the step above, which `rgt-motifanalysis matching`
names after the input file (`sample.footprints.bed` gives
`sample.footprints_mpbs.bed`):

```bash
rgt-hint differential \
    --organism hg38 \
    --nc 8 \
    --forward-shift 0 \
    --reverse-shift 0 \
    --mpbs-files motif_matches/sample.footprints_mpbs.bed \
    --reads-files sample.filtered.bam \
    --conditions sample \
    --output-location diff_footprints/
```

`rgt-hint differential` is built for ATAC-seq: `--bc` would apply the Tn5 bias
table, and the read shifts default to the Tn5 offsets (+5/-4). Leave out `--bc`
and set both shifts to 0 so the DNase I cut sites are used as they are. These two
shift options are accepted but not listed in `--help`.

This produces per-motif aggregate profiles showing the average cleavage
pattern across all binding sites, which is more robust than individual
footprint calls.

## Comparison with Vierstra 2020 Reference Map

The Vierstra et al. 2020 reference map provides a global catalog of human
TF footprints from 243 DNase-seq datasets. Use it to:

1. Validate your footprint calls
2. Compare tissue-specific footprinting
3. Identify novel TF binding events

```bash
# Download Vierstra reference footprints
# Available at: https://www.vierstra.org/resources/dgf

# Compare overlap
bedtools intersect \
    -a results/footprints/sample.footprints.bed \
    -b vierstra_consensus_footprints.bed \
    -u | wc -l
```
