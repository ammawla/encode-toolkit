# Batch Analysis -- Detecting and Correcting Batch Effects Across Labs

> **Category:** Analysis | **Tools Used:** `encode_search_experiments`, `encode_track_experiment`, `encode_compare_experiments`, `encode_download_files`, `encode_log_derived_file`

## What This Skill Does

Guides systematic batch operations across multiple ENCODE experiments: discovery, quality screening, download, pairwise comparison, batch effect detection, and correction. Essential when combining data from different labs, donors, or sequencing platforms where technical variation can mask or mimic biological signal.

## When to Use This

- You are combining 5+ experiments from multiple ENCODE production labs and need to verify that technical variation does not dominate.
- You need a structured QC-to-correction workflow before integrative analysis of cross-lab datasets.

## Example Session

A scientist combines four H3K27ac ChIP-seq experiments on human pancreas tissue from two ENCODE labs (Bing Ren, UCSD and Bradley Bernstein, Broad) to build a unified active enhancer catalog. Before merging peaks, they must confirm samples cluster by biology, not by lab of origin.

### Step 1: Search and Screen Experiments

```
encode_search_experiments(
    assay_title="Histone ChIP-seq", target="H3K27ac",
    organ="pancreas", biosample_type="tissue", limit=50
)
```

The search returns 12 experiments: 8 from the Bernstein lab, 2 from the Ren lab and 2 from the Costello lab. The scientist takes both Ren-lab experiments and the two Bernstein-lab experiments with donors of the same sexes:

| Accession | Biosample | Lab | Biological replicates | Audit |
|---|---|---|---|---|
| ENCSR612BWE | pancreas, male adult 34y | Bing Ren, UCSD | 1 | WARNING: 6 |
| ENCSR402HFW | pancreas, female adult 30y | Bing Ren, UCSD | 1 | NOT_COMPLIANT: 2, WARNING: 3 |
| ENCSR596PFU | body of pancreas, male adult 54y | Bradley Bernstein, Broad | 1 | Internal-action flags only |
| ENCSR748TFF | body of pancreas, female adult 53y | Bradley Bernstein, Broad | 1 | Internal-action flags only |

All four have GRCh38 files and no ERROR audits, but all four are single-replicate, so the skill's tiers place them in Tier 3. ENCSR402HFW is also NOT_COMPLIANT (poor library complexity, severe bottlenecking). Key batch variable: two samples per lab. Lab also coincides with release year (2013 for Ren, 2016 for Bernstein) and donor age (30-34 vs 53-54 years).

### Step 2: Track and Compare Pairwise

```
encode_track_experiment(accession="ENCSR612BWE", notes="Pancreas H3K27ac batch -- Ren lab")
encode_track_experiment(accession="ENCSR402HFW", notes="Pancreas H3K27ac batch -- Ren lab")
encode_track_experiment(accession="ENCSR596PFU", notes="Pancreas H3K27ac batch -- Bernstein lab")
encode_track_experiment(accession="ENCSR748TFF", notes="Pancreas H3K27ac batch -- Bernstein lab")

encode_compare_experiments(accession1="ENCSR612BWE", accession2="ENCSR596PFU")
# verdict: COMPATIBLE_WITH_CAVEATS
# warning: "Different labs: Bing Ren, UCSD vs Bradley Bernstein, Broad. Batch effects possible."
```

All six pairwise checks run. Cross-lab pairs return COMPATIBLE_WITH_CAVEATS with the lab warning; same-lab pairs return FULLY_COMPATIBLE.

### Step 3: Download Signal Tracks

`encode_batch_download(organ="pancreas", ...)` would match every pancreas H3K27ac experiment, so the scientist downloads the four fold-change tracks by accession. Each is the GRCh38 "fold change over control" bigWig from ENCODE's 2020 reprocessing; each experiment also has an older 2017 track, and `encode_list_files` shows `date_created` to tell them apart. ENCODE flags the "signal p-value" bigWigs as preferred_default, not the fold-change tracks, so `preferred_default=True` would not find these files.

