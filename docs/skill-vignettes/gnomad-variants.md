# gnomAD Variants -- Population Frequency Context for ENCODE Regulatory Variants

> **Category:** External Databases | **Tools Used:** `encode_search_files`, `encode_download_files`, `encode_log_derived_file`, gnomAD GraphQL API

## What This Skill Does

Queries gnomAD (v4.1: 807,162 individuals) for population allele frequencies and gene constraint metrics (LOEUF, pLI) to interpret variants overlapping ENCODE regulatory elements. Distinguishes common regulatory variants (GWAS candidates) from rare variants in constrained genes (potential pathogenic regulatory mutations).

## When to Use This

- You found variants in ENCODE regulatory peaks and need to know how common they are in the population.
- You identified TF ChIP-seq target genes and want to check whether those genes are loss-of-function intolerant.
- You are filtering GWAS or eQTL variants by frequency before intersecting with ENCODE cCREs.

## Example Session

A scientist studies non-coding variants in pancreatic islet enhancers. She has ENCODE H3K27ac peaks from pancreas tissue and a set of type 2 diabetes GWAS variants. She wants to prioritize rare variants in enhancers near constrained genes.

### Step 1: Get ENCODE Enhancer Peaks

```
encode_search_files(
    assay_title="Histone ChIP-seq", target="H3K27ac", organ="pancreas",
    biosample_type="tissue", output_type="pseudoreplicated peaks",
    assembly="GRCh38", file_format="bed"
)
```

Histone ChIP-seq has (almost) no IDR thresholded peaks on ENCODE (those are for TF ChIP-seq and ATAC-seq; DNase-seq peak files are "peaks"). Most pancreas tissue experiments have one replicate, so their peaks are pseudoreplicated peaks; the two-replicate experiments also have replicated peaks. Here she uses ENCFF659NCA, the default pseudoreplicated peak file of ENCSR324JDC (H3K27ac, endocrine pancreas tissue, male adult 45 years).

Download the peaks, apply blacklist filtering (Amemiya et al. 2019), then intersect with GWAS variants:

```bash
bedtools intersect -v -a ENCFF659NCA.bed.gz -b hg38-blacklist.v2.bed > enhancers.filtered.bed
bedtools intersect -a t2d_gwas_variants.bed -b enhancers.filtered.bed -u > variants_in_enhancers.bed
```

One of the peaks, chr10:112,997,992-112,999,343 in a TCF7L2 intron, contains the T2D lead variant rs7903146 and several rare variants.

### Step 3: Look Up Allele Frequencies in gnomAD

Query each variant against the gnomAD v4.1 GraphQL API. `joint` (exomes + genomes) has no `af` field and population entries have no `af` either; compute frequencies as `ac / an`:

```bash
curl -X POST https://gnomad.broadinstitute.org/api \
  -H "Content-Type: application/json" \
  -d '{
    "query": "query { variant(variantId: \"10-112998590-C-T\", dataset: gnomad_r4) { rsid joint { ac an } genome { af populations { id ac an } } } }"
  }'
```

Results for three variants in that peak (genome data; population AF = `ac / an`):

| Variant | rsID | Global AF | NFE AF | EAS AF | Category |
|---------|------|-----------|--------|--------|----------|
| 10-112998590-C-T | rs7903146 | 0.27 | 0.29 | 0.027 | Common |
| 10-112998610-A-G | rs527882724 | 0.00026 | 0.00013 | 0 | Rare |
| 10-112998548-G-A | rs1369893892 | 0.0000066 (1 allele, AFR) | 0 | 0 | Ultra-rare |

The common variant (AF > 0.05) is the T2D GWAS lead variant, with a much lower frequency in East Asians. The rare and ultra-rare variants warrant closer investigation. A variant that gnomAD does not contain returns "Variant not found". Check the assembly before calling such a variant novel: rs7903146 is 10-114758349-C-T on GRCh37 and 10-112998590-C-T on GRCh38, and a GRCh37 position sent to `gnomad_r4` does not find it.

