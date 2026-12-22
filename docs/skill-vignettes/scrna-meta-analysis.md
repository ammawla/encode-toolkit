# scRNA Meta-Analysis -- Cross-Study Single-Cell Integration

> **Category:** Meta-Analysis | **Tools Used:** `encode_search_experiments`, `encode_get_experiment`, `encode_list_files`, `encode_download_files`, `encode_track_experiment`, `encode_log_derived_file`

## What This Skill Does

Guides cross-study single-cell RNA-seq meta-analysis -- combining datasets from multiple donors, labs and platforms into a unified cell atlas with batch correction, label transfer, and reproducibility assessment. Follows the Mawla & Huising 2019 framework for detection-limit-aware interpretation and cross-study marker validation.

## When to Use This

- You need to answer "what cell types exist in my tissue and what genes define them?" using data from multiple studies.
- You are building a tissue-level cell atlas by integrating single-cell or single-nucleus RNA-seq across donors, labs, and platforms.
- You want to assess which marker genes are reproducible across independent datasets versus study-specific artifacts.

## Example Session

A researcher builds a human pancreas cell atlas from the single-nucleus RNA-seq donors on ENCODE, as the ENCODE component of a meta-analysis with published islet studies.

### Step 1: Find and Quality-Gate Single-Cell Experiments

ENCODE has no pancreas experiments under `scRNA-seq`; its pancreas single-cell data is single-nucleus:

```
encode_search_experiments(assay_title="snRNA-seq", organ="pancreas", limit=100)
encode_get_experiment(accession="ENCSR478FQR")
```

| Donor | Accession | Nuclei (est.) | Median genes/nucleus | Median UMI/nucleus | Uniquely mapped |
|---|---|---|---|---|---|
| male, 26 y | ENCSR261BXB | 16,861 | 1,296 | 2,038 | 77.75% |
| female, 47 y | ENCSR478FQR | 5,748 | 1,547 | 3,546 | 81.21% |
| female, 16 y | ENCSR281NBH | 7,117 | 1,758 | 3,348 | 81.91% |
| female, 59 y | ENCSR472RRP | 12,431 | 1,651 | 3,387 | 90.06% |
| female, 41 y | ENCSR445LCA | 16,891 | 1,505 | 2,585 | 88.01% |
| female, 61 y | ENCSR684KYI | 8,071 | 2,229 | 4,195 | 90.15% |

Six donors, one lab (Michael Snyder, Stanford), one platform (10x Genomics Chromium, nuclei) and one processing pipeline, 67,119 nuclei in total; the metrics are the portal's STARsolo and STAR quality metrics. No experiment has an ERROR or NOT_COMPLIANT audit; each has one WARNING (mixed read lengths). All pass the droplet thresholds for genes and UMIs per cell. ENCSR261BXB is below the 80% mapping-rate guide but well above the 60% red flag, so keep it and note it. The portal reports no mitochondrial fraction; compute it after download. Because all six share a lab and platform, donor is the batch variable here; published islet studies (found with geo-connector) add the lab and platform differences the cross-study step tests.

```
encode_track_experiment(accession="ENCSR478FQR", notes="scRNA meta-analysis, pancreas")
```

Repeat for the other five donors.

### Step 2: Download Count Matrices

```
encode_list_files(experiment_accession="ENCSR478FQR", output_type="sparse gene count matrix of unique reads", assembly="GRCh38")
```

```json
{
  "files": [
    {"accession": "ENCFF906UPF", "output_type": "sparse gene count matrix of unique reads", "file_format": "tar", "assembly": "GRCh38", "file_size": 30997562, "file_size_human": "29.6 MB", "preferred_default": false, "status": "released"}
  ],
  "total": 1,
  "has_more": false,
  "next_offset": null
}
```

The other donors' matrices are ENCFF891KNV, ENCFF480YUM, ENCFF898HAT, ENCFF533GTN and ENCFF128EVP. Do not filter with `preferred_default=True`: the preferred-default file is the `... of all reads` matrix, which also counts multi-mapping reads. No human experiment on ENCODE has an h5ad file.

```
encode_download_files(
    file_accessions=["ENCFF891KNV", "ENCFF906UPF", "ENCFF480YUM", "ENCFF898HAT", "ENCFF533GTN", "ENCFF128EVP"],
    download_dir="/data/pancreas_scrna_meta/", organize_by="experiment"
)
```

