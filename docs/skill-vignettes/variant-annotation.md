# Variant Annotation -- T2D Risk Variant rs7903146 in Pancreatic Islet Enhancers

> **Category:** Workflow | **Tools Used:** `encode_search_experiments`, `encode_get_facets`, `encode_list_files`, `encode_download_files`, `encode_track_experiment`, `encode_log_derived_file`, `encode_link_reference`

## What This Skill Does

Annotates genetic variants with ENCODE functional data to determine whether they disrupt regulatory elements in disease-relevant tissues. Layers chromatin accessibility, histone marks, TF binding, and 3D chromatin contacts to distinguish causal regulatory variants from bystander SNPs in linkage disequilibrium. Covers the full post-GWAS workflow: variant set definition, tissue mapping, multi-layer annotation, variant-to-gene linking, and evidence-based prioritization.

## When to Use This

- You have GWAS hits, fine-mapped credible sets, or eQTL variants and need to determine which ones disrupt functional regulatory elements.
- You want to overlay ENCODE enhancer, accessibility, and Hi-C data onto non-coding variants to prioritize candidates for experimental validation.
- You need to link a variant in an intergenic enhancer to its target gene using 3D chromatin contact data.

## Example Session

A researcher investigates rs7903146 (chr10:112998590, C>T), the strongest common variant association for type 2 diabetes, located in intron 3 of TCF7L2. Despite being inside a gene body, the variant sits in a non-coding regulatory region -- not in an exon. The goal is to determine whether it falls in an islet-active enhancer and identify its regulatory target.

### Step 1: Survey Pancreas Functional Data in ENCODE

```
encode_get_facets(organ="pancreas")
```

Pancreas has ATAC-seq (10 experiments), Histone ChIP-seq (73, including H3K4me3 14, H3K27ac 13, H3K4me1 11), intact Hi-C (5) plus in situ Hi-C (1), and total RNA-seq (11). Most of it is bulk pancreas or body of pancreas tissue; 20 experiments are on endocrine pancreas, the islet-enriched fraction. Sufficient for multi-layer annotation, with one gap: there is no ATAC-seq on endocrine pancreas.

### Step 2: Gather Pancreas Chromatin Accessibility

```
encode_search_experiments(assay_title="ATAC-seq", organ="pancreas", biosample_type="tissue", limit=10)
```

Nine ATAC-seq experiments on pancreas tissue are returned (the tenth pancreas ATAC-seq experiment is the Panc1 cell line). Select experiments with no ERROR audits. Get the IDR thresholded peaks on GRCh38 (do not add `preferred_default=True`: the default peak file of these experiments is the pseudoreplicated peaks, so that filter would return nothing):

```
encode_list_files(experiment_accession="ENCSR705KEB", file_format="bed",
    output_type="IDR thresholded peaks", assembly="GRCh38", status="released")
```

```json
{
  "files": [
    {"accession": "ENCFF360KWB", "output_type": "IDR thresholded peaks", "file_format": "bed", "file_type": "bed narrowPeak", "file_size_human": "2.4 MB", "assembly": "GRCh38", "status": "released"}
  ],
  "total": 1,
  "has_more": false,
  "next_offset": null
}
```

**Result**: none of the nine IDR thresholded peak sets contains chr10:112998590; in four of them the nearest peak lies about 2 kb downstream (within chr10:113,000,476-113,001,231). Bulk pancreas is mostly exocrine tissue, and islets are a small fraction of it, so an islet-specific element can be invisible in bulk tissue data.

### Step 3: Check Active Enhancer Marks

```
encode_search_experiments(assay_title="Histone ChIP-seq", target="H3K27ac", organ="pancreas", biosample_type="tissue")
encode_search_experiments(assay_title="Histone ChIP-seq", target="H3K4me1", organ="pancreas", biosample_type="tissue")
encode_search_experiments(assay_title="Histone ChIP-seq", target="H3K4me3", organ="pancreas", biosample_type="tissue")
```

These return 12, 10 and 12 tissue experiments, including the endocrine pancreas ones. Histone ChIP-seq has no IDR thresholded peaks. Most of these experiments are single-replicate, so their peak files are pseudoreplicated peaks (the few replicated ones also have replicated peaks):

```
encode_list_files(experiment_accession="ENCSR324JDC", file_format="bed",
    output_type="pseudoreplicated peaks", assembly="GRCh38", status="released")
```

Intersect each peak set with the variant position (chr10:112998590):

- **H3K27ac**: peak in both endocrine pancreas donors (ENCSR324JDC; one of the two analyses of ENCSR492PXH), in none of the 10 bulk pancreas experiments
- **H3K4me1**: no peak in any of the 10, including both endocrine pancreas experiments
- **H3K4me3**: peak in 1 of the 3 endocrine pancreas experiments (ENCSR438NCW), in none of the bulk pancreas experiments

The H3K27ac signal is restricted to islet-enriched tissue, the pattern expected of an islet regulatory element. It does not match the textbook active enhancer (ATAC+ H3K27ac+ H3K4me1+ H3K4me3-): accessibility cannot be tested in ENCODE islet tissue, and H3K4me1 peaks are absent.

