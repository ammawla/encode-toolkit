---
name: gwas-catalog
description: "Guide for integrating NHGRI-EBI GWAS Catalog associations with ENCODE regulatory data. Use when users need to find GWAS variants in ENCODE peaks, connect ENCODE regulatory elements to trait associations, or prioritize candidate functional variants using ENCODE annotations (research annotation, not clinical risk prediction or medical advice). Trigger on: GWAS Catalog, GWAS variants in ENCODE peaks, GWAS lead SNPs or LD proxies in ENCODE regulatory elements."
---

# Integrating NHGRI-EBI GWAS Catalog with ENCODE Regulatory Data

## When to Use

- User wants to intersect ENCODE regulatory elements with GWAS-associated variants
- User asks about "GWAS", "genome-wide association", "disease variants", or "trait-associated SNPs"
- User needs to find which GWAS hits overlap enhancers, promoters, or TF binding sites
- User wants to prioritize GWAS loci by functional annotation from ENCODE data
- Example queries: "find GWAS variants in my H3K27ac peaks", "which diabetes GWAS hits overlap pancreas enhancers?", "annotate GWAS loci with ENCODE regulatory marks"

Connect genome-wide association study findings with ENCODE functional annotations to identify which regulatory elements harbor disease-associated variants and prioritize causal mechanisms for non-coding GWAS hits.

## Scientific Rationale

**The question**: "Which of the disease-associated variants from GWAS fall within active regulatory elements, and what can ENCODE tell us about their functional impact?"

The GWAS Catalog (maintained by NHGRI-EBI) contains over 1 million variant-trait associations from more than 200,000 GWAS. The central challenge of post-GWAS analysis is that >90% of these associations point to non-coding regions of the genome. ENCODE provides the essential functional annotation layer: if a GWAS variant falls within an active enhancer in disease-relevant tissue, that enhancer becomes a candidate causal mechanism.

This was first demonstrated systematically by Maurano et al. (2012, Science), who showed that disease-associated variants are enriched in DNase I hypersensitive sites (DHSs), and that the cell-type specificity of the DHS predicts the relevant disease tissue. This foundational insight drives the entire GWAS-ENCODE integration framework.

### Scale of the Problem

- GWAS Catalog: 1,000,000+ associations, 100,000+ unique variants, 5,000+ traits
- ENCODE cCREs: 926,535 regulatory elements covering 7.9% of the genome
- Overlap expectation: ~8% of random variants would overlap a cCRE by chance
- Observed enrichment: GWAS variants show 2-5x enrichment in regulatory elements (higher for tissue-matched elements)

## Key Literature

