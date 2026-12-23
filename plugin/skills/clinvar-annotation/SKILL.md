---
name: clinvar-annotation
description: "Guide for annotating ENCODE regulatory variants with ClinVar clinical significance. Use when users need to check if variants in ENCODE peaks have ClinVar entries, find ClinVar pathogenic variants in ENCODE regulatory regions, or see which ClinVar classifications fall in ENCODE regulatory regions (research annotation, not clinical interpretation or medical advice). Trigger on: ClinVar, ClinVar variants in ENCODE peaks or enhancers, ClinVar significance of regulatory variants, VUS in ENCODE regulatory elements."
---

## When to Use

- User wants to check if variants in ENCODE regulatory peaks have clinical significance in ClinVar
- User asks about "ClinVar", "pathogenic variants", "clinical significance", or "variant classification"
- User needs to annotate ENCODE-derived regulatory variants with disease associations
- User wants to find clinically relevant variants within enhancers, promoters, or open chromatin regions
- Example queries: "check ClinVar for variants in my ATAC-seq peaks", "find pathogenic variants in pancreas enhancers", "annotate regulatory variants with clinical significance"

# Annotating ENCODE Regulatory Variants with ClinVar Clinical Significance

Output is research annotation of public data. It is not a clinical variant classification and not medical advice; clinical decisions need a qualified clinician or genetic counselor and a clinically validated test.

Cross-reference ENCODE functional genomic elements with ClinVar clinical variant classifications to identify pathogenic variants in regulatory regions and understand non-coding disease mechanisms.

## Scientific Rationale

**The question**: "Do any clinically significant variants fall within my ENCODE regulatory elements, and can ENCODE data explain their pathogenic mechanism?"

ClinVar is NCBI's public archive of variant-disease associations, aggregating submissions from clinical laboratories, research groups, and expert panels. Most ClinVar annotations focus on coding variants, but a growing number of non-coding variants are being classified. ENCODE provides the functional context for a hypothesis about WHY a non-coding variant is pathogenic — by showing that it lies in an active enhancer, promoter, or insulator in disease-relevant tissue. Whether the variant actually disrupts that element needs a variant-level assay.

This bidirectional integration serves two use cases:
1. **Forward**: Start from ENCODE peaks, find clinically significant variants within them
2. **Reverse**: Start from ClinVar pathogenic variants, use ENCODE to explain their mechanism

### The Non-Coding Variant Challenge

- ~90% of GWAS-associated variants are in non-coding regions (Maurano et al. 2012)
- ClinVar increasingly includes non-coding variants, but most lack mechanistic annotation
- ENCODE regulatory annotations provide the "why" behind non-coding pathogenicity
- ENCODE overlap can flag which VUS (variants of uncertain significance) are worth testing; reclassifying a VUS needs a functional assay of the variant itself (see ACMG Evidence Integration below)

## Key Literature