All files GRCh38, MD5-verified. Each tar archive holds a sparse matrix with its barcode and gene lists.

### Step 3: Integrate with Harmony

Following Tran et al. 2020, Harmony is the recommended first choice -- fast, robust across platform types. Alternatives: scVI (best unsupervised per Luecken et al. 2022 benchmark), scANVI (semi-supervised when partial labels exist), Seurat CCA/rPCA.

Pre-integration per dataset: filter cells (nGene > 200, mito% < 20%), remove ambient RNA with CellBender (on the unfiltered matrices), remove doublets with Scrublet, normalize with scran pooling, select 3,000 HVGs.

```python
import scanpy as sc, scanpy.external as sce

adata = sc.concat(donors, label="donor", keys=["ENCSR261BXB", "ENCSR478FQR", "ENCSR281NBH", "ENCSR472RRP", "ENCSR445LCA", "ENCSR684KYI"])
sc.pp.highly_variable_genes(adata, n_top_genes=3000, batch_key="donor")
sc.tl.pca(adata)
sce.pp.harmony_integrate(adata, key="donor")
sc.pp.neighbors(adata, use_rep="X_pca_harmony")
sc.tl.leiden(adata, resolution=0.6)
```

When published studies are added, use study (and donor within study) as the batch key. Verify clusters reflect biology, not batch. Known pancreas cell types -- acinar (PRSS1), ductal (KRT19), beta (INS), alpha (GCG), delta (SST) -- should each form clusters containing nuclei from every donor. Whole-pancreas nuclei are mostly exocrine, so the endocrine clusters are small.

### Step 4: Reproducibility Assessment (Mawla & Huising 2019)

Identify marker genes per cell type within each study independently, then intersect. Report, for each cell type, how many markers were found in only one study, in some, and in all of them. Genes found in every study are high-confidence markers; study-specific markers are more likely detection-limit artifacts than biology.

Cross-contamination check: detection of GCG in beta-cell clusters (or INS in alpha-cell clusters) at a level within the 0.26-2.44% ambient RNA range (Macosko et al. 2015) cannot be taken as evidence of bihormonal cells.

### Step 5: Pseudobulk Differential Expression

For condition comparisons, aggregate cells per donor and use DESeq2, edgeR, or limma-voom (Squair et al. 2021). Single-cell-level tests (Wilcoxon, MAST) inflate p-values by treating cells as independent observations. Require a minimum of 10 cells per cell type per donor for each pseudobulk sample.

### Step 6: Log Provenance

```
encode_log_derived_file(
    file_path="/data/pancreas_scrna_meta/integrated_pancreas_atlas.h5ad",
    source_accessions=["ENCSR261BXB", "ENCSR478FQR", "ENCSR281NBH", "ENCSR472RRP", "ENCSR445LCA", "ENCSR684KYI"],
    description="Integrated pancreas snRNA-seq atlas, 6 ENCODE donors",
    file_type="integrated_atlas",
    tool_used="Scanpy + Harmony (harmonypy)",
    parameters="HVGs=3000, harmony_key=donor, leiden_resolution=0.6, CellBender ambient removal"
)
```

## Key Principles

- **Reproducibility over novelty.** A gene found in one study is a hypothesis. A gene found in all studies is a marker. Cross-study intersection is the minimum standard for claiming cell type identity genes.
- **Detection is not expression.** Most genes in scRNA-seq operate at or below the detection limit. Zero values are ambiguous -- dropout or true absence. Never interpret zeros as biological negatives without TIN or abundance context.
- **Pseudobulk for DE, always.** Aggregate to donor level and use DESeq2, edgeR, or limma-voom. Never treat individual cells as independent observations.
- **Ambient RNA contaminates.** Highly abundant transcripts (INS, GCG, ALB) leak into other cell types at 0.26-2.44% of reads. Cross-detection below this threshold is not evidence of co-expression.

## Related Skills

- **single-cell-encode** -- Finding and downloading ENCODE single-cell datasets before integration.
- **geo-connector** -- Finding published single-cell datasets to add as further studies.
- **multi-omics-integration** -- Combine the scRNA-seq atlas with ENCODE epigenomic layers (ATAC-seq, histone marks).
- **cellxgene-context** -- Validate the integrated atlas against CellxGene Census expression data.
- **quality-assessment** -- Evaluate ENCODE experiment quality metrics during the QC-gating step.
- **data-provenance** -- Generate a publication-ready methods section from the logged provenance chain.

---

*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