- **Sollis et al. 2023** "The NHGRI-EBI GWAS Catalog: knowledgebase and deposition resource" (Nucleic Acids Research). The current GWAS Catalog publication describing the REST API, summary statistics hosting, and expanded annotation pipeline. [DOI: 10.1093/nar/gkac1010](https://doi.org/10.1093/nar/gkac1010)
- **Buniello et al. 2019** "The NHGRI-EBI GWAS Catalog of published genome-wide association studies, targeted arrays and summary statistics 2019" (Nucleic Acids Research, ~3,500 citations). The widely-cited GWAS Catalog reference describing curation standards and EFO-based trait mapping. [DOI: 10.1093/nar/gky1120](https://doi.org/10.1093/nar/gky1120)
- **Maurano et al. 2012** "Systematic localization of common disease-associated variation in regulatory DNA" (Science, ~3,000 citations). The foundational demonstration that GWAS variants concentrate in DNase I hypersensitive sites, with cell-type-specific enrichment predicting disease-relevant tissues. Enabled de novo identification of pathogenic cell types from variant sets. [DOI: 10.1126/science.1222794](https://doi.org/10.1126/science.1222794)
- **ENCODE Project Consortium 2020** (Nature, ~1,656 citations). Registry of 926,535 human cCREs that provides the regulatory annotation layer for GWAS variant interpretation. [DOI: 10.1038/s41586-020-2493-4](https://doi.org/10.1038/s41586-020-2493-4)
- **Finucane et al. 2015** (Nature Genetics, ~2,253 citations). Stratified LD Score Regression (S-LDSC) for partitioning heritability into ENCODE-defined functional categories. [DOI: 10.1038/ng.3404](https://doi.org/10.1038/ng.3404)
- **Nasser et al. 2021** (Nature, ~468 citations). ABC model linked 5,036 GWAS signals to 2,249 genes using ENCODE data. [DOI: 10.1038/s41586-021-03446-x](https://doi.org/10.1038/s41586-021-03446-x)

## GWAS Catalog REST API Reference

**Base URL**: `https://www.ebi.ac.uk/gwas/rest/api/v2`

No authentication required. Responses are JSON (HAL format) with snake_case field names. The legacy v1 API (`/gwas/rest/api/` without `v2`, with camelCase paths such as `/singleNucleotidePolymorphisms`) has been retired and answers HTTP 410 Gone; use only the v2 API.

### Key Endpoints

| Endpoint | Purpose | Parameters |
|---------|---------|-----------|
| `/single-nucleotide-polymorphisms/{rs_id}` | Variant details (GRCh38 location, mapped genes) | rs_id (e.g., rs7903146) |
| `/associations?rs_id={rs_id}` | Associations for a variant | rs_id |
| `/associations?efo_id={id}` | Associations for a trait | EFO/MONDO ID |
| `/associations?accession_id={id}` | Associations from a study | Study accession (GCST...) |
| `/associations?pubmed_id={pmid}` | Associations from a publication | PubMed ID |
| `/studies?efo_id={id}` | Studies mapped to a trait | EFO/MONDO ID |
| `/studies?disease_trait={text}` | Studies by reported trait label | Trait string |
| `/studies/{accession_id}` | Study details | Study accession (GCST...) |
| `/efo-traits?efo_trait={text}` | Find trait IDs by name | Free text |
| `/efo-traits/{efo_id}` | Trait details | EFO/MONDO ID |

The API ignores parameter names it does not recognise and then returns the whole catalog (over 1 million associations), so check `page.totalElements` after writing a new query. There is no p-value filter parameter: apply the p < 5e-8 cut on the client (Step 2).

### Pagination and Rate Limits

- `?page=0&size=20` (default page size is 20). `size=500` works; larger pages can time out. Read `page.totalPages` and request each page.
- Association pages are slow: a 500-record page takes about 30-40 s. For trait-wide sets of thousands of associations, use the bulk download below.
- The v2 API allows 15 requests per second. Back off and retry on HTTP 429.

The code in this skill uses these two helpers:

```python
import time

import requests

GWAS_API = "https://www.ebi.ac.uk/gwas/rest/api/v2"


def gwas_get(path, params=None, retries=5):
    """GET a GWAS Catalog v2 endpoint, retrying with backoff on HTTP 429."""
    for attempt in range(retries):
        response = requests.get(f"{GWAS_API}/{path}", params=params, timeout=120)
        if response.status_code != 429:
            response.raise_for_status()
            return response.json()
        time.sleep(2**attempt)
    response.raise_for_status()


def gwas_get_all(path, params, key):
    """Read every page of a list endpoint; key is the _embedded name, e.g. 'associations'."""
    items, page = [], 0
    while True:
        data = gwas_get(path, {**params, "size": 500, "page": page})
        items.extend(data.get("_embedded", {}).get(key, []))
        page += 1
        if page >= data["page"]["totalPages"]:
            return items
```

### Bulk Downloads

For genome-wide analysis, use the GWAS Catalog downloads (faster than the API):
- All associations (zipped TSV): `https://ftp.ebi.ac.uk/pub/databases/gwas/releases/latest/gwas-catalog-associations_ontology-annotated-full.zip`
- All download files and their column definitions: `https://www.ebi.ac.uk/gwas/docs/file-downloads`
- Format: TSV with columns for variant, trait, p-value, OR/beta, study, etc.

## Step 1: Define the Disease/Trait and Relevant Tissues

### Query GWAS Catalog for a Trait

```python
# Search by the reported trait label. This matches the label itself:
# "Type 2 diabetes (adjusted for BMI)" studies are not returned. Use efo_id for ontology queries.
trait = "type 2 diabetes"
data = gwas_get("studies", {"disease_trait": trait})
studies = data.get("_embedded", {}).get("studies", [])

print(f"Found {data['page']['totalElements']} GWAS studies for '{trait}'")
for study in studies[:5]:
    print(f"  {study['accession_id']}: {study['disease_trait']} (PMID {study['pubmed_id']})")
```

### Use Ontology IDs for Standardized Trait Queries

The Catalog maps traits to the Experimental Factor Ontology (EFO), which imports MONDO for most diseases, so disease IDs are usually `MONDO_...`. Retired EFO disease IDs such as `EFO_0001360` (type 2 diabetes) return 404 from `/efo-traits/{id}` and no associations. Look IDs up with `/efo-traits?efo_trait=<text>`.

| Common Trait | Ontology ID (EFO/MONDO) | Ontology Term |
|-------------|--------|----------|
| Type 2 diabetes | MONDO_0005148 | type 2 diabetes mellitus |
| Breast cancer | MONDO_0004989 | breast carcinoma |
| Alzheimer's disease | MONDO_0004975 | Alzheimer disease |
| Crohn's disease | MONDO_0005011 | Crohn disease |
| Coronary artery disease | MONDO_0005010 | coronary artery disorder |
| Schizophrenia | MONDO_0005090 | schizophrenia |

```python
# Find the trait ID, then query by ID (more precise than free text)
matches = gwas_get("efo-traits", {"efo_trait": "type 2 diabetes"})
for t in matches.get("_embedded", {}).get("efo_traits", []):
    print(t["efo_id"], t["efo_trait"])  # includes MONDO_0005148 type 2 diabetes mellitus

efo_id = "MONDO_0005148"
data = gwas_get("associations", {"efo_id": efo_id, "size": 1})
print(f"{data['page']['totalElements']} associations for {efo_id}")
# All of them: gwas_get_all("associations", {"efo_id": efo_id}, "associations").
# A trait with thousands of associations takes 10+ minutes through the API; the bulk download is faster.
```

### Map Trait to ENCODE Tissues

Following the Maurano 2012 framework — disease-associated variants are enriched in tissue-specific regulatory elements:

| Disease Category | Expected Enriched ENCODE Tissues |
|-----------------|--------------------------------|
| Type 2 diabetes | Pancreatic islets, liver, adipose, skeletal muscle |
| Autoimmune diseases | Immune cells (T/B cells, monocytes), thymus |
| Neuropsychiatric | Brain (cortex, hippocampus), neurons |
| Cardiovascular | Heart, blood vessels, blood |
| Liver disease | Liver, hepatocytes (HepG2) |
| Inflammatory bowel | Intestine, colon, immune cells |
| Cancer | Tissue of origin + immune microenvironment |

```
# Check ENCODE data availability for disease-relevant tissue
encode_get_facets(organ="pancreas")
encode_get_facets(organ="liver")
```

## Step 2: Retrieve GWAS Variants

### Get Associations for a Variant

```python
def get_gwas_associations(rs_id):
    """Get all GWAS associations for a variant."""
    return gwas_get_all("associations", {"rs_id": rs_id}, "associations")

# Example: rs7903146 (strongest T2D variant, in TCF7L2)
associations = get_gwas_associations("rs7903146")
print(f"{len(associations)} associations for rs7903146")
for assoc in associations[:10]:
    trait = assoc["efo_traits"][0]["efo_trait"] if assoc["efo_traits"] else "Unknown"
    # p_value is 0.0 when p is below float range (e.g. 6e-447); mantissa/exponent keep the reported value
    pval = f"{assoc['pvalue_mantissa']}e{assoc['pvalue_exponent']}"
    print(f"  Trait: {trait}, p-value: {pval}, study: {assoc['accession_id']}")
```

### Get All Variants for a Study

```python
def get_study_associations(study_id):
    """Get all associations from a GWAS study."""
    return gwas_get_all("associations", {"accession_id": study_id}, "associations")

# Example: Mahajan et al. 2018 T2D GWAS (PMID 30297969)
associations = get_study_associations("GCST009379")
```

### Extract Variant Coordinates

Each v2 association carries its variant's GRCh38 position in `locations` (e.g. `"10:112998590"`), so no per-SNP request is needed. Variants the Catalog could not map (IDs such as `chr22:48885287` instead of an rsID) have an empty `locations` list. The function skips them and counts them:

```python
def associations_to_bed(associations, p_max=5e-8):
    """Convert v2 associations to unique GRCh38 BED lines (0-based start).

    Keeps associations with p < p_max. Returns (bed_lines, skipped), where skipped
    counts associations with no mapped location or with more than one SNP.
    """
    bed_lines, seen, skipped = [], set(), 0
    for assoc in associations:
        if assoc["p_value"] >= p_max:
            continue
        snps = assoc.get("snp_allele") or []
        locations = assoc.get("locations") or []
        if len(snps) != 1 or len(locations) != 1:
            skipped += 1  # unmapped variant, or multi-SNP haplotype/interaction
            continue
        chrom, pos = locations[0].split(":")
        line = f"chr{chrom}\t{int(pos) - 1}\t{pos}\t{snps[0]['rs_id']}"
        if line not in seen:
            seen.add(line)
            bed_lines.append(line)
    return bed_lines, skipped


bed_lines, skipped = associations_to_bed(associations)
print(f"{len(bed_lines)} genome-wide significant variants; {skipped} associations skipped")
```

## Step 3: LD Expansion

**Critical**: GWAS lead SNPs are NOT necessarily causal. The causal variant is often a different SNP in linkage disequilibrium (LD).

### When to Expand

| Input | LD Expansion Needed? |
|-------|---------------------|
| GWAS Catalog lead SNPs | YES — expand to r2 >= 0.8 proxies |
| Fine-mapped credible sets (SuSiE, FINEMAP) | NO — already LD-aware |
| Single candidate variant | NO — annotate directly |

### LD Expansion Tools

- **LDlink** (NIH): `https://ldlink.nih.gov/?tab=ldproxy` — Web and API
  - API: `https://ldlink.nih.gov/LDlinkRest/ldproxy?var={rsId}&pop={population}&r2_d=r2&genome_build=grch38&token={token}`
  - Requires free API token
  - Returns GRCh37 coordinates unless `genome_build=grch38` is set
- **1000 Genomes**: Reference panel for LD calculation
- **PLINK**: `plink --bfile {reference_panel} --r2 --ld-snp {rsId} --ld-window-kb 1000 --ld-window 99999 --ld-window-r2 0.8 --out {rsId}_proxies`
  - Needs a population-matched genotype reference in PLINK format (e.g. 1000 Genomes EUR); `--ld-snp` and `--ld-window-r2` only modify `--r2`
  - The output uses the panel's coordinates: use a GRCh38 panel or lift the proxies over

### Population-Specific LD

Always use the appropriate ancestry population:

| Population | Code | Use When |
|-----------|------|---------|
| European | EUR | Most GWAS to date |
| East Asian | EAS | EAS-specific GWAS |
| African | AFR | AFR-specific or trans-ethnic |
| South Asian | SAS | SAS-specific GWAS |
| All | ALL | Trans-ethnic or unknown |

## Step 4: Intersect GWAS Variants with ENCODE Peaks

### Retrieve ENCODE Peak Files

```
# Chromatin accessibility
encode_search_experiments(assay_title="ATAC-seq", organ="pancreas", biosample_type="tissue")
encode_search_experiments(assay_title="DNase-seq", organ="pancreas", biosample_type="tissue")

# Active regulatory marks
encode_search_experiments(assay_title="Histone ChIP-seq", target="H3K27ac", organ="pancreas")
encode_search_experiments(assay_title="Histone ChIP-seq", target="H3K4me3", organ="pancreas")

# TF binding
encode_search_experiments(assay_title="TF ChIP-seq", organ="pancreas")

# Get peak files (GRCh38). The peak output_type differs by assay:
#   TF ChIP-seq           -> "IDR thresholded peaks"
#   ATAC-seq              -> "pseudoreplicated peaks" or "replicated peaks" are preferred_default (IDR thresholded peaks exist but are never the default)
#   Histone ChIP-seq      -> "replicated peaks" or "pseudoreplicated peaks" (ENCODE4 runs default to pseudoreplicated)
#   DNase-seq             -> "peaks"
# DNase-seq has no "IDR thresholded peaks" files and Histone ChIP-seq almost none.
encode_list_files(experiment_accession="ENCSR...", file_format="bed", output_type="IDR thresholded peaks", assembly="GRCh38", preferred_default=True)    # TF ChIP-seq
encode_list_files(experiment_accession="ENCSR...", file_format="bed", output_type="pseudoreplicated peaks", assembly="GRCh38", preferred_default=True)   # Histone ChIP-seq, ATAC-seq
encode_list_files(experiment_accession="ENCSR...", file_format="bed", output_type="replicated peaks", assembly="GRCh38", preferred_default=True)         # Histone ChIP-seq, ATAC-seq, if the call above returns nothing
encode_list_files(experiment_accession="ENCSR...", file_format="bed", output_type="peaks", assembly="GRCh38", preferred_default=True)                    # DNase-seq
```

### bedtools Intersection

```bash
# Create BED file from GWAS variants (with LD proxies)
# gwas_variants_ld.bed: chr start end rsId pvalue trait

# Intersect with ENCODE peaks
bedtools intersect \
    -a gwas_variants_ld.bed \
    -b encode_h3k27ac_peaks.bed \
    -wa -wb \
    > gwas_in_enhancers.bed

bedtools intersect \
    -a gwas_variants_ld.bed \
    -b encode_atac_peaks.bed \
    -wa -wb \
    > gwas_in_accessible.bed

bedtools intersect \
    -a gwas_variants_ld.bed \
    -b encode_ctcf_peaks.bed \
    -wa -wb \
    > gwas_in_ctcf.bed
```

### Enrichment Calculation

```python
# Simple enrichment: observed vs. expected overlap
total_variants = 1000
variants_in_peaks = 150
genome_fraction_in_peaks = 0.02  # 2% of genome covered by peaks

expected = total_variants * genome_fraction_in_peaks
enrichment = variants_in_peaks / expected
print(f"Enrichment: {enrichment:.1f}x (observed={variants_in_peaks}, expected={expected:.0f})")
```

For rigorous enrichment testing, use S-LDSC (Finucane et al. 2015) or GARFIELD (Iotchkova et al. 2019) as described in the `variant-annotation` skill.

## Step 5: Classify Regulatory Impact

For each GWAS variant in an ENCODE peak, classify the regulatory mechanism:

### The Maurano 2012 Framework

1. **Identify the DHS/ATAC peak** — confirms the region is accessible in disease tissue
2. **Classify the element type** — H3K27ac (enhancer/promoter), H3K4me3 (promoter), CTCF (insulator)
3. **Determine tissue specificity** — tissue-specific elements are more likely causal
4. **Link to target gene** — Hi-C, ABC model, eQTL colocalization

### Regulatory Impact Table

| GWAS Variant in... | ENCODE Evidence | Priority |
|-------------------|----------------|---------|
| Tissue-specific active enhancer (H3K27ac+, tissue-restricted) | Variant disrupts tissue-specific regulatory element | Highest |
| Tissue-specific ATAC peak (no histone marks) | Accessible region, possibly regulatory | High |
| Active promoter (H3K4me3+) near GWAS gene | Variant may affect transcription initiation | High |
| CTCF binding site at TAD boundary | Variant may disrupt chromatin insulation | High |
| Broadly active enhancer (many tissues) | Less tissue-specific, but still functional | Moderate |
| No ENCODE overlap in disease tissue | Variant may act in untested cell type or be non-causal | Low |

## Step 6: Variant-to-Gene Linking

The nearest gene to a GWAS variant is the correct target only ~50-60% of the time. Use ENCODE data for better gene assignment:

### ABC Model (Nasser et al. 2021)

Activity-By-Contact predictions link enhancers to genes using ENCODE ATAC-seq + H3K27ac + Hi-C:
- Pre-computed for 131 cell types
- Download from: https://www.engreitzlab.org/abc/
- Linked 5,036 GWAS signals to 2,249 target genes

### Hi-C Contact Maps

```
encode_search_experiments(assay_title="intact Hi-C", organ="pancreas")
```

ENCODE's Hi-C data are mostly "intact Hi-C"; "in situ Hi-C", "dilution Hi-C", "Hi-C" and "capture Hi-C" are separate, smaller assay titles. For pancreas the call returns 5 intact Hi-C experiments (4 pancreas tissue, 1 Panc1); there is no islet (endocrine pancreas) Hi-C. Check whether the variant-containing enhancer physically contacts a gene promoter.

### eQTL Colocalization

Cross-reference with GTEx eQTLs to identify the gene regulated by the GWAS variant. See `gtex-expression` skill for API details.

## Step 7: Log Provenance

```
encode_track_experiment(accession="ENCSR...", notes="GWAS-ENCODE overlay for T2D")

encode_log_derived_file(
    file_path="/path/to/gwas_encode_intersection.tsv",
    source_accessions=["ENCSR...", "ENCSR...", "ENCSR..."],
    description="Intersection of T2D GWAS variants (Mahajan 2018, LD r2>0.8 EUR) with ENCODE H3K27ac and ATAC-seq peaks in pancreas",
    file_type="variant_annotation",
    tool_used="bedtools intersect + GWAS Catalog REST API v2 + LDlink",
    parameters="GRCh38, genome-wide significant (p<5e-8), ATAC-seq pseudoreplicated peaks, H3K27ac pseudoreplicated peaks, EUR LD r2>0.8"
)

encode_link_reference(
    experiment_accession="ENCSR...",
    reference_type="pmid",
    reference_id="30297969",
    description="Mahajan et al. 2018 T2D GWAS providing variant set"
)
```

## Pitfalls and Caveats

### 1. Lead SNP Is Not Causal Variant
The GWAS Catalog reports lead SNPs (strongest statistical signal per locus). The causal variant is often a different SNP in LD. Always expand to LD proxies (r2 >= 0.8) before intersecting with ENCODE peaks. Fine-mapped credible sets (SuSiE, FINEMAP) bypass this issue.

### 2. P-Value Thresholds
Genome-wide significance is p < 5 x 10^-8. Suggestive significance (p < 1 x 10^-5) may be included in some GWAS Catalog entries. For regulatory annotation, focus on genome-wide significant variants unless the user specifically requests suggestive hits. Sub-threshold variants have higher false-positive rates.

### 3. Population Specificity
LD patterns differ substantially by ancestry. A lead SNP in a European GWAS may not tag the same LD block in African or East Asian populations. Always use population-matched LD reference panels. Trans-ethnic fine-mapping can narrow credible sets by exploiting LD differences.

### 4. Trait Ontology Mapping
The GWAS Catalog uses EFO (Experimental Factor Ontology, which imports MONDO disease terms) for trait standardization. Free-text trait names in the API may not match exactly. Use ontology IDs (EFO/MONDO) for precise queries, and look them up with `/efo-traits?efo_trait=<text>`: retired EFO IDs return 404 and no associations. The mapping between disease traits and ENCODE tissue/biosample terms requires manual curation.

### 5. Assembly Consistency
The GWAS Catalog provides coordinates in GRCh38. Older GWAS studies may report hg19/GRCh37 positions. ENCODE peaks should be in GRCh38. Always verify assembly match. Use UCSC liftOver or CrossMap for coordinate conversion if needed. NEVER mix assemblies.

## Walkthrough: Connecting GWAS Variants to ENCODE Regulatory Elements

**Goal**: Identify GWAS-significant variants that fall within ENCODE-defined regulatory elements to prioritize causal non-coding variants for a disease of interest.
**Context**: Type 2 diabetes has hundreds of GWAS hits, most in non-coding regions. ENCODE maps which of these overlap active regulatory elements.

### Step 1: Find ENCODE regulatory data for pancreas

```
encode_search_experiments(assay_title="ATAC-seq", organ="pancreas", organism="Homo sapiens")
```

Expected output (two of the results; fields abridged):
```json
{
  "results": [
    {"accession": "ENCSR918TVE", "assay_title": "ATAC-seq", "biosample_summary": "Homo sapiens pancreas tissue female adult (47 years)", "replication_type": "unreplicated", "status": "released", "assembly": ["GRCh38"]},
    {"accession": "ENCSR591PIX", "assay_title": "ATAC-seq", "biosample_summary": "Homo sapiens Panc1", "replication_type": "isogenic", "status": "released", "assembly": ["GRCh38"]}
  ],
  "total": 10,
  "limit": 25,
  "offset": 0,
  "has_more": false,
  "next_offset": null
}
```

**Interpretation**: ENCODE has ATAC-seq for 9 pancreas tissue donors (whole pancreas or body of pancreas, each unreplicated) and the Panc1 cell line. It has no islet ATAC-seq: whole pancreas is mostly exocrine tissue, so beta-cell elements are diluted. For an islet layer, use the "endocrine pancreas" Histone ChIP-seq experiments (Code Example 2).

### Step 2: Download regulatory peak files

```
encode_list_files(experiment_accession="ENCSR918TVE", file_format="bed", assembly="GRCh38", preferred_default=True, status="released")
```

Expected output (fields abridged):
```json
{
  "files": [
    {"accession": "ENCFF707EUL", "output_type": "pseudoreplicated peaks", "file_format": "bed", "file_type": "bed narrowPeak", "assembly": "GRCh38", "file_size": 5043627, "file_size_human": "4.8 MB", "status": "released", "preferred_default": true}
  ],
  "total": 1,
  "has_more": false,
  "next_offset": null
}
```

The experiment is unreplicated, so its default peak file is "pseudoreplicated peaks". It also has an "IDR thresholded peaks" file (ENCFF176EOV) that is not the default. `status="released"` leaves out the revoked files of an earlier analysis.

### Step 3: Query GWAS Catalog for T2D associations

Using GWAS Catalog REST API v2 (via skill guidance):
```
GET https://www.ebi.ac.uk/gwas/rest/api/v2/associations?efo_id=MONDO_0005148&size=500
```

The API has no p-value filter. Read every page (`page.totalPages`; type 2 diabetes has thousands of associations, so the bulk download is faster) and keep p < 5e-8 on the client, as `associations_to_bed` does.

Expected key fields per association (the Mahajan et al. 2018 record for rs7903146; fields abridged):
```json
{
  "accession_id": "GCST009379",
  "pubmed_id": "30297969",
  "p_value": 0.0,
  "pvalue_mantissa": 6,
  "pvalue_exponent": -447,
  "risk_frequency": "0.295",
  "snp_allele": [{"rs_id": "rs7903146", "effect_allele": "T"}],
  "locations": ["10:112998590"],
  "mapped_genes": ["TCF7L2"],
  "efo_traits": [{"efo_id": "MONDO_0005148", "efo_trait": "type 2 diabetes mellitus"}]
}
```

`p_value` is 0.0 because 6e-447 is below float range; report p from `pvalue_mantissa` and `pvalue_exponent`. `locations` is GRCh38.

### Step 4: Intersect GWAS variants with ENCODE peaks

```bash
bedtools intersect -a t2d_gwas_variants.bed -b ENCFF707EUL.bed.gz -wa -wb > t2d_regulatory_variants.bed
```

**Interpretation**: GWAS variants overlapping pancreas ATAC-seq peaks are candidates for causal regulatory variants. Because whole-pancreas peaks are dominated by exocrine cells, also intersect with endocrine pancreas H3K27ac peaks: variants in endocrine-pancreas (but not other tissue) peaks suggest islet-restricted regulatory mechanisms for T2D.

### Step 5: Prioritize candidates with multi-evidence support

Rank variants by evidence layers:
1. GWAS significant (p < 5×10⁻⁸) ✓
2. In pancreas open chromatin (ATAC-seq peak) ✓
3. Near pancreas-expressed gene (GTEx) — check via **gtex-expression**
4. In endocrine pancreas H3K27ac-marked enhancer — check via **histone-aggregation**
5. ClinVar annotation — check via **clinvar-annotation**

### Integration with downstream skills
- ENCODE peaks from → **regulatory-elements** define regions to intersect with GWAS hits
- Overlapping variants feed into → **variant-annotation** for functional prediction
- Population frequencies from → **gnomad-variants** contextualize GWAS allele frequencies
- Expression effects checked via → **gtex-expression** eQTL data
- Clinical significance from → **clinvar-annotation** adds clinical interpretation

## Code Examples

### 1. Survey ENCODE data for GWAS-relevant tissues
```
encode_get_facets(assay_title="ATAC-seq", organism="Homo sapiens")
```

Expected output (top-level keys are ENCODE facet field names; one facet, top terms shown):
```json
{
  "biosample_ontology.organ_slims": [
    {"term": "blood", "count": 177},
    {"term": "bodily fluid", "count": 177},
    {"term": "heart", "count": 45},
    {"term": "epithelium", "count": 39},
    {"term": "intestine", "count": 31}
  ]
}
```

The same facet lists liver and pancreas with 10 experiments each. Facet counts include every status, not only released experiments.

### 2. Find histone mark data to layer on GWAS regions
```
encode_search_experiments(assay_title="Histone ChIP-seq", organ="pancreas", target="H3K27ac", organism="Homo sapiens")
```

Expected output (two of the results; fields abridged):
```json
{
  "results": [
    {"accession": "ENCSR492PXH", "assay_title": "Histone ChIP-seq", "target": "H3K27ac", "biosample_summary": "Homo sapiens endocrine pancreas tissue adult (59 years)"},
    {"accession": "ENCSR324JDC", "assay_title": "Histone ChIP-seq", "target": "H3K27ac", "biosample_summary": "Homo sapiens endocrine pancreas tissue male adult (45 years)"}
  ],
  "total": 13,
  "limit": 25,
  "offset": 0,
  "has_more": false,
  "next_offset": null
}
```

The 13 experiments come from pancreas, body of pancreas, endocrine pancreas and Panc1 samples. Add `biosample_term_name="endocrine pancreas"` for the 2 islet-enriched ones. They are unreplicated, so their peak files are "pseudoreplicated peaks".

### 3. Track experiments used for GWAS annotation
```
encode_track_experiment(accession="ENCSR918TVE", notes="Pancreas ATAC-seq for T2D GWAS variant annotation")
```

Expected output (`notes` is stored, not echoed — read it back with `encode_list_tracked`; software lists abridged):
```json
{
  "tracking": {"accession": "ENCSR918TVE", "action": "tracked"},
  "auto_linked_references": [{"type": "geo_accession", "id": "GSE170632"}],
  "publications_found": 0,
  "publications": [],
  "pipelines_found": 2,
  "pipelines": [
    {"title": "ENCODE4 v1.8.0 GRCh38", "version": "1.8.0", "software": [{"name": "Bowtie 2", "version": "2.2.9"}, {"name": "MACS", "version": "2.1.1"}], "status": "revoked"},
    {"title": "ENCODE4 v1.9.1 GRCh38", "version": "1.9.1", "software": [{"name": "Bowtie 2", "version": "2.2.9"}, {"name": "MACS", "version": "2.1.1"}], "status": "released"}
  ]
}
```

`auto_linked_references` appears when the experiment's ENCODE dbxrefs hold a GEO or PubMed ID that is not linked yet.

## Integration

| This skill produces... | Feed into... | Purpose |
|---|---|---|
| GWAS variant coordinates | **regulatory-elements** | Intersect trait variants with ENCODE cCREs |
| Trait-associated loci | **variant-annotation** | Comprehensive functional annotation of GWAS hits |
| Risk allele frequencies | **gnomad-variants** | Compare GWAS frequencies with population data |
| GWAS gene associations | **gtex-expression** | Validate expression of GWAS-implicated genes |
| Lead SNP + LD proxy coordinates | **peak-annotation** | Assign GWAS loci to target genes via peak overlap |
| Disease-trait mappings | **disease-research** | Connect ENCODE regulatory findings to disease phenotypes |
| GWAS variant BED files | **clinvar-annotation** | Cross-reference GWAS hits with clinical significance |
| Multi-trait variant overlaps | **visualization-workflow** | Generate Manhattan plots with regulatory annotation overlay |

## Presenting Results

### Summary Table

The rows below show the layout; the values are placeholders, not results.

| Locus | Lead SNP | p-value | Trait | LD Variants Tested | In ENCODE Peak | Element Type | Target Gene | Priority |
|-------|---------|---------|-------|-------------------|---------------|-------------|-------------|---------|
| 10q25 | rs7903146 | 2e-120 | T2D | 47 (r2>0.8) | rs7903146 (lead) | H3K27ac enhancer | TCF7L2 | Highest |
| 11p15 | rs2237892 | 5e-20 | T2D | 23 | rs2237895 (proxy) | ATAC-seq peak | KCNQ1 | High |

### Key Numbers to Report

- Total GWAS variants analyzed (lead + LD proxies)
- Fraction overlapping ENCODE regulatory elements (by element type)
- Enrichment over background (observed/expected)
- Number of tissue-specific elements harboring variants
- Variant-to-gene links established and method used
- Diseases/traits represented

## Related Skills

- `variant-annotation` — Full ENCODE variant annotation and prioritization workflow
- `clinvar-annotation` — Clinical significance of variants in ENCODE peaks
- `gnomad-variants` — Population frequency for GWAS variants
- `disease-research` — Disease-focused ENCODE analysis workflows
- `regulatory-elements` — Characterizing ENCODE regulatory elements at GWAS loci
- `gtex-expression` — eQTL colocalization and expression context for GWAS genes
- `publication-trust` — Verify literature claims backing analytical decisions

## For the request: "$ARGUMENTS"
