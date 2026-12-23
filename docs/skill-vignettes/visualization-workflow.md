# Visualization Workflow -- Publication-Quality Figures from ENCODE Data

> **Category:** Analysis | **Tools Used:** `encode_search_files`, `encode_download_files`, `encode_log_derived_file`

## What This Skill Does

Guides creation of publication-quality visualizations from ENCODE data -- deepTools heatmaps, IGV locus screenshots, UCSC track hubs, and static plots. Visualization is an analytical step: it reveals patterns invisible in summary statistics and validates computational findings at individual loci.

## Example Session

A scientist visualizes H3K27ac, ATAC-seq, and RNA-seq signal at active enhancers in human pancreas to show that enhancer accessibility corresponds with nearby gene expression.

### Step 1: Find and Download Signal Files

```
encode_search_files(
    file_format="bigWig", output_type="fold change over control",
    assay_title="Histone ChIP-seq", target="H3K27ac",
    organ="pancreas", biosample_type="tissue", assembly="GRCh38"
)
```

Repeat with `assay_title="ATAC-seq"` and no target. RNA-seq has no fold-change-over-control bigWig on ENCODE; its bigWigs are strand-specific read coverage, so search it separately:

```
encode_search_files(
    file_format="bigWig", output_type="plus strand signal of unique reads",
    assay_title="total RNA-seq", organ="pancreas", biosample_type="tissue",
    assembly="GRCh38"
)
```

Take all three tracks from one donor so they describe the same tissue. Here that is body of pancreas from a 51-year-old female: H3K27ac ENCSR432DPY (fold change over control ENCFF702NLW), ATAC-seq ENCSR773USD (fold change over control ENCFF353OXO) and total RNA-seq ENCSR671IYC (plus strand signal of unique reads ENCFF229OEP), all GRCh38. The regions come from the H3K27ac experiment's pseudoreplicated peaks (ENCFF848IRP): histone ChIP-seq has no IDR thresholded peaks, and a single-replicate experiment has pseudoreplicated rather than replicated peaks.

```
encode_download_files(
    file_accessions=["ENCFF702NLW", "ENCFF353OXO", "ENCFF229OEP", "ENCFF848IRP"],
    download_dir="/data/viz_pancreas", organize_by="flat"
)
```

### Step 2: Build the deepTools Signal Matrix at H3K27ac Peak Centers

```bash
computeMatrix reference-point \
    -S H3K27ac_fc.bigWig ATAC_fc.bigWig RNA_plus_unique.bigWig \
    -R h3k27ac_pseudoreplicated_peaks.bed \
    --referencePoint center -b 3000 -a 3000 --binSize 50 \
    --missingDataAsZero --sortRegions descend --sortUsing mean \
    --blackListFileName hg38-blacklist.v2.bed \
    -o matrix_enhancers.gz -p 8
```

Using `reference-point` mode because enhancer peaks are point features. The `--blackListFileName` flag removes artifact regions (Amemiya et al. 2019).

### Step 3: Render the Heatmap
```bash
plotHeatmap -m matrix_enhancers.gz \
    -o enhancer_heatmap.pdf \
    --colorList "white,#FF8000" "white,#00B400" "white,#9B59B6" \
    --whatToShow "heatmap and colorbar" \
    --heatmapHeight 15 --heatmapWidth 4 \
    --zMin 0 0 0 --zMax 12 8 5 \
    --samplesLabel "H3K27ac" "ATAC-seq" "RNA-seq (+ strand)" \
    --regionsLabel "Active Enhancers" \
    --kmeans 3 --outFileSortedRegions enhancer_clusters.bed \
    --dpi 300
```

The three k-means clusters separate regions by their combination of signals, for example high H3K27ac with high ATAC (accessible active elements) from H3K27ac with weak ATAC signal. The `--zMax` values differ per track to match each signal's dynamic range. The RNA-seq track is read coverage on the plus strand, not a ratio over input, so its scale is not comparable to the other two.

### Step 4: Set Up UCSC Track Hub

Three files are needed: `hub.txt`, `genomes.txt`, and `hg38/trackDb.txt`. **hub.txt:**
```
hub pancreas_enhancers
shortLabel Pancreas Enhancers
longLabel H3K27ac + ATAC + RNA-seq at pancreas enhancers
genomesFile genomes.txt
email researcher@institution.edu
```

**hg38/trackDb.txt** (one child track shown; repeat for ATAC and RNA-seq):
```
track enhancerSignals
compositeTrack on
shortLabel Enhancer Signals
type bigWig
visibility full
autoScale off

    track H3K27ac_signal
    parent enhancerSignals
    bigDataUrl H3K27ac_fc.bigWig
    shortLabel H3K27ac
    type bigWig
    color 255,128,0
    viewLimits 0:12
```

Setting `viewLimits` manually is critical -- without it UCSC auto-scales each track independently and real differences disappear. Use the same values as `--zMax` from deepTools. Host on any HTTPS server and load via `genome.ucsc.edu/cgi-bin/hgTracks?db=hg38&hubUrl=https://yourserver.edu/hub.txt`.

### Step 5: Log Provenance
```
encode_log_derived_file(
    file_path="/data/viz_pancreas/enhancer_heatmap.pdf",
    source_accessions=["ENCFF702NLW", "ENCFF353OXO", "ENCFF229OEP", "ENCFF848IRP"],
    description="3-mark heatmap at H3K27ac peaks, k-means=3, pancreas",
    file_type="publication_figure", tool_used="deepTools 3.5.4",
    parameters="reference-point; -b 3000 -a 3000; binSize=50; kmeans=3; blacklist=v2"
)
```

## Key Principles

- **Use fold-change-over-control bigWigs for ChIP-seq and ATAC-seq.** Raw coverage is not comparable across experiments with different sequencing depths. Mixing normalization types produces misleading patterns. RNA-seq bigWigs are strand-specific coverage only, so give RNA-seq its own scale and label its units.
- **Set color scales manually and per-track.** Auto-scaling hides real differences. Lock the scale across all panels after inspecting each signal distribution.
- **Filter regions before visualization.** A heatmap of 200,000 unfiltered MACS2 peaks is dominated by noise. Use IDR thresholded peaks (TF ChIP-seq, ATAC-seq), replicated or pseudoreplicated peaks (histone ChIP-seq), or filter by signalValue first.

## Related Skills

- **histone-aggregation** -- Build the union peak set used as input regions for heatmaps.
- **epigenome-profiling** -- Assemble the multi-mark dataset that feeds into track hubs.
- **quality-assessment** -- Verify experiment quality before visualization.
- **download-encode** -- Retrieve the bigWig and BED files required by deepTools and UCSC.

---

*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
