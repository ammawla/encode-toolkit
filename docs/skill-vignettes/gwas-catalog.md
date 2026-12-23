# GWAS Catalog -- Linking Disease Variants to ENCODE Regulatory Elements

> **Category:** External Databases | **Tools Used:** `encode_search_experiments`, `encode_list_files`, `encode_get_facets`, `encode_track_experiment`, `encode_log_derived_file`, `encode_link_reference` | **External API:** EBI GWAS Catalog REST API v2

## What This Skill Does

Queries the NHGRI-EBI GWAS Catalog to retrieve disease-associated variants, overlaps them with ENCODE regulatory elements in disease-relevant tissues, and links regulatory variants to target genes using Hi-C and chromatin accessibility data.

## When to Use This

- You have GWAS hits for a disease and need to know which fall in functional regulatory elements.
- You need to connect GWAS loci to target genes through enhancer-gene links (ABC model, Hi-C).

## Example Session

### Scientist's Request

> "I'm studying type 2 diabetes genetics. Can you find the top GWAS associations for T2D and show me which ones fall in ENCODE regulatory elements in pancreatic islets?"

### Step 1: Survey ENCODE Data for the Disease-Relevant Tissue

```
encode_get_facets(organ="pancreas", assay_title="Histone ChIP-seq")
```

The pancreas facets list 13 H3K27ac and 14 H3K4me3 experiments across pancreas, body of pancreas, endocrine pancreas and the Panc1 cell line. The islet-enriched "endocrine pancreas" samples account for 2 H3K27ac and 3 H3K4me3 experiments. ENCODE has ATAC-seq for 9 pancreas tissue donors (whole pancreas or body of pancreas) but none for islets or endocrine pancreas.

### Step 2: Query the GWAS Catalog for Type 2 Diabetes Loci

The Catalog maps type 2 diabetes to `MONDO_0005148` (the old `EFO_0001360` is retired). The v2 API has no p-value filter and pages its results (500 records per page works; larger pages can time out):

```python
import requests
efo_id = "MONDO_0005148"  # type 2 diabetes mellitus
url = "https://www.ebi.ac.uk/gwas/rest/api/v2/associations"
data = requests.get(url, params={"efo_id": efo_id, "size": 500, "page": 0}, timeout=120).json()
associations = data["_embedded"]["associations"]
print(data["page"]["totalElements"])  # 8,848 associations (September 2026), so read every page
```

For a trait this size, the skill's `gwas_get_all` helper or the bulk download is the practical route; keep p < 5e-8 on the client.

Three well-established T2D loci serve as test cases (positions GRCh38; p-value is the strongest type 2 diabetes association in the Catalog):

| Locus | Lead SNP | Gene | Chromosome | p-value (study) | Risk Allele |
|---|---|---|---|---|---|
| 10q25.2 | rs7903146 | TCF7L2 | chr10:112,998,590 | 3e-1315 (GCST90492734) | T |
| 11p15.1 | rs5219 | KCNJ11 | chr11:17,388,025 | 3e-48 (GCST010555) | T |
| 8q24.11 | rs13266634 | SLC30A8 | chr8:117,172,544 | 2e-219 (GCST90492734) | C |

### Step 3: Retrieve ENCODE Peak Files for Islet Regulatory Elements

Pull H3K27ac (enhancers) from endocrine pancreas and ATAC-seq (accessibility) from pancreas tissue, in GRCh38. The endocrine pancreas H3K27ac experiments are unreplicated Histone ChIP-seq, so their peak files are "pseudoreplicated peaks" (Histone ChIP-seq has almost no "IDR thresholded peaks" files).

```
encode_search_experiments(
  assay_title="Histone ChIP-seq", organ="pancreas",
  biosample_term_name="endocrine pancreas", target="H3K27ac", status="released"
)
encode_list_files(
  experiment_accession="ENCSR324JDC", file_format="bed",
  output_type="pseudoreplicated peaks", assembly="GRCh38", status="released"
)
```

