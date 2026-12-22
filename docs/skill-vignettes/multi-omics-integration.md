# Multi-Omics Integration -- Building the Regulatory Landscape of Human Liver

> **Category:** Meta-Analysis | **Tools Used:** `encode_get_facets`, `encode_search_experiments`, `encode_list_files`, `encode_download_files`, `encode_track_experiment`, `encode_compare_experiments`, `encode_log_derived_file`

## What This Skill Does

Layers four or more ENCODE data types -- RNA-seq, ATAC-seq, Histone ChIP-seq, Hi-C, and WGBS -- into a single regulatory landscape for a tissue or cell type. Covers data inventory, quality gating, enhancer identification, enhancer-gene linkage, and chromatin state annotation. Follows the Mawla et al. 2023 framework for cross-assay integration.

## When to Use This

- You want to identify active enhancers by requiring convergent evidence from accessibility, histone marks, and expression.
- You are building an enhancer-gene regulatory network using Hi-C and expression data.
- You need to distinguish active, poised, and repressed elements in a specific tissue.

## Example Session

A scientist builds a regulatory landscape of human liver by layering six data types: H3K27ac, H3K4me1 and H3K4me3 ChIP-seq, ATAC-seq, total RNA-seq, and intact Hi-C. The goal is to identify active enhancers driving liver gene expression and link them to target genes.

### Step 1: Inventory All Available Liver Data

```
encode_get_facets(organ="liver", organism="Homo sapiens", biosample_type="tissue")
```

Human liver tissue has multi-omic coverage: Histone ChIP-seq (50 experiments; H3K27ac: 8, H3K4me1: 8, H3K4me3: 9, H3K27me3: 7), TF ChIP-seq (40), total RNA-seq (9), ATAC-seq (8), WGBS (4), and intact Hi-C (2). Enough for full integration. ENCODE's Hi-C data is mostly "intact Hi-C"; searching `assay_title="Hi-C"` reaches only a handful of older experiments.

### Step 2: Select Donor-Matched Experiments

Search each layer separately (`encode_search_experiments` per assay + target), then pick one experiment per assay, prioritizing data from a single donor. The right lobe of liver from donor ENCDO912EIY (female, 47 years) has every layer:

| Layer | Accession | Lab | Audit |
|---|---|---|---|
| H3K27ac | ENCSR779ISJ | Bernstein, Broad | WARNING: 8 |
| H3K4me1 | ENCSR589JCY | Bernstein, Broad | WARNING: 8 |
| H3K4me3 | ENCSR249KTU | Bernstein, Broad | WARNING: 8 |
| ATAC-seq | ENCSR516CPW | Snyder, Stanford | WARNING: 2 |
| total RNA-seq | ENCSR323GUF | Wold, Caltech | internal-action flags only |
| intact Hi-C | ENCSR753CKM | Aiden, Baylor | internal-action flags only |

All six layers are donor-matched, which suits peak-level intersection and contact-based linkage. They come from four labs, so note possible batch effects. Read the audit warnings before using the histone data.

### Step 3: Track, Compare, and Download

Track all six experiments, then check compatibility between the peak layers:

```
encode_compare_experiments(accession1="ENCSR779ISJ", accession2="ENCSR516CPW")
```

The verdict is `COMPATIBLE_WITH_CAVEATS`: same organism, assembly (GRCh38) and biosample type, with warnings for the different assay types, the organs and the different labs (Bernstein vs. Snyder). The organ warning comes from the comparison, not the samples: both experiments list the same three organ terms (liver, endocrine gland, exocrine gland), but in different orders, and the tool compares the lists in order.

Pick the peak files. ENCODE's histone pipeline makes no "IDR thresholded peaks". These histone experiments are single-replicate, so ask for their pseudoreplicated peaks together with `preferred_default=True`; take the ATAC-seq pseudoreplicated peaks the same way:

```
encode_list_files(experiment_accession="ENCSR779ISJ", file_format="bed", output_type="pseudoreplicated peaks", assembly="GRCh38", preferred_default=True)
encode_list_files(experiment_accession="ENCSR516CPW", file_format="bed", output_type="pseudoreplicated peaks", assembly="GRCh38", preferred_default=True)
```

The histone files are ENCFF271HJI (H3K27ac), ENCFF189UID (H3K4me1) and ENCFF504QPL (H3K4me3); the ATAC-seq file is ENCFF318SNW. The ATAC-seq experiment also has IDR thresholded peaks (ENCFF912MCC), but use one ATAC-seq peak type throughout. Add the RNA-seq gene quantifications (ENCFF701OLG) and the Hi-C loops (ENCFF498XDH, bedpe):