### Step 4: Query Hi-C for Enhancer-Gene Contacts

```
encode_search_experiments(assay_title="intact Hi-C", organ="pancreas", biosample_type="tissue")
```

Four intact Hi-C experiments on pancreas tissue are returned (the in situ Hi-C experiment is Panc1). Get each one's loop calls:

```
encode_list_files(experiment_accession="ENCSR502GIO", file_format="bedpe",
    output_type="loops", assembly="GRCh38", status="released", preferred_default=True)
```

No loop anchor contains rs7903146 in any of the four. In three of them a loop runs from the 5' end of TCF7L2 to an anchor at chr10:113,120,000-113,140,000: in two the near anchor (chr10:112,950,000-112,960,000) holds the TSS at 112,950,015, in the third it lies 10-15 kb downstream of it. The variant, 48.6 kb downstream of the TSS inside the gene, lies within all three loops. At 5-10 kb loop resolution, these calls neither confirm nor exclude a contact between the variant and the TCF7L2 promoter.

### Step 5: Score and Prioritize

Applying the variant annotation evidence framework to the ENCODE layers:

| Evidence Layer | Result | Score |
|---|---|---|
| Overlaps tissue-specific ATAC/DNase peak | No (0/9 IDR thresholded pancreas tissue ATAC-seq peak sets) | 0 |
| Overlaps H3K27ac peak (tissue-specific) | Yes, endocrine pancreas only (2/2 donors) | +2 |
| Hi-C contact with gene promoter | No loop anchor at the variant | 0 |

**Total: 2** -- low priority on ENCODE tissue data alone (score 1-3). The score reflects the resolution of the data more than the variant: bulk tissue dilutes an islet signal, and the one islet-resolved layer (H3K27ac) is positive. The next evidence to add is statistical fine-mapping (+3 if the variant is in a credible set with PIP > 0.1), islet chromatin accessibility from outside ENCODE, and motif analysis of the T allele.

### Step 6: Log Provenance

```
encode_track_experiment(accession="ENCSR324JDC", notes="variant annotation - T2D rs7903146")
encode_log_derived_file(
    file_path="/data/t2d_variants/rs7903146_annotation.tsv",
    source_accessions=["ENCSR705KEB", "ENCSR324JDC", "ENCSR492PXH", "ENCSR502GIO"],
    description="Functional annotation of rs7903146 using pancreas ATAC-seq, H3K27ac, H3K4me1, H3K4me3 and intact Hi-C loops",
    file_type="variant_annotation",
    tool_used="bedtools intersect v2.31.0",
    parameters="GRCh38; IDR thresholded peaks (ATAC-seq); pseudoreplicated peaks (Histone ChIP-seq); loops (intact Hi-C); blacklist=hg38-blacklist.v2.bed"
)
encode_link_reference(
    experiment_accession="ENCSR324JDC",
    reference_type="doi",
    reference_id="10.1038/ng1732",
    description="Grant et al. 2006: TCF7L2 variant confers risk of type 2 diabetes"
)
```

## Key Principles

- **LD awareness is non-negotiable.** rs7903146 is a known causal variant, but most GWAS loci contain dozens of candidates in LD. Always expand lead SNPs to LD proxies (r2 >= 0.8) or use fine-mapped credible sets before annotation.
- **The nearest gene is wrong half the time.** Enhancers skip intervening genes. Hi-C and ABC model data are essential for correct variant-to-gene assignment. A variant in a TCF7L2 intron could be misattributed to that gene based on proximity alone; here the pancreas loop calls do not resolve the question, so the assignment needs other evidence (islet eQTLs, ABC predictions).
- **Tissue specificity determines relevance.** At rs7903146, H3K27ac is present in endocrine pancreas and absent in bulk pancreas. Always annotate in disease-relevant tissue, at the resolution of the relevant cell type. Document when the ideal tissue is unavailable.
- **Overlap is not causality.** Overlapping an enhancer is necessary but not sufficient. Confirming that the T allele disrupts a specific TF binding motif (e.g., TCF/LEF) requires motif analysis or MPRA validation.

## Related Skills

- **regulatory-elements** -- Classify the enhancer harboring the variant into promoter/enhancer/insulator categories.
- **histone-aggregation** -- Merge H3K27ac peaks across donors to build a comprehensive enhancer catalog before variant intersection.
- **accessibility-aggregation** -- Union ATAC-seq peaks across samples to maximize detection of the variant-overlapping accessible region.
- **hic-aggregation** -- Aggregate Hi-C loops across replicates to strengthen the enhancer-promoter contact evidence.
- **gwas-catalog** -- Retrieve all known GWAS associations for the variant locus and related traits.
- **ensembl-annotation** -- Get VEP consequences and CADD scores for the variant.
- **jaspar-motifs** -- Check whether the risk allele disrupts a TCF/LEF or other TF binding motif.
- **gtex-expression** -- Verify TCF7L2 expression in pancreas relative to other tissues.

---

*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