The search returns ENCSR492PXH and ENCSR324JDC; the file call returns ENCFF659NCA. Repeat the search with `assay_title="ATAC-seq"` and no `biosample_term_name` or `target` for the accessibility layer; for ENCSR918TVE, `preferred_default=True, status="released"` returns its pseudoreplicated peaks, ENCFF707EUL. These ATAC-seq peaks come from whole pancreas, which is mostly exocrine tissue.

### Step 4: Intersect GWAS Variants with ENCODE Peaks

Overlap T2D variant coordinates with islet regulatory elements:

```bash
bedtools intersect -a t2d_gwas_variants.bed -b ENCFF659NCA.bed.gz -wa -wb > t2d_in_enhancers.bed
bedtools intersect -a t2d_gwas_variants.bed -b ENCFF707EUL.bed.gz -wa -wb > t2d_in_accessible.bed
```

### Step 5: Interpret the Overlap Results

Whether each variant overlaps a peak comes from `t2d_in_enhancers.bed` and `t2d_in_accessible.bed`; the table shows what an overlap means for each variant rather than a computed result.

| Lead SNP | Gene | Variant Class | If in endocrine pancreas H3K27ac / pancreas ATAC peak | Priority |
|---|---|---|---|---|
| rs7903146 | TCF7L2 | Intronic, non-coding | Candidate regulatory mechanism; islet open chromatin at this SNP, with higher enhancer activity for the T risk allele, was reported by Gaulton et al. 2010 | Highest |
| rs5219 | KCNJ11 | Missense coding variant (E23K) | An overlap does not change the likely mechanism, which is the protein change | Low (coding) |
| rs13266634 | SLC30A8 | Missense coding variant (R325W) | An overlap does not change the likely mechanism, which is the zinc transporter change | Low (coding) |

A non-coding variant such as rs7903146 in an endocrine-pancreas enhancer and an open chromatin peak points to a regulatory mechanism. For the KCNJ11 and SLC30A8 coding variants the protein change is the leading explanation, which is why ENCODE overlay is most informative for non-coding GWAS hits.

### Step 6: Link the Regulatory Variant to Its Target Gene

The nearest gene to a GWAS variant is often not its target. Check the rs7903146 enhancer against ENCODE Hi-C and the ABC model (Nasser et al. 2021):

```
encode_search_experiments(assay_title="intact Hi-C", organ="pancreas")
```

ENCODE's Hi-C data are mostly "intact Hi-C" (the other titles, "in situ Hi-C", "dilution Hi-C", "Hi-C" and "capture Hi-C", are smaller). This call returns 5 experiments: 4 pancreas tissue and 1 Panc1, none from islets. Look for contacts or ABC links between the rs7903146-containing enhancer and the TCF7L2 promoter, and cross-reference with GTEx pancreas eQTLs via `gtex-expression` for additional support.

### Step 7: Log Provenance

```
encode_track_experiment(accession="ENCSR324JDC", notes="Endocrine pancreas H3K27ac peaks used for T2D GWAS overlay")
encode_log_derived_file(
  file_path="/data/t2d_gwas_encode_overlay.tsv",
  source_accessions=["ENCSR324JDC", "ENCSR918TVE"],
  description="T2D GWAS variants (MONDO_0005148) overlapped with endocrine pancreas H3K27ac and pancreas ATAC-seq peaks",
  tool_used="bedtools intersect + GWAS Catalog REST API v2",
  parameters="GRCh38, p<5e-8, H3K27ac pseudoreplicated peaks ENCFF659NCA, ATAC-seq pseudoreplicated peaks ENCFF707EUL"
)
encode_link_reference(
  experiment_accession="ENCSR324JDC", reference_type="other",
  reference_id="MONDO_0005148", description="GWAS Catalog T2D trait used for variant overlay"
)
```

## Related Skills

- **variant-annotation** -- Full variant prioritization with ENCODE regulatory annotations.
- **clinvar-annotation** -- Clinical significance of GWAS variants in ENCODE peaks.
- **gtex-expression** -- eQTL colocalization to validate variant-to-gene assignments.
- **regulatory-elements** -- Characterize enhancers/promoters/insulators at GWAS loci.
- **disease-research** -- Broader disease-focused ENCODE analysis beyond GWAS.
- **publication-trust** -- Verify literature claims backing the analytical framework.

---

*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