- **Landrum et al. 2018** "ClinVar: improving access to variant interpretations and supporting evidence" (Nucleic Acids Research, ~2,000 citations). Describes the ClinVar database architecture, submission standards, and the star-rating review system for variant classifications. [DOI: 10.1093/nar/gkx1153](https://doi.org/10.1093/nar/gkx1153)
- **Riggs et al. 2020** "Technical standards for the interpretation and reporting of constitutional copy-number variants: a joint consensus recommendation of the ACMG and ClinGen" (Genetics in Medicine, ~500 citations). Framework for interpreting structural variants, relevant when ENCODE elements overlap CNVs. [DOI: 10.1038/s41436-019-0686-8](https://doi.org/10.1038/s41436-019-0686-8)
- **Richards et al. 2015** "Standards and guidelines for the interpretation of sequence variants: ACMG/AMP joint consensus recommendation" (Genetics in Medicine, ~12,000 citations). The ACMG variant classification framework (pathogenic through benign). Its PS3/BS3 (functional studies) criteria require well-established assays of the variant itself; ENCODE peak overlap is annotation, not such an assay. [DOI: 10.1038/gim.2015.30](https://doi.org/10.1038/gim.2015.30)
- **ENCODE Project Consortium 2020** (Nature, ~1,656 citations). Registry of 926,535 human cCREs — the functional annotation layer for interpreting non-coding ClinVar variants. [DOI: 10.1038/s41586-020-2493-4](https://doi.org/10.1038/s41586-020-2493-4)

## ClinVar Clinical Significance Categories

| Classification | Meaning | ENCODE Relevance |
|---------------|---------|-----------------|
| **Pathogenic** | Causes disease | If in regulatory region, ENCODE explains mechanism |
| **Likely pathogenic** | Strong evidence for disease causation | ENCODE overlap suggests a regulatory mechanism to test |
| **Uncertain significance (VUS)** | Not enough evidence to classify | ENCODE overlap can prioritise the variant for functional testing |
| **Likely benign** | Strong evidence against pathogenicity | — |
| **Benign** | Does not cause disease | — |
| **Conflicting interpretations** | Labs disagree on classification | ENCODE context can inform review, but does not resolve the conflict on its own |
| **Risk factor** | Increases disease risk | May overlap ENCODE regulatory elements |

### ClinVar Star Ratings

| Stars | Review Status | Confidence |
|-------|-------------|-----------|
| 0 | No assertion criteria | Very low — treat with caution |
| 1 | Single submitter with criteria | Low-moderate |
| 2 | Multiple submitters, no conflict | Moderate |
| 3 | Expert panel reviewed | High |
| 4 | Practice guideline | Highest |

**Always check star ratings.** A 0-star "pathogenic" classification has very different reliability than a 3-star classification.

## NCBI E-utilities API Reference

**Base URL**: `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/`

No authentication required for low-volume use. Rate limit: 3 requests/second without API key, 10/second with NCBI API key.

### Key Endpoints

| Endpoint | Purpose | Example |
|---------|---------|---------|
| `esearch.fcgi?db=clinvar&term=...` | Search ClinVar | Search by gene, variant, condition |
| `efetch.fcgi?db=clinvar&id=...` | Fetch full record | Get complete variant details |
| `esummary.fcgi?db=clinvar&id=...` | Summary record | Get classification, review status |
| `elink.fcgi?db=clinvar&dbfrom=...` | Cross-database links | Link to PubMed, Gene, etc. |

### ClinVar VCF Downloads

For bulk intersection with ENCODE peaks, download the ClinVar VCF:
- GRCh38: `https://ftp.ncbi.nlm.nih.gov/pub/clinvar/vcf_GRCh38/clinvar.vcf.gz`
- GRCh37: `https://ftp.ncbi.nlm.nih.gov/pub/clinvar/vcf_GRCh37/clinvar.vcf.gz`

Updated monthly on the first Thursday.

## Step 1: Define the Scope

Determine which direction the analysis runs:

### Forward: ENCODE Peaks to ClinVar Variants

Starting from ENCODE regulatory elements, find clinically significant variants within them.

```
# Get ENCODE peaks for target tissue
encode_search_experiments(
    assay_title="Histone ChIP-seq",
    target="H3K27ac",
    organ="pancreas",
    biosample_type="tissue"
)

encode_list_files(
    experiment_accession="ENCSR...",
    file_format="bed",
    output_type="replicated peaks",
    assembly="GRCh38"
)
```

The ENCODE histone pipeline does not run IDR, so Histone ChIP-seq experiments have "replicated peaks" or "pseudoreplicated peaks" (only "pseudoreplicated peaks" when there is one replicate), never "IDR thresholded peaks". "IDR thresholded peaks" exist only for TF ChIP-seq and ATAC-seq. Most ENCODE pancreas tissue H3K27ac experiments have a single biological replicate and therefore only "pseudoreplicated peaks"; ask for that output type when "replicated peaks" returns no files.

### Reverse: ClinVar Variants to ENCODE Context

Starting from ClinVar pathogenic variants, determine if they overlap ENCODE regulatory elements.

```python
import requests

# Search ClinVar for pathogenic variants in a gene
url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
params = {
    "db": "clinvar",
    "term": "INS[gene] AND clinsig_pathogenic[prop]",
    "retmax": 50,
    "retmode": "json"
}
response = requests.get(url, params=params)
result = response.json()
variant_ids = result["esearchresult"]["idlist"]
```

## Step 2: Query ClinVar via E-utilities

### Search for Variants by Gene

```python
import requests
import time

def search_clinvar(gene_symbol, significance="pathogenic"):
    """Search ClinVar for variants in a gene with given clinical significance.

    significance is a ClinVar property suffix, e.g. "pathogenic" or "likely_pathogenic".
    """
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
    term = f"{gene_symbol}[gene] AND clinsig_{significance}[prop]"
    params = {
        "db": "clinvar",
        "term": term,
        "retmax": 100,
        "retmode": "json"
    }
    response = requests.get(url, params=params)
    time.sleep(0.34)  # Rate limit: 3/sec
    return response.json()["esearchresult"]["idlist"]
```

### Get Variant Details

```python
def get_clinvar_summary(variant_ids):
    """Get summary for ClinVar variant IDs."""
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
    params = {
        "db": "clinvar",
        "id": ",".join(variant_ids[:20]),  # Max 20 per request
        "retmode": "json"
    }
    response = requests.get(url, params=params)
    time.sleep(0.34)
    return response.json()["result"]
```

### Search by Genomic Region

```python
# Search for ClinVar variants in a specific genomic region (GRCh38)
term = "11[chr] AND 2159000:2162000[chrpos38] AND clinsig_pathogenic[prop]"
```

Filter on clinical significance with `clinsig_<value>[prop]`. ClinVar has no `[clinical significance]` or `[clnsig]` field: E-utilities silently rewrites such a term to `pathogenic[All Fields]`, which also matches VUS and benign records whose text mentions "pathogenic". Chromosomes are bare numbers (`11[chr]`, not `chr11[chr]`). Check `querytranslation` in the esearch response to see how a term was actually parsed.

## Step 3: Intersect ClinVar with ENCODE Peaks

### Using bedtools (Command Line)

```bash
# Download ClinVar VCF (GRCh38)
wget https://ftp.ncbi.nlm.nih.gov/pub/clinvar/vcf_GRCh38/clinvar.vcf.gz
wget https://ftp.ncbi.nlm.nih.gov/pub/clinvar/vcf_GRCh38/clinvar.vcf.gz.tbi

# Filter to pathogenic/likely pathogenic only
bcftools view -i 'INFO/CLNSIG~"Pathogenic" || INFO/CLNSIG~"Likely_pathogenic"' \
    clinvar.vcf.gz | \
    bcftools query -f 'chr%CHROM\t%POS0\t%END\t%ID\t%INFO/CLNSIG\t%INFO/CLNDN\n' | \
    awk -F'\t' -v OFS='\t' '$1 == "chrMT" { $1 = "chrM" } 1' \
    > clinvar_pathogenic.bed

# Intersect with ENCODE peaks
# NOTE: ClinVar VCF is 1-based, BED is 0-based — bcftools query with %POS0 handles this
# NOTE: ClinVar VCFs use bare contig names ("1", "MT"); ENCODE uses "chr1", "chrM".
#       The "chr" prefix and the MT -> chrM rename above make them match. Without them
#       bedtools reports no overlaps (only a naming-convention warning).
bedtools intersect \
    -a clinvar_pathogenic.bed \
    -b encode_h3k27ac_peaks.bed \
    -wa -wb \
    > clinvar_in_encode_enhancers.bed
```

### Using Python

```python
import pysam

# Open ClinVar VCF
vcf = pysam.VariantFile("clinvar.vcf.gz")

# Define ENCODE peak region (0-based)
# ClinVar VCFs use bare contig names: strip the "chr" from ENCODE peak names ("chr11" -> "11")
chrom, start, end = "11", 2159000, 2162000

# Find ClinVar variants in region
for record in vcf.fetch(chrom, start, end):
    clnsig = record.info.get("CLNSIG", [])
    clndn = record.info.get("CLNDN", [])
    print(f"{record.chrom}:{record.pos} {record.ref}>{record.alts} "
          f"Significance: {clnsig} Condition: {clndn}")
```

## Step 4: Classify the Regulatory Impact

For each ClinVar variant overlapping an ENCODE element, assess the regulatory impact:

### Impact Classification Framework

| ClinVar Variant in... | ENCODE Context | Interpretation |
|----------------------|---------------|----------------|
| Active enhancer (H3K27ac+) | Tissue-specific, near disease gene | High impact — variant may disrupt enhancer |
| Active promoter (H3K4me3+) | At TSS of disease gene | High impact — variant may affect transcription initiation |
| CTCF binding site | TAD boundary | High impact — may disrupt chromatin insulation |
| Open chromatin only (ATAC+) | No histone marks | Moderate — accessible but function unclear |
| TF binding site | Specific TF known for disease gene | High impact — may disrupt TF binding |
| No ENCODE overlap | Not in regulatory element | Mechanism may be coding, splicing, or untested tissue |

### ACMG Evidence Integration

ENCODE peak overlap is annotation of the region, not a test of the variant, so it supports ACMG criteria only weakly:

| ACMG Criterion | How ENCODE Data Contributes |
|---------------|----------------------------|
| PS3 / BS3 (Functional studies) | Not from ENCODE overlap. Richards et al. 2015 require a well-established functional assay of the variant itself (e.g. MPRA, reporter assay or CRISPR edit of the allele). ENCODE overlap can point to which variants to test. |
| PM1 (Hot spot / functional domain) | Not from ENCODE overlap. PM1 covers mutational hot spots and well-established functional domains without benign variation, not any active regulatory element. |
| PP3 / BP4 (Computational evidence) | ENCODE annotation can be one input to the in silico evidence, combined with predictors of the variant's effect (e.g. motif disruption) |

Use ENCODE overlap as supporting context and for prioritisation; it does not on its own move a VUS toward likely pathogenic or likely benign.

## Step 5: Report Findings

### Per-Variant Summary Table

| Variant | ClinVar ID | Classification | Stars | Condition | ENCODE Overlap | Tissue Active | Impact |
|---------|-----------|---------------|-------|----------|---------------|--------------|--------|
| chr11:2160994 A>G | VCV000012345 | Pathogenic | 3 | Neonatal diabetes | H3K27ac enhancer | Pancreas | High |
| chr7:87654321 C>T | VCV000067890 | VUS | 1 | Cystic fibrosis | ATAC-seq peak | Lung | Moderate |

### Summary Statistics

Report:
- Total ClinVar variants in region/gene
- Number overlapping ENCODE regulatory elements (by element type)
- Breakdown by clinical significance
- Star rating distribution
- Tissues with ENCODE data used

## Step 6: Log Provenance

```
encode_log_derived_file(
    file_path="/path/to/clinvar_encode_intersection.tsv",
    source_accessions=["ENCSR...", "ENCSR..."],
    description="Intersection of ClinVar pathogenic variants with ENCODE H3K27ac and ATAC-seq peaks in pancreas",
    file_type="variant_annotation",
    tool_used="bedtools intersect + ClinVar VCF (2024-01 release)",
    parameters="GRCh38, pathogenic+likely_pathogenic, replicated peaks"
)

encode_link_reference(
    experiment_accession="ENCSR...",
    reference_type="other",
    reference_id="ClinVar:VCV000012345",
    description="Pathogenic variant for neonatal diabetes overlapping pancreas enhancer"
)
```

## Pitfalls & Edge Cases

- **ClinVar classifications change over time**: A variant classified as VUS today may be reclassified as pathogenic tomorrow. Always record the ClinVar version/date when annotating variants. Re-check classifications before publication.
- **Star rating indicates review quality**: ClinVar uses a 0-4 star system for assertion confidence. Single-submitter entries (1 star) may conflict with expert panel reviews (3 stars) or practice guidelines (4 stars). Always prefer higher star ratings.
- **Coordinate system mismatch**: ClinVar uses 1-based coordinates while BED files are 0-based. Off-by-one errors when intersecting ClinVar with ENCODE peaks are extremely common. Always convert before comparison.
- **Chromosome naming mismatch**: ClinVar VCFs name contigs `1`, `X`, `MT`; ENCODE files use `chr1`, `chrX`, `chrM`. bedtools does not fail on the mismatch — it returns zero overlaps with a warning. Add the `chr` prefix (and map `MT` to `chrM`) before intersecting.
- **Regulatory variants are underrepresented**: ClinVar is heavily biased toward coding and splice-site variants. Absence of a regulatory variant in ClinVar does NOT mean it is benign — it likely has not been assessed.
- **Multiple classifications for the same variant**: Different submitters may classify the same variant differently (one says pathogenic, another says benign). Check the "conflicting interpretations" flag and review individual submissions.
- **GRCh37 vs GRCh38 in ClinVar**: ClinVar provides coordinates in both assemblies but some older submissions only have GRCh37. Always specify the assembly when downloading and verify coordinate consistency.

## Walkthrough: Annotating ENCODE Regulatory Variants with Clinical Significance

**Goal**: Cross-reference variants in ENCODE-defined regulatory elements with ClinVar clinical significance to identify non-coding variants with known disease associations.
**Context**: Most GWAS hits fall in non-coding regions. ENCODE maps the regulatory landscape; ClinVar provides clinical interpretation.

### Step 1: Find regulatory element experiments

```
encode_search_experiments(assay_title="ATAC-seq", organ="heart", organism="Homo sapiens", limit=50)
```

Expected output (`results` abridged to one of the 45 returned; result fields abridged):
```json
{
  "results": [
    {"accession": "ENCSR399OSE", "assay_title": "ATAC-seq", "biosample_summary": "Homo sapiens heart left ventricle tissue female adult (47 years)", "status": "released"}
  ],
  "total": 45,
  "limit": 50,
  "offset": 0,
  "has_more": false,
  "next_offset": null
}
```

### Step 2: Download peak files for regulatory regions

```
encode_list_files(experiment_accession="ENCSR399OSE", file_format="bed", output_type="IDR thresholded peaks", assembly="GRCh38", status="released")
```

Expected output (file record fields abridged; without `status="released"` a revoked peak file from an older pipeline run is listed too):
```json
{
  "files": [
    {"accession": "ENCFF718BTP", "output_type": "IDR thresholded peaks", "file_format": "bed", "file_type": "bed narrowPeak", "file_size_human": "2.9 MB", "status": "released"}
  ],
  "total": 1,
  "has_more": false,
  "next_offset": null
}
```

### Step 3: Query ClinVar for variants in peaks

Using ClinVar E-utilities (via skill guidance), here for a peak region spanning the cardiac gene TNNT2 (GRCh38):
```
GET https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=clinvar&retmode=json&term=1[chr]+AND+201359000:201380000[chrpos38]+AND+clinsig_pathogenic[prop]
```

Expected response (abridged; counts change with each ClinVar release):
```json
{
  "esearchresult": {
    "count": "35",
    "idlist": ["3753583", "2500774", "2100789"],
    "querytranslation": "1[chr] AND 000201359000[CHRPOS] : 000201380000[CHRPOS] AND clinsig_pathogenic[prop]"
  }
}
```

### Step 4: Interpret clinical significance in regulatory context

For each ClinVar variant in an ENCODE peak:
- **Pathogenic/Likely pathogenic** in a heart ATAC-seq peak = high-confidence disease-regulatory variant
- **VUS (Variant of Uncertain Significance)** in an active enhancer = candidate for functional validation
- **Benign** in an open chromatin region = regulatory region tolerates this variant

**Interpretation**: Non-coding pathogenic variants in heart-specific open chromatin suggest regulatory disruption of cardiac gene expression. These are candidates for CRISPR validation.

### Integration with downstream skills
- ENCODE peaks from **regulatory-elements** define the regions to query in ClinVar
- Clinical variants feed into **variant-annotation** for comprehensive annotation
- Pathogenic regulatory variants inform **disease-research** for mechanism studies
- Population frequencies from **gnomad-variants** contextualize ClinVar findings

## Code Examples

### 1. Find ENCODE regulatory data matching ClinVar tissue
```
encode_get_facets(assay_title="ATAC-seq", organism="Homo sapiens")
```

Expected output (facet field names are the top-level keys; abridged to one facet and its first terms):
```json
{
  "biosample_ontology.organ_slims": [
    {"term": "blood", "count": 177},
    {"term": "bodily fluid", "count": 177},
    {"term": "heart", "count": 45}
  ]
}
```

### 2. Get experiment details for quality check
```
encode_get_experiment(accession="ENCSR399OSE")
```

Expected output (fields abridged):
```json
{
  "accession": "ENCSR399OSE",
  "assay_title": "ATAC-seq",
  "biosample_summary": "Homo sapiens heart left ventricle tissue female adult (47 years)",
  "bio_replicate_count": 1,
  "status": "released",
  "audit_error_count": 0,
  "audit_not_compliant_count": 0,
  "audit_warning_count": 2,
  "audit_internal_action_count": 3
}
```

### 3. Track experiments used for clinical annotation
```
encode_track_experiment(accession="ENCSR399OSE", notes="Heart ATAC-seq for ClinVar regulatory variant annotation")
```

Expected output (the `notes` you pass are stored, not echoed back; read them with `encode_list_tracked`; each `software` list abridged to one of its 10 entries). The experiment's GEO dbxref is linked automatically:
```json
{
  "tracking": {"accession": "ENCSR399OSE", "action": "tracked"},
  "auto_linked_references": [{"type": "geo_accession", "id": "GSE170791"}],
  "publications_found": 0,
  "publications": [],
  "pipelines_found": 2,
  "pipelines": [
    {"title": "ENCODE4 v1.9.1 GRCh38", "version": "1.9.1", "software": [{"name": "Bowtie 2", "version": "2.2.9"}], "status": "released"},
    {"title": "ENCODE4 v1.8.0 GRCh38", "version": "1.8.0", "software": [{"name": "Bowtie 2", "version": "2.2.9"}], "status": "revoked"}
  ]
}
```

## Integration

| This skill produces... | Feed into... | Purpose |
|---|---|---|
| Clinical variant annotations | **variant-annotation** | Comprehensive variant annotation with clinical significance |
| Pathogenic regulatory variants | **disease-research** | Connect non-coding variants to disease mechanisms |
| ClinVar gene-disease associations | **peak-annotation** | Prioritize peaks near clinically relevant genes |
| Variant pathogenicity scores | **gwas-catalog** | Overlay GWAS hits with ClinVar clinical evidence |
| Regulatory variant coordinates | **gnomad-variants** | Add population frequency context to clinical variants |
| Tissue-specific clinical variants | **gtex-expression** | Check expression of genes near pathogenic regulatory variants |
| Clinical regulatory elements | **regulatory-elements** | Classify ClinVar-annotated elements by regulatory function |

## Presenting Results

When reporting ClinVar annotation results:

- **Variant table**: Present a table with columns: variant_id (rsID or HGVS), clinical_significance, review_status, star_rating (0-4), condition(s), and whether the variant overlaps an ENCODE peak
- **Always report**: ClinVar release date used, genome assembly (must be GRCh38 for ENCODE compatibility), total variants queried, and number with ClinVar entries vs no entry
- **Key fields to include**: Number of pathogenic/likely pathogenic variants in regulatory regions, number of VUS that overlap active enhancers or promoters, and the breakdown by clinical significance category
- **Context to provide**: Note that absence from ClinVar does not imply benign status (especially for non-coding variants), and that ClinVar classifications change monthly as new evidence accumulates
- **Star rating guidance**: Emphasize that 0-1 star variants have limited review and should be interpreted cautiously; 2+ stars indicate multiple submitters with concordant interpretation
- **Next steps**: Suggest `gnomad-variants` for population frequency context, or `variant-annotation` for a full ENCODE-based regulatory variant prioritization workflow

## Related Skills

- `variant-annotation` — Full ENCODE variant annotation workflow with prioritization scoring
- `gwas-catalog` — GWAS variants in ENCODE peaks (population-level associations)
- `gnomad-variants` — Population frequency context for ClinVar variants
- `disease-research` — Disease-focused ENCODE analysis workflows
- `cross-reference` — Linking ENCODE experiments to ClinVar and other databases
- `regulatory-elements` — Characterizing the regulatory elements disrupted by variants
- `publication-trust` — Verify literature claims backing analytical decisions

## For the request: "$ARGUMENTS"
