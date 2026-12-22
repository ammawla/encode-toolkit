# Peak Annotation -- From Peaks to Genes, cCREs, and Enhancer-Gene Links

> **Category:** Analysis | **Tools Used:** `encode_search_experiments`, `encode_list_files`, `encode_download_files`, `encode_search_files`, `encode_log_derived_file`

## What This Skill Does

Annotates ENCODE peak calls with genomic features (promoter, intron, intergenic), links distal peaks to target genes using GREAT and ENCODE's enhancer-gene predictions (ENCODE-rE2G, built on the Activity-by-Contact model), and overlaps peaks with the ENCODE cCRE registry. Turns a BED file of coordinates into a biologically interpretable catalog.

## When to Use This

- You have ATAC-seq or ChIP-seq peaks and need to know what genes they regulate and where they sit in the genome.
- You want to link distal enhancer peaks to target genes using ENCODE's enhancer-gene predictions rather than nearest-gene assignment.
- You need to anchor your peaks against the ENCODE cCRE registry to classify known regulatory elements.

## Example Session

A scientist annotates ATAC-seq peaks from human pancreas tissue using three complementary strategies: GREAT for functional enrichment, ENCODE-rE2G predictions for enhancer-gene linking, and cCRE overlap. (ENCODE has no ATAC-seq on isolated pancreatic islets; its pancreas ATAC-seq experiments are on pancreas or body-of-pancreas tissue, plus the Panc1 cell line.)

### Step 1: Download ATAC-seq Peaks

```
encode_search_experiments(
    assay_title="ATAC-seq", organ="pancreas", biosample_type="tissue"
)
encode_list_files(
    experiment_accession="ENCSR530XBF", file_format="bed",
    output_type="IDR thresholded peaks", assembly="GRCh38"
)
encode_download_files(
    file_accessions=["ENCFF981WQJ"], download_dir="/data/pancreas_atac/peaks"
)
```

ENCSR530XBF is ATAC-seq on pancreas tissue (female, 16 years); ENCFF981WQJ is its IDR thresholded peak set on GRCh38. ENCODE marks the pseudoreplicated peak file of this experiment (ENCFF029YUG) as `preferred_default`, so adding `preferred_default=True` to the IDR request returns no files.

Remove blacklisted regions before any annotation (Amemiya et al. 2019):

```bash
bedtools intersect -a ENCFF981WQJ.bed.gz -b hg38-blacklist.v2.bed -v > pancreas_atac_clean.bed
wc -l pancreas_atac_clean.bed   # peaks left after blacklist filtering
```

### Step 2: GREAT Functional Enrichment

GREAT (McLean et al. 2010) assigns biological meaning to non-coding regions using a basal-plus-extension rule that accounts for gene density:

```r
library(rGREAT)
peaks <- rtracklayer::import("pancreas_atac_clean.bed")
great_job <- submitGreatJob(peaks, species = "hg38", version = "4.0.4")
go_bp <- getEnrichmentTables(great_job, ontology = "GO Biological Process")
```

Check that the top terms fit the tissue. Bulk pancreas is mostly exocrine tissue, so islet programs such as insulin secretion are a minor part of the signal; terms that make no sense for the tissue point to a problem with the peak set. GREAT 4 offers GO and phenotype ontologies only; for MSigDB Hallmark gene sets use rGREAT's local `great(..., gene_sets = "msigdb:h")`.

### Step 3: ENCODE-rE2G Enhancer-Gene Links

For distal peaks (>3 kb from any TSS), nearest-gene assignment is unreliable. ENCODE distributes enhancer-gene predictions as `element gene links` and `thresholded element gene links` files. Most of the pancreas files are ENCODE-rE2G predictions (the annotation description says "ENCODE-rE2G predictions for ..."; a few come from other enhancer-gene methods, so check the annotation before use). ENCODE-rE2G (Gschwind et al. 2023, bioRxiv 10.1101/2023.11.09.563812) is a model that scores element-gene pairs from features that include the Activity-by-Contact (ABC) score of Fulco et al. (2019), accessibility and 3D contact:

```
encode_search_files(
    output_type="thresholded element gene links",
    organ="pancreas", biosample_type="tissue", assembly="GRCh38", preferred_default=True
)
encode_download_files(
    file_accessions=["ENCFF676KZA"], download_dir="/data/pancreas_atac/e2g"
)
```