### Step 4: Check Gene Constraint for Target Genes

For each variant-to-gene link (from ENCODE enhancer-gene maps or ABC model), query gene constraint:

```bash
curl -X POST https://gnomad.broadinstitute.org/api \
  -H "Content-Type: application/json" \
  -d '{
    "query": "query { gene(gene_symbol: \"ABCC8\", reference_genome: GRCh38) { gnomad_constraint { pLI oe_lof oe_lof_upper } } }"
  }'
```

LOEUF is `oe_lof_upper`. For the islet genes she checks:

| Target Gene | LOEUF | pLI | Interpretation |
|-------------|-------|-----|----------------|
| TCF7L2 | 0.42 | 1.00 | Moderately constrained |
| ABCC8 | 0.84 | 0.00 | Tolerant of LoF |
| KCNJ11 | 1.12 | 0.00 | Tolerant of LoF |

### Step 5: Prioritize Variants

Combine frequency and constraint into a prioritization matrix. All three variants lie in the TCF7L2 intronic enhancer:

| Variant | Enhancer | AF | Target Gene | LOEUF | Priority |
|---------|----------|----|-------------|-------|----------|
| 10-112998548-G-A | H3K27ac+ | 0.0000066 | TCF7L2 | 0.42 | MEDIUM-HIGH -- ultra-rare variant, moderately constrained gene |
| 10-112998610-A-G | H3K27ac+ | 0.00026 | TCF7L2 | 0.42 | MEDIUM -- rare variant, moderately constrained gene |
| 10-112998590-C-T | H3K27ac+ | 0.27 | TCF7L2 | 0.42 | GWAS mechanism -- common variant in an active enhancer |

### Step 6: Log Provenance

```
encode_log_derived_file(
    file_path="/data/pancreas_t2d/prioritized_regulatory_variants.tsv",
    source_accessions=["ENCSR324JDC", "ENCFF659NCA"],
    description="T2D GWAS variants in pancreas H3K27ac peaks, annotated with gnomAD v4.1 AF and gene constraint",
    tool_used="bedtools intersect v2.31.0 + gnomAD GraphQL API",
    parameters="AF filter: absent/rare (<0.01); constraint: LOEUF<0.35; assembly=GRCh38"
)
```

## Key Principles

- **Use gnomAD genome data for non-coding variants.** gnomAD exome data covers only protein-coding regions. Regulatory variants in enhancers and insulators require the genome dataset specifically.
- **LOEUF over pLI for new analyses.** LOEUF is continuous and better calibrated (Karczewski et al. 2020). pLI is a probability that is nearly always close to 0 or 1, is usually read as a cutoff at 0.9, and is kept for backward compatibility.
- **Check population-specific frequencies.** A variant "rare" globally (AF = 0.002) may be common in one ancestry group (AF = 0.03 in East Asian). Always report population-specific AFs when interpreting disease relevance.
- **Absent from gnomAD does not mean de novo.** gnomAD excludes severe pediatric disease cohorts. A pathogenic variant may simply be absent from their ascertainment. Conversely, presence in gnomAD at low frequency does not rule out pathogenicity for regulatory variants.
- **Never mix assemblies.** gnomAD v4.1 and ENCODE both use GRCh38. If using gnomAD v2.1.1 (GRCh37), liftOver coordinates before intersecting with ENCODE data.

## Related Skills

- **variant-annotation** -- Full post-GWAS annotation workflow with ENCODE cCREs, RegulomeDB, and CADD scores.
- **regulatory-elements** -- Classify what type of regulatory element a variant falls in before querying gnomAD.
- **clinvar-annotation** -- Add clinical significance to gnomAD-annotated variants.
- **gwas-catalog** -- Pull GWAS associations for the variants being annotated with population frequencies.
- **ensembl-annotation** -- VEP annotation and regulatory feature overlap as a complement to gnomAD frequency data.

---

*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