```
encode_download_files(
    file_accessions=["ENCFF271HJI", "ENCFF189UID", "ENCFF504QPL", "ENCFF318SNW", "ENCFF701OLG", "ENCFF498XDH"],
    download_dir="/data/liver_multiomics", organize_by="experiment"
)
```

Each file is MD5-verified after download.

### Step 4: Identify Active Enhancers

Blacklist-filter all peak sets (Amemiya et al. 2019), then require convergence of three signals:
```bash
# Active enhancers: H3K27ac AND H3K4me1 AND ATAC-accessible, NOT promoter
bedtools intersect -a h3k27ac.clean.bed -b atac.clean.bed -u \
  | bedtools intersect -a - -b h3k4me1.clean.bed -u \
  | bedtools intersect -a - -b h3k4me3.clean.bed -v \
  | bedtools window -a - -b tss_2kb.bed -w 0 -v > active_enhancers_liver.bed
```

### Step 5: Link Enhancers to Target Genes via Hi-C

Use the Activity-By-Contact framework (Fulco et al. 2019) to link enhancers to genes through chromatin contact frequency rather than proximity alone:
```bash
bedtools pairtobed -a hic_loops.bedpe -b active_enhancers_liver.bed -type either > enhancer_loops.bedpe
bedtools intersect -a enhancer_loops_other_anchor.bed -b liver_expressed_tss.bed -u > linked_targets.bed
```

Filter to genes with TPM >= 1 in liver RNA-seq. Enhancers without a Hi-C link fall back to nearest expressed gene within 500kb.

### Step 6: Results

Report the counts at each stage of the funnel:

```
H3K27ac peaks (post-blacklist):       N
ATAC-seq peaks (post-blacklist):      N
H3K4me1 peaks (post-blacklist):       N
Triple-positive enhancers:            N
  With Hi-C-supported gene link:      N  (%)
  Nearest-gene fallback:              N  (%)
Near liver-expressed genes (total):   N  (%)
```

Expect a minority of enhancers to get a Hi-C-supported link: loop calls cover only part of the genome, and Hi-C resolution (5-25kb bins) limits which elements can be assigned. As a sanity check, look for triple-positive signal at well-known liver genes such as ALB, APOB, SERPINA1 and HNF4A; the strongest H3K27ac clusters are candidates for ROSE super-enhancer calling.

### Step 7: Log Provenance

```
encode_log_derived_file(
    file_path="/data/liver_multiomics/active_enhancers_liver.bed",
    source_accessions=["ENCSR779ISJ", "ENCSR589JCY", "ENCSR249KTU", "ENCSR516CPW", "ENCSR323GUF", "ENCSR753CKM"],
    description="Active liver enhancers: H3K27ac+H3K4me1+ATAC, TSS-subtracted, Hi-C-linked",
    file_type="enhancer_catalog", tool_used="bedtools v2.31.0",
    parameters="blacklist=hg38-blacklist.v2; intersect+pairtobed; ABC linkage; TPM>=1"
)
```

## Key Principles

- **No single assay is sufficient.** RNA-seq tells you what, ATAC-seq tells you where, histone marks tell you how, and Hi-C tells you which gene. Integration reveals the regulatory logic.
- **Require convergent evidence.** Triple-positive regions (accessible + H3K27ac + H3K4me1) are high-confidence enhancers. A single mark alone produces false positives.
- **Hi-C beats proximity.** Over 40% of enhancers skip their nearest gene (Fulco et al. 2019). Contact-based linkage is more accurate, but proximity is an acceptable fallback.
- **Matched donors reduce noise.** Always report which layers are donor-matched and which are cross-donor.
- **Report what is missing.** If a data layer is absent, state what it prevents. No H3K27me3 means no bivalent state calls. No Hi-C means distance-based gene links only.

## Related Skills

- **integrative-analysis** -- Two- to three-layer integration when full multi-omics coverage is not available.
- **regulatory-elements** -- Classify integrated peaks into promoters, enhancers, and insulators.
- **histone-aggregation** / **hic-aggregation** -- Merge peaks or loops across donors before overlay.
- **epigenome-profiling** -- Broader characterization including ChromHMM segmentation.
- **visualization-workflow** -- Publication-quality multi-track figures from the integrated landscape.

---

*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