ENCFF676KZA holds the thresholded ENCODE-rE2G predictions for a pancreas tissue sample (annotation ENCSR685YUN). The thresholded file already contains only the links that pass the model's cutoff, so no further score filter is needed. Its columns are `chr start end name class TargetGene TargetGeneEnsemblID TargetGeneTSS isSelfPromoter CellType`, then the model features (including `ABC.Score.Feature`) and the final `Score`:

```bash
bedtools intersect -a pancreas_atac_clean.bed -b ENCFF676KZA.bed.gz -wa -wb \
    > atac_e2g_links.tsv
cut -f 16 atac_e2g_links.tsv | sort -u > e2g_target_genes.txt   # TargetGene (10 narrowPeak columns + 6)
```

The predicted target of a distal element is often not the nearest gene -- this is the key advantage over proximity-based methods.

### Step 4: cCRE Overlap

ENCODE's registry of candidate cis-regulatory elements classifies elements by biochemical signature; the registry described by Moore et al. (2020) has 926,535 human cCREs. This example uses the portal's GRCh38 ENCODE v3 registry file, ENCFF234XEZ (annotation ENCSR487PRC); record the file accession, since releases differ in size. The newer ENCODE v4 registry (ENCSR800VNX, file ENCFF420VPZ) is larger and uses different class names (PLS, pELS, dELS, CA-H3K4me3, CA-CTCF, CA-TF, CA, TF). Overlapping ATAC peaks with cCREs reveals which are known regulatory elements:

```
encode_download_files(
    file_accessions=["ENCFF234XEZ"], download_dir="/data/pancreas_atac/ccre"
)
```

```bash
bedtools intersect -a pancreas_atac_clean.bed -b ENCFF234XEZ.bed.gz -wa -wb > atac_ccre_overlap.tsv
awk -F'\t' '{split($NF, c, ","); print c[1]}' atac_ccre_overlap.tsv | sort | uniq -c   # overlaps per class
bedtools intersect -a pancreas_atac_clean.bed -b ENCFF234XEZ.bed.gz -v | wc -l         # peaks with no cCRE
```

| cCRE class (ENCODE v3 file) | Meaning |
|---|---|
| dELS | Distal enhancer-like signature |
| pELS | Proximal enhancer-like signature (within 2 kb of a TSS) |
| PLS | Promoter-like signature |
| CTCF-only | CTCF-bound without enhancer or promoter signature |
| DNase-H3K4me3 | H3K4me3 without a promoter-like position |

The class column can carry a `,CTCF-bound` suffix (for example `dELS,CTCF-bound`); the `awk` above keeps the main class. Peaks without cCRE overlap may represent tissue-specific regulatory elements absent from the registry -- flag these for follow-up rather than discarding them.

### Step 5: Log Provenance

```
encode_log_derived_file(
    file_path="/data/pancreas_atac/atac_e2g_links.tsv",
    source_accessions=["ENCSR530XBF", "ENCSR685YUN", "ENCSR487PRC"],
    description="Pancreas ATAC peaks with ENCODE-rE2G enhancer-gene links and cCRE overlap",
    tool_used="bedtools v2.31.0, rGREAT v2.0.0, ENCODE cCRE registry v3 (ENCFF234XEZ)",
    parameters="blacklist=hg38-blacklist.v2.bed; GREAT v4.0.4; ENCODE-rE2G thresholded links (ENCFF676KZA)"
)
```

## Key Principles

- **Use all three layers together.** GREAT tells you WHAT pathways the peaks regulate, enhancer-gene predictions tell you WHICH gene each distal peak is predicted to regulate, and cCRE overlap tells you WHETHER a peak is a known regulatory element.
- **Enhancer-gene predictions beat nearest-gene for distal peaks.** Nearest-gene annotation is acceptable for promoter peaks but misleading for enhancers where the target gene is often not the closest one.
- **Report the cCRE gap.** Peaks without cCRE overlap are biologically interesting -- they may be tissue-specific elements absent from the registry.

## Related Skills

- **regulatory-elements** -- Identify cCREs using ENCODE biochemical signals before overlapping with your peaks.
- **motif-analysis** -- Discover TF motifs within annotated peak categories (promoter vs enhancer peaks yield different motif vocabularies).
- **histone-aggregation** -- Build union peak catalogs to annotate across multiple donors.
- **visualization-workflow** -- Publication-quality annotation plots and TSS distance histograms.
- **integrative-analysis** -- Combine annotation results with expression data to validate enhancer-gene predictions.

---

*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
