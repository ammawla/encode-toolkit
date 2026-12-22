# Regulatory Elements -- Classifying cCREs in Human Brain

> **Category:** Analysis | **Tools Used:** `encode_search_experiments`, `encode_get_facets`, `encode_list_files`, `encode_download_files`, `encode_log_derived_file`

## What This Skill Does

Classifies candidate cis-regulatory elements (cCREs) using layered functional genomics data -- chromatin accessibility, histone marks, and CTCF binding. Distinguishes promoters, active enhancers, poised enhancers, insulators, and quiescent regions using the same combinatorial logic underlying ENCODE's 926,535-element cCRE registry (ENCODE Project Consortium 2020).

## When to Use This

- You need to build a tissue-specific regulatory element catalog that separates promoters from enhancers from insulators.
- You want to classify open chromatin peaks by overlaying ChromHMM states or histone mark combinations.
- You are interpreting non-coding variants and need to know what class of regulatory element they fall in.

## Example Session

A scientist classifies cCREs in human brain tissue, distinguishing four element classes: active promoters (H3K4me3+), active enhancers (H3K27ac+ H3K4me1+), CTCF-bound insulators, and quiescent regions.

### Step 1: Survey Available Brain Data

```
encode_get_facets(organ="brain", assay_title="Histone ChIP-seq", organism="Homo sapiens", biosample_type="tissue")
```

Human brain tissue has broad histone coverage: H3K4me3 (79 experiments), H3K27me3 (75), H3K27ac (73), H3K4me1 (19). Accessibility data is mostly DNase-seq (797 experiments; ATAC-seq has only 2), and TF ChIP-seq for CTCF has 59. Sufficient for full classification.

### Step 2: Collect the Four Core Layers

```
encode_search_experiments(assay_title="Histone ChIP-seq", target="H3K4me3", organ="brain", biosample_type="tissue", limit=25)
encode_search_experiments(assay_title="Histone ChIP-seq", target="H3K27ac", organ="brain", biosample_type="tissue", limit=25)
encode_search_experiments(assay_title="Histone ChIP-seq", target="H3K4me1", organ="brain", biosample_type="tissue", limit=25)
encode_search_experiments(assay_title="DNase-seq", organ="brain", biosample_type="tissue", limit=25)
encode_search_experiments(assay_title="TF ChIP-seq", target="CTCF", organ="brain", biosample_type="tissue", limit=25)
```

Select one high-quality experiment per mark from the same donor where possible to avoid batch effects. Reject any experiment with ERROR-level audits.

### Step 3: Download the Preferred Peak Files

```
encode_list_files(experiment_accession="ENCSR...", file_format="bed",
    assembly="GRCh38", preferred_default=True)
```

Leave out `output_type`: the preferred peak file differs by assay. Histone ChIP-seq peaks are `pseudoreplicated peaks` or `replicated peaks` (the histone pipeline does not use IDR, so `output_type="IDR thresholded peaks"` returns nothing for histone marks), TF ChIP-seq peaks are `IDR thresholded peaks`, and DNase-seq peaks are `peaks`. The reply is an object whose `files` list holds the file records, with `total`, `has_more`, and `next_offset`. Download all files, then apply blacklist filtering (Amemiya et al. 2019):

```bash
bedtools intersect -v -a peaks.bed -b hg38-blacklist.v2.bed > peaks.filtered.bed
```

### Step 4: Classify Elements by Mark Overlap

Starting from DNase-seq open chromatin peaks as the universe of candidate elements, overlay each mark:

```bash
# Promoters: accessible + H3K4me3
bedtools intersect -a dnase.filtered.bed -b h3k4me3.filtered.bed -u > promoters.bed

# Active enhancers: accessible + H3K27ac + H3K4me1, NOT H3K4me3
bedtools intersect -a dnase.filtered.bed -b h3k27ac.filtered.bed -u \
  | bedtools intersect -a - -b h3k4me1.filtered.bed -u \
  | bedtools intersect -a - -b h3k4me3.filtered.bed -v > enhancers.bed

# CTCF-bound insulators: accessible + CTCF, NOT H3K4me3, NOT H3K27ac
bedtools intersect -a dnase.filtered.bed -b ctcf.filtered.bed -u \
  | bedtools intersect -a - -b h3k4me3.filtered.bed -v \
  | bedtools intersect -a - -b h3k27ac.filtered.bed -v > insulators.bed

# Quiescent: accessible but no marks (open chromatin with no classification)
bedtools intersect -a dnase.filtered.bed -b h3k4me3.filtered.bed -v \
  | bedtools intersect -a - -b h3k27ac.filtered.bed -v \
  | bedtools intersect -a - -b ctcf.filtered.bed -v > quiescent.bed
```

### Step 5: Results

```
Total accessible regions:  148,207
Promoters (H3K4me3+):      21,384  (14.4%)
Active enhancers:           43,921  (29.6%)
CTCF-bound insulators:      8,716  ( 5.9%)
Quiescent/unclassified:    74,186  (50.1%)
```

The large quiescent fraction is expected -- many accessible regions lack the core marks in this tissue. These may be primed elements, tissue-specific elements active in brain subregions not captured by bulk tissue, or false positives from the accessibility assay.

### Step 6: Log Provenance

```
encode_log_derived_file(
    file_path="/data/brain_cCREs/brain_regulatory_catalog.bed",
    source_accessions=["ENCSR...", "ENCSR...", "ENCSR...", "ENCSR...", "ENCSR..."],
    description="Brain cCRE catalog: 21,384 promoters, 43,921 enhancers, 8,716 insulators",
    file_type="regulatory_elements",
    tool_used="bedtools intersect v2.31.0",
    parameters="blacklist=hg38-blacklist.v2.bed; mark overlap classification; GRCh38"
)
```

## Key Principles

- **Accessibility first, marks second.** Use ATAC-seq or DNase-seq peaks as the candidate universe, then overlay marks to classify. A region without accessibility is unlikely to be an active regulatory element regardless of histone marks.
- **H3K4me3 separates promoters from enhancers.** This is the foundational distinction (Heintzman et al. 2007). Enhancers carry H3K4me1 but not H3K4me3; promoters carry H3K4me3.
- **Biochemical classification is not functional validation.** An H3K27ac+ region is a candidate enhancer. Confirming it regulates a target gene requires perturbation data (CRISPRi) or reporter assays (MPRA, STARR-seq). Always state the evidence level.
- **Check Roadmap Epigenomics first.** Pre-computed ChromHMM states exist for 111 reference epigenomes (Kundaje et al. 2015). If your tissue is covered, use those states rather than re-deriving classifications from individual marks.

## Related Skills

- **histone-aggregation** -- Merge peaks across multiple donors before classification to maximize sensitivity.
- **epigenome-profiling** -- Build comprehensive chromatin profiles with extended mark panels and ChromHMM.
- **variant-annotation** -- Map non-coding variants to classified regulatory elements for functional interpretation.
- **peak-annotation** -- Annotate classified elements with nearest genes and genomic feature context.
- **quality-assessment** -- Verify ChIP-seq quality (FRiP, NSC, RSC) before trusting mark classifications.

---

*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