```
encode_download_files(
    file_accessions=["ENCFF641QSU", "ENCFF907EJV", "ENCFF940UMR", "ENCFF229WEL"],
    download_dir="/data/pancreas_h3k27ac/signal/",
    organize_by="experiment", verify_md5=True)
# 4 files, 2.2 GB total, each in its ENCSR... subfolder
```

### Step 4: Detect Batch Effects with PCA and Correlation

Build a genome-wide signal matrix with deepTools:

```bash
cd /data/pancreas_h3k27ac/signal
multiBigwigSummary bins \
    -b ENCSR612BWE/ENCFF641QSU.bigWig ENCSR402HFW/ENCFF907EJV.bigWig \
       ENCSR596PFU/ENCFF940UMR.bigWig ENCSR748TFF/ENCFF229WEL.bigWig \
    --labels Ren_M34 Ren_F30 Broad_M54 Broad_F53 \
    --binSize 10000 -o pancreas_h3k27ac_matrix.npz \
    --outRawCounts pancreas_h3k27ac_bins.tsv -p 8

plotPCA -in pancreas_h3k27ac_matrix.npz --plotFile pancreas_pca.pdf
plotCorrelation -in pancreas_h3k27ac_matrix.npz --corMethod pearson --whatToPlot heatmap --plotFile pancreas_correlation.pdf
```

Illustrative result (the values are examples, not computed for this vignette): PC1 separates the two labs rather than donor sex. Pearson correlations are higher within-lab (r=0.95) than across-lab (r=0.82) -- a clear batch effect (Leek et al. 2010). Because lab coincides with donor age and release year here, the separation cannot be attributed to lab alone.

### Step 5: Correct with limma removeBatchEffect

Sex is balanced across labs (one male and one female per lab), so sex can be protected in the design. Lab coincides with donor age, so removing the lab effect also removes any age effect; state this in the methods.

```r
library(limma)
bins <- read.delim("pancreas_h3k27ac_bins.tsv", check.names=FALSE)
signal_matrix <- log2(as.matrix(bins[, 4:7]) + 1)
batch <- factor(c("Ren", "Ren", "Broad", "Broad"))
sex   <- factor(c("M", "F", "M", "F"))

corrected <- removeBatchEffect(
    signal_matrix, batch=batch, design=model.matrix(~sex)
)
```

Illustrative result: after correction, correlations converge across labs (r=0.90-0.93) and PCA shows no lab-driven separation. The MA plot mean shifts from log2FC=0.4 to near zero.

### Step 6: Log Provenance

```
encode_log_derived_file(
    file_path="/data/pancreas_h3k27ac/pancreas_h3k27ac_corrected_matrix.tsv",
    source_accessions=["ENCSR612BWE", "ENCSR402HFW", "ENCSR596PFU", "ENCSR748TFF"],
    description="Batch-corrected H3K27ac signal matrix, 4 pancreas samples, 2 labs",
    tool_used="limma::removeBatchEffect v3.56.2; deepTools v3.5.5",
    parameters="binSize=10000; log2(x+1); batch=lab; design=~sex; lab confounded with donor age")
```

## Key Principles

- **Detect before you correct.** Always run PCA and correlation first. If samples already cluster by biology, correction is unnecessary and can remove real signal.
- **Balanced designs are correctable; confounded designs are not.** If all samples of condition A come from Lab 1 and all of condition B from Lab 2, no algorithm can disentangle lab from biology (Leek et al. 2010).
- **Preserve biology in the model matrix.** Include biological variables of interest in the `design` argument of `removeBatchEffect` so they are protected from removal.

## Related Skills

- **integrative-analysis** -- Next step after batch correction; combines corrected data into unified peak catalogs.
- **quality-assessment** -- Deep QC on individual experiments flagged during batch screening.
- **visualization-workflow** -- Publication-ready PCA plots, MA plots, and correlation heatmaps.

---

*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
