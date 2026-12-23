---
name: functional-screen-analysis
description: Analyze ENCODE functional genomics screens including CRISPR screens, MPRA (Massively Parallel Reporter Assays), and STARR-seq. Find screen data in ENCODE, process results, identify functional elements, and integrate with epigenomic annotations.
---

# Analyze ENCODE Functional Genomics Screens

## When to Use

- User wants to find or analyze CRISPR screen, MPRA, or STARR-seq data from ENCODE
- User asks about "functional screens", "CRISPR perturbation", "reporter assay", or "enhancer validation"
- User needs to identify functionally validated regulatory elements from screen results
- User wants to integrate screen results with epigenomic annotations (ChIP-seq, ATAC-seq peaks)
- Example queries: "find CRISPR screen data in ENCODE", "analyze MPRA results for enhancer activity", "which regulatory elements have functional validation?"

Discover and interpret functional validation data from CRISPR screens, MPRA (Massively Parallel Reporter Assays), and STARR-seq experiments in the ENCODE catalog. These assays directly test whether candidate regulatory elements have functional activity, complementing the correlative evidence from ChIP-seq, ATAC-seq, and Hi-C.

## Scientific Rationale

**The question**: "Which of the candidate regulatory elements identified by ENCODE actually have functional activity, and what genes do they regulate?"

The central challenge in regulatory genomics is that biochemical signatures (histone marks, chromatin accessibility, TF binding) are correlative — they identify *candidate* regulatory elements but cannot prove function. ENCODE Phase 4 addressed this gap by investing heavily in functional characterization: large-scale CRISPR perturbation screens, MPRA experiments testing thousands of candidate elements in parallel, and STARR-seq for genome-wide enhancer activity mapping.

### The Validation Gap

ENCODE catalogs 926,535 human candidate cis-regulatory elements (cCREs). But how many of these are truly functional?

- **CRISPR screens** (Gasperini et al. 2019): Of 5,920 candidate enhancers tested by CRISPRi, only ~12% showed significant effects on nearby gene expression
- **MPRA** (Inoue et al. 2017; Tewhey et al. 2016): Reporter assays confirm activity for 40-60% of predicted enhancers, depending on cell type and element class
- **STARR-seq** (Arnold et al. 2013): Genome-wide enhancer assays identify thousands of active elements, but episomal context differs from chromosomal

These functional assays provide the strongest evidence (short of genetic studies in humans) that a regulatory element has biological activity. ENCODE4 has scaled these approaches: the Functional Characterization Centers (Yao et al. 2024) performed 108 CRISPRi screens with >540,000 perturbations, targeting 3.27 million ENCODE SCREEN cCREs.

### Assay Comparison

| Assay | Tests | Context | Scale | Confidence | Key Limitation |
|-------|-------|---------|-------|-----------|----------------|
| CRISPR screen (CRISPRi/CRISPRa) | Endogenous perturbation | Native chromatin | 5,000–500,000 elements | Highest | Limited to cell lines; delivery constraints |
| MPRA | Reporter activity | Episomal (plasmid) | 10,000–100,000 variants | High for activity | Removed from chromatin context |
| STARR-seq | Self-transcription | Episomal (plasmid) | Genome-wide library | High for activity | Episomal; position effects |

### Literature Support

- **Gasperini et al. 2019** (Cell, ~800 citations): CRISPRi screen of 5,920 candidate enhancers with single-cell RNA-seq readout in K562 cells. Identified 664 enhancer-gene pairs. Established the "crisprQTL" framework linking perturbation effects to gene expression at single-cell resolution. [DOI](https://doi.org/10.1016/j.cell.2018.11.029)
- **Fulco et al. 2019** (Nature Genetics, ~1,200 citations): CRISPRi tiling screen combined with the Activity-By-Contact (ABC) model. Demonstrated that ABC predictions outperform distance-based enhancer-gene assignment. Quantitative relationship between enhancer activity, contact frequency, and gene regulation. [DOI](https://doi.org/10.1038/s41588-019-0538-0)
- **Shalem et al. 2014** (Science, ~5,500 citations): Genome-scale CRISPR-Cas9 knockout screening. The foundational paper for CRISPR loss-of-function screens. Established library design principles and analytical frameworks. [DOI](https://doi.org/10.1126/science.1247005)
- **Arnold et al. 2013** (Science, ~1,100 citations): STARR-seq — Self-Transcribing Active Regulatory Region sequencing. First genome-wide quantitative enhancer activity assay. Tests millions of fragments simultaneously in Drosophila; adapted to human. [DOI](https://doi.org/10.1126/science.1232542)
- **Inoue et al. 2017** (Genome Research, ~340 citations): Compared the same candidate liver enhancers in HepG2 cells as chromosomally integrated (lentiMPRA) and as episomal reporters. Integrated measurements agreed better with ENCODE chromatin annotations, showing that episomal MPRA can misjudge enhancer activity. [DOI](https://doi.org/10.1101/gr.212092.116)
- **Li et al. 2014** (Genome Biology, ~2,800 citations): MAGeCK — Model-based Analysis of Genome-wide CRISPR-Cas9 Knockout. The standard computational tool for CRISPR screen analysis. Robust negative binomial model for guide RNA count data. [DOI](https://doi.org/10.1186/s13059-014-0554-4)
- **Gordon et al. 2020** (Nature Protocols, ~170 citations): lentiMPRA and MPRAflow — standardized computational pipeline for MPRA data analysis. Reproducible barcode counting, normalization, and activity scoring. [DOI](https://doi.org/10.1038/s41596-020-0333-5)
- **Tewhey et al. 2016** (Cell, ~500 citations): High-throughput identification of regulatory variants using MPRA. Tested ~32,000 variants from 3,642 cis-eQTLs in lymphoblastoid cells. Identified hundreds of variants with allele-specific regulatory activity. [DOI](https://doi.org/10.1016/j.cell.2016.04.027)
- **Nasser et al. 2021** (Nature, ~700 citations): ABC model for enhancer-gene prediction using ENCODE data. Linked 5,036 GWAS signals to 2,249 genes across 131 cell types. Validated predictions against CRISPRi perturbation data. [DOI](https://doi.org/10.1038/s41586-021-03446-x)
- **Yao et al. 2024** (Nature Methods, ~26 citations): ENCODE4 Functional Characterization Centers — 108 CRISPRi screens, >540,000 perturbations across multiple cell types. Pre-designed sgRNA library targeting 3.27M ENCODE SCREEN cCREs. Establishes the largest functional characterization dataset for regulatory elements. [DOI](https://doi.org/10.1038/s41592-024-02216-7)
- **Lee et al. 2020** (Genome Biology, ~150 citations): STARRPeaker — peak caller designed specifically for STARR-seq data. Handles input library normalization and identifies significant enhancer peaks from STARR-seq enrichment. [DOI](https://doi.org/10.1186/s13059-020-02194-x)
- **Kim & Hart 2021** (Genome Medicine, ~130 citations): BAGEL2 — Bayesian Analysis of Gene Essentiality. Updated framework for identifying essential genes and functional elements from CRISPR screen data. [DOI](https://doi.org/10.1186/s13073-020-00809-3)

## Finding ENCODE Screen Data

ENCODE stores CRISPR screens, MPRA and STARR-seq as `FunctionalCharacterizationExperiment` objects (accessions still start with ENCSR). Many CRISPR screen results sit one level up, on `FunctionalCharacterizationSeries` objects that group the per-locus experiments. The tools reach both:

- `encode_search_experiments` and `encode_get_facets` (with the default `search_type="Experiment"`) search `FunctionalCharacterizationExperiment` objects when `assay_title` is one of the titles below. `encode_get_facets(search_type="FunctionalCharacterizationExperiment")` counts all of them at once; `search_type="File"` counts their files.
- `encode_get_experiment` and `encode_list_files` read a functional characterization experiment or series by its own path, so they return its metadata and its files.

| Route | What it reaches |
|-------|-----------------|
| `encode_search_experiments(assay_title="MPRA", ...)` (or `"STARR-seq"`, or a CRISPR screen title) | Functional characterization experiments and their `total` (series are not returned) |
| `encode_get_experiment`, `encode_list_files` | Metadata and files of one functional characterization experiment or series |
| `encode_get_facets(assay_title=...)` or `encode_get_facets(search_type="FunctionalCharacterizationExperiment")` | Live counts of experiments per assay title, biosample, lab and assembly |
| `encode_get_facets(search_type="File", assay_title=...)` | Live counts of files (not experiments) per biosample, lab, assembly and output type |
| `encode_search_files(assay_title=..., ...)` | Files of these assays, including files that belong to a series |
| `encode_get_file_info`, `encode_download_files` | Any of their files, series files included |
| `encode_track_experiment` | Functional characterization experiment and series accessions |
| Portal: `https://www.encodeproject.org/search/?type=FunctionalCharacterizationSeries` | Lists of series (no tool lists series) |

The assay titles ENCODE uses for these objects are `Flow-FISH CRISPR screen`, `proliferation CRISPR screen`, `FACS CRISPR screen`, `CRISPR screen` (only a handful of experiments), `MPRA` and `STARR-seq`, plus the controls `Control CRISPR screen`, `Control MPRA` and `Control STARR-seq`, and `perturbation followed by scRNA-seq`, `perturbation followed by snATAC-seq` and `pooled clone sequencing`. Perturbation followed by RNA-seq (`CRISPRi RNA-seq`, `CRISPR RNA-seq`, `shRNA RNA-seq`) is stored as `Experiment` and is found by `encode_search_experiments`.

Notes on `encode_search_files` for these assays:
- With `organism`, the tool searches the matching functional characterization experiments and lists their files, so files that belong to a series (most CRISPR screen element quantifications) are left out. Without `organism`, the file search includes them; narrow by cell line with `search_term` (for example `search_term="K562"`).
- Files of a functional characterization experiment carry its accession in `experiment_accession`. Files that belong to a series come back with `experiment_accession` empty; their file page (`https://www.encodeproject.org/files/<ENCFF accession>/`) names the series. `biosample_summary` is empty for these files.

### CRISPR Screens

```
encode_search_experiments(assay_title="proliferation CRISPR screen")
encode_get_facets(assay_title="proliferation CRISPR screen")
encode_get_facets(search_type="File", assay_title="proliferation CRISPR screen")
```

The first facet call counts experiments, the second files.

For Flow-FISH screens (the largest set, mostly K562): `encode_search_experiments(assay_title="Flow-FISH CRISPR screen", biosample_term_name="K562")`. Their element quantifications sit on the series; open a series with `encode_get_experiment` or `encode_list_files`, or browse them on the portal: `https://www.encodeproject.org/search/?type=FunctionalCharacterizationSeries`.

ENCODE contains CRISPRi (inhibition) and CRISPRa (activation) screens targeting regulatory elements:

| Screen Type | Mechanism | Effect on Target | Use Case |
|------------|-----------|-----------------|---------|
| CRISPRi (dCas9-KRAB) | Transcriptional repression | Silences enhancer/promoter | Loss-of-function; identifies required elements |
| CRISPRa (dCas9-VP64/p65) | Transcriptional activation | Activates latent elements | Gain-of-function; identifies sufficient elements |
| CRISPR knockout | Cas9 nuclease | Deletes element | Irreversible loss-of-function |

**ENCODE CRISPR screen outputs** (`output_type`):
- `guide quantifications` (TSV) — per-guide counts or effects
- `element quantifications` (TSV or BED) — guide effects aggregated per target element, usually on the series
- `perturbation signal` (bigWig) and `element gene interactions signal` (bigInteract) — browser tracks
- `reads` (FASTQ)

Most Flow-FISH screens are on hg19. Lift their coordinates to GRCh38 (**liftover-coordinates** skill) before intersecting them with GRCh38 ENCODE data.

### MPRA Experiments

```
encode_search_experiments(assay_title="MPRA", biosample_term_name="HepG2")
encode_get_facets(search_type="File", assay_title="MPRA")
encode_search_files(assay_title="MPRA", output_type="element quantifications", search_term="HepG2")
```

ENCODE MPRA experiments test candidate cis-regulatory elements for enhancer/promoter activity:

**ENCODE MPRA outputs** (`output_type`):
- `element quantifications` (TSV, also BED/bigBed) — activity per tested element; many TSVs carry no assembly
- `variant effect quantifications` — differential activity between alleles (for variant testing)
- `reads` and `index reads` (FASTQ)

### STARR-seq Experiments

```
encode_search_experiments(assay_title="STARR-seq", biosample_term_name="K562")
encode_get_facets(search_type="File", assay_title="STARR-seq")
encode_search_files(assay_title="STARR-seq", output_type="peaks", assembly="GRCh38")
```

STARR-seq tests enhancer activity genome-wide using self-transcribing reporter constructs:

**ENCODE STARR-seq outputs** (`output_type`):
- `alignments` (BAM)
- `signal of unique reads`, `control normalized signal`, `signal p-value` (bigWig) — enrichment over input
- `peaks` and `element quantifications` (BED/bigBed) — identified enhancer elements

### Combined Discovery

To find all functional characterization data for a tissue or cell type:

```
# Functional characterization experiments of one assay title in a cell type or tissue
encode_search_experiments(assay_title="MPRA", biosample_term_name="...")

# Experiment counts per assay title, biosample and lab, all functional characterization assays
encode_get_facets(search_type="FunctionalCharacterizationExperiment", organism="Homo sapiens")

# File counts per biosample, lab, assembly and output type for one assay title
encode_get_facets(search_type="File", assay_title="MPRA")

# Perturbation experiments of the Experiment type (CRISPRi/CRISPR/shRNA RNA-seq), not screens
encode_search_experiments(perturbed=True, organ="...")
```

The same counts are on the portal: `https://www.encodeproject.org/search/?type=FunctionalCharacterizationExperiment&replicates.library.biosample.donor.organism.scientific_name=Homo+sapiens`. For one cell line, filter the portal search by biosample: `https://www.encodeproject.org/search/?type=FunctionalCharacterizationExperiment&biosample_ontology.term_name=K562`.

## CRISPR Screen Analysis

### Data Types and File Formats

| Data Type | Format | Description |
|----------|--------|-------------|
| Guide RNA counts | TSV | Raw or normalized sgRNA counts per sample |
| Element quantifications | TSV | Aggregated effect sizes per target element |
| Differential expression | TSV | Genes with significant expression changes |

### Analytical Workflow

```
Step 1: Guide counts     → Quality filter low-representation guides
Step 2: Normalization     → Median ratio or total count normalization
Step 3: Statistical test  → MAGeCK, BAGEL2, or custom model
Step 4: Hit calling       → FDR correction, effect size thresholds
Step 5: Integration       → Overlay on ENCODE cCREs and epigenomic marks
```

### Key Analysis Tools

#### MAGeCK (Li et al. 2014)

The standard tool for CRISPR screen analysis:

```bash
# Count sgRNAs from FASTQ
mageck count -l library.tsv -n experiment \
    --sample-label "control,treatment" \
    --fastq control_R1.fastq.gz treatment_R1.fastq.gz

# Test for enrichment/depletion
mageck test -k experiment.count.txt \
    -t treatment -c control \
    -n results --remove-zero both
```

MAGeCK outputs:
- `results.gene_summary.txt` — Gene/element-level RRA results (`mageck mle` is a separate command that writes beta scores instead)
- `results.sgrna_summary.txt` — Individual guide-level results
- Key columns: `neg|score`, `neg|fdr`, `pos|score`, `pos|fdr`

#### BAGEL2 (Kim & Hart 2021)

Bayesian framework for gene essentiality from CRISPR screens:

```bash
# Fold changes: -o is a label; this writes screen.foldchange
# -c names the control (T0 or plasmid) columns, by number or name, comma-separated
BAGEL.py fc -i counts.txt -o screen -c 1
# Bayes Factors: -c names the fold-change columns to test
BAGEL.py bf -i screen.foldchange -o screen.bf \
    -e essential_genes.txt -n nonessential_genes.txt -c 1,2
# Precision-recall against the same reference gene sets
BAGEL.py pr -i screen.bf -o screen.pr \
    -e essential_genes.txt -n nonessential_genes.txt
```

### Quality Control Metrics

| QC Metric | Threshold | Description |
|----------|-----------|-------------|
| Guide representation | >200 reads/guide | Minimum coverage for statistical power |
| Replicate correlation | Pearson r > 0.7 | Between biological replicates |
| Positive control enrichment | p < 0.01 | Known essential genes/elements should score |
| Negative control depletion | ~50% at FDR 0.1 | Random non-targeting guides show no effect |
| Gini index | <0.3 | Measures guide count distribution evenness |
| Mapping rate | >70% | Reads mapping to library sequences |

### CRISPRi-Specific Considerations

- **Repression window**: dCas9-KRAB spreads repressive chromatin beyond the guide site, so CRISPRi silences a window around the target (commonly estimated at ~1–2 kb) rather than a single position. Multiple guides within this window are not independent.
- **TSS proximity bias**: Elements near gene TSSs show stronger effects due to proximity to promoters. Control for distance-to-TSS in analysis.
- **Multiple guide averaging**: Require 2+ guides per element with concordant effects to call a hit.

### Integration with ENCODE Epigenomic Data

After identifying screen hits:

```
# Overlay CRISPRi hits on ENCODE cCREs
encode_search_experiments(assay_title="Histone ChIP-seq", target="H3K27ac", biosample_term_name="K562")

# Check chromatin accessibility at hit locations
encode_search_experiments(assay_title="ATAC-seq", biosample_term_name="K562")

# Peak files for intersection. Histone ChIP-seq has replicated and pseudoreplicated peaks, not
# IDR thresholded peaks; preferred_default picks the default one (pseudoreplicated peaks for
# ENCODE4 runs, replicated experiments included; replicated peaks for some older ENCODE3 runs)
encode_list_files(
    experiment_accession="ENCSR...(H3K27ac)",
    file_format="bed",
    assembly="GRCh38",
    preferred_default=True
)
encode_list_files(
    experiment_accession="ENCSR...(ATAC)",
    file_format="bed",
    output_type="IDR thresholded peaks",
    assembly="GRCh38"
)
```

Intersection analysis:
```bash
# Intersect CRISPR hits with H3K27ac peaks
bedtools intersect -a crispr_hits.bed -b h3k27ac_peaks.bed -wa -wb > hits_in_enhancers.bed

# Calculate enrichment of hits in specific chromatin states
# Compare: (hits in enhancers / total hits) vs (all tested elements in enhancers / total tested)
```

## MPRA Analysis

### Data Types and File Formats

| Data Type | Format | Description |
|----------|--------|-------------|
| Barcode counts (DNA) | TSV | Input library representation |
| Barcode counts (RNA) | TSV | Transcriptional output |
| Activity scores | TSV | RNA/DNA ratio per element |

### Analytical Workflow

```
Step 1: Barcode counting   → Count barcodes in DNA and RNA libraries
Step 2: DNA normalization  → Normalize RNA counts by DNA representation
Step 3: Activity scoring   → Calculate RNA/DNA ratio per element
Step 4: Statistical test   → Compare to negative controls
Step 5: Allelic comparison → Test for allele-specific activity (if applicable)
```

### MPRAflow (Gordon et al. 2020)

Standardized computational pipeline:

```bash
# 1. Associate barcodes with the designed elements
nextflow run association.nf \
    --name "my_association" \
    --fastq-insert "insert_R1.fastq.gz" \
    --fastq-bc "barcode_R2.fastq.gz" \
    --design "ordered_candidate_sequences.fa"

# 2. Count barcodes in the DNA and RNA libraries listed in experiment.csv
nextflow run count.nf \
    --dir "bulk_FASTQ_directory" \
    --e "experiment.csv" \
    --design "ordered_candidate_sequences.fa" \
    --association "dictionary_of_candidate_sequences_to_barcodes.p"
```

Both commands run inside a clone of https://github.com/shendurelab/MPRAflow; `nextflow run count.nf --help`
lists the barcode and UMI length options. `association.nf` exits at once without `--name`.

MPRAflow is a DSL1 pipeline, and Nextflow dropped DSL1 in 22.12, so it needs Nextflow 22.10.x or
earlier (for example `NXF_VER=22.10.8 nextflow run association.nf ...`). Its maintained successor is
MPRAsnakeflow (https://github.com/kircherlab/MPRAsnakeflow), a Snakemake pipeline.

MPRAflow handles:
- Barcode-to-element association
- Count normalization
- Activity scoring with confidence intervals
- Allele-specific comparisons

### Activity Score Interpretation

The core MPRA measurement is the **activity ratio**:

```
Activity = log2(RNA_counts / DNA_counts)
```

| Activity Score | Interpretation |
|---------------|---------------|
| Activity >> 0 (e.g., >1.5) | Strong enhancer/promoter activity |
| Activity ~ 0 | No regulatory activity (or activity equal to minimal promoter) |
| Activity << 0 (e.g., <-1.0) | Potential silencer activity (reduces transcription) |

### Statistical Framework

- **Null distribution**: Negative control elements (scrambled sequences) define background
- **Test**: Compare each element's activity to the negative control distribution
- **Multiple testing**: Benjamini-Hochberg FDR across all tested elements
- **Effect size**: log2(activity ratio) relative to negative controls
- **Significance threshold**: FDR < 0.05 AND |log2FC| > 1.0 (typical, adjust per experiment)

### Integration with ENCODE Annotations

```python
# Correlate MPRA activity with ENCODE histone mark signals
# Elements with strong MPRA activity should show:
# - High H3K27ac signal (active enhancer mark)
# - Chromatin accessibility (ATAC-seq/DNase-seq signal)
# - TF binding (ChIP-seq signal at element)

# Elements with NO MPRA activity despite H3K27ac may be:
# - Context-dependent (active only in specific conditions)
# - False-positive biochemical marks
# - Silencer elements (negative activity in MPRA)
```

## STARR-seq Analysis

### Data Types and File Formats

| Data Type | Format | Description |
|----------|--------|-------------|
| Input library | BAM/FASTQ | Cloned genomic fragments |
| STARR-seq output | BAM/FASTQ | Self-transcribed fragments (enriched) |
| Signal tracks | bigWig | Enrichment over input |
| Peaks | BED | Identified enhancer elements |

### Analytical Workflow

```
Step 1: Alignment         → Map input and STARR-seq reads to genome
Step 2: Enrichment        → Calculate STARR-seq / input ratio
Step 3: Peak calling      → Identify enriched regions (enhancers)
Step 4: Quantification    → Measure enhancer strength per peak
Step 5: Integration       → Compare with ENCODE cCRE predictions
```

### STARRPeaker (Lee et al. 2020)

Purpose-built peak caller for STARR-seq data:

```bash
# Call peaks from STARR-seq
starrpeaker \
    --prefix output_prefix \
    --chromsize hg38.chrom.sizes \
    --blacklist ENCODE_blacklist_GRCh38.bed \
    -i input.bam \
    -o starrseq.bam \
    --threshold 0.05
```

Alternatively, standard peak callers can be applied to the enrichment:
```bash
# Using MACS2 on STARR-seq enrichment
macs2 callpeak -t starrseq.bam -c input.bam \
    -f BAM -g hs --nomodel \
    -n starr_enhancers -q 0.05
```

### Comparison with ENCODE cCRE Predictions

| STARR-seq Result | ENCODE cCRE Status | Interpretation |
|-----------------|-------------------|---------------|
| Active in STARR-seq | dELS or pELS | Validated enhancer |
| Active in STARR-seq | PLS | Promoter with enhancer activity |
| Active in STARR-seq | Not in cCRE catalog | Novel enhancer (or context-dependent) |
| Inactive in STARR-seq | dELS or pELS | Possible false positive cCRE, or context-dependent |
| Inactive in STARR-seq | Not in cCRE catalog | Confirmed non-enhancer |

### STARR-seq Caveats

- **Episomal context**: STARR-seq tests elements outside their native chromatin. Elements requiring specific chromatin context may fail to score.
- **Position effects**: The reporter construct itself introduces bias (minimal promoter, polyA signal placement).
- **Quantitative, not binary**: STARR-seq enrichment is continuous. Use a statistical threshold (e.g., input-normalized enrichment > 2-fold, FDR < 0.05) rather than arbitrary cutoffs.
- **Species considerations**: STARR-seq was originally developed in Drosophila (Arnold et al. 2013). Human STARR-seq requires modifications (ori-free constructs) to reduce plasmid replication artifacts.

## Integrating Screens with Epigenomic Data

### Overlay on ChromHMM States

For each functionally validated element, determine its chromatin state:

```
# Retrieve ChromHMM annotations for the cell type
# (Pre-computed by Roadmap Epigenomics for 111 reference epigenomes)

# Enrichment analysis: are screen hits preferentially in specific chromatin states?
# Expected: hits enriched in active enhancer (Enh, EnhG) and active promoter (TssA) states
# Unexpected enrichment in quiescent or heterochromatin states suggests novel regulatory mechanisms
```

### Correlate with ENCODE cCRE Classes

| cCRE Class | Expected Screen Hit Rate | Rationale |
|-----------|------------------------|-----------|
| PLS (Promoter-like) | 30–50% | Promoters are consistently active |
| pELS (Proximal enhancer-like) | 15–25% | Proximity to promoters increases detection |
| dELS (Distal enhancer-like) | 5–15% | Distal enhancers are often cell-type-specific |
| CTCF-only | <5% | Insulators rarely show enhancer activity |
| No cCRE overlap | 1–3% | Novel elements or context-dependent activity |

### ABC Model Integration (Nasser et al. 2021)

The Activity-By-Contact model predicts enhancer-gene links using ENCODE data. Cross-reference screen hits:

```
# For each CRISPR hit:
# 1. Check if the hit is predicted by ABC to regulate the observed target gene
# 2. ABC-predicted enhancers that are also CRISPR-validated are highest confidence
# 3. CRISPR hits NOT predicted by ABC may act through mechanisms ABC does not model
```

### GWAS Variant Enrichment in Screen-Validated Elements

Screen-validated elements provide the strongest evidence for variant interpretation:

```
# Workflow:
# 1. Identify GWAS variants in LD (r2 > 0.8) from gwas-catalog skill
# 2. Intersect with functionally validated enhancers
# 3. Variants in CRISPR-validated enhancers are highest-priority causal candidates
# 4. Test for enrichment: are GWAS variants over-represented in screen hits?

bedtools intersect \
    -a gwas_variants_ld.bed \
    -b crispr_validated_enhancers.bed \
    -wa -wb > gwas_in_validated_enhancers.bed
```

## Experimental Design Considerations

### Library Complexity

| Screen Type | Minimum Library Size | Recommended Coverage |
|------------|---------------------|---------------------|
| CRISPR (gene-level) | 4–6 guides per gene | 500x per guide |
| CRISPR (element-tiling) | 1 guide per ~100bp | 200x per guide |
| MPRA | 10–20 barcodes per element | 100x per barcode |
| STARR-seq | Genome-wide fragmentation | 10x genome coverage |

### Control Element Selection

**Positive controls** (expected to score):
- Known essential genes (for knockout screens)
- Validated enhancers from VISTA or previous CRISPR studies
- Strong constitutive promoters (e.g., CMV, EF1a for MPRA)

**Negative controls** (expected to show no effect):
- Non-targeting sgRNAs (CRISPR) — 100–1,000 random guides
- Scrambled sequences (MPRA) — sequence-matched but shuffled
- Gene deserts (STARR-seq) — genomic regions far from genes

### Cell Type Matching

**Critical**: The functional screen must be performed in a cell type that is biologically relevant to the regulatory elements being tested. An enhancer active in hepatocytes may show no MPRA activity in HEK293 cells.

| ENCODE Screen Cell Types | Tissue Relevance |
|-------------------------|-----------------|
| K562 (CML) | Hematopoietic lineage, Tier 1 |
| HepG2 | Liver / hepatocyte |
| GM12878 | B-lymphocyte, Tier 1 |
| WTC11 (iPSC) | Pluripotent cells and their differentiated derivatives |
| A549 | Lung epithelial |

When integrating screen data with ENCODE epigenomic data:
```
# Ensure cell type match
encode_search_experiments(assay_title="Histone ChIP-seq", target="H3K27ac", biosample_term_name="K562")
# Match the screen cell type exactly for meaningful correlation
```

### Power Analysis

| Elements Tested | Guides/Barcodes Per | Replicates | Expected Power (FDR<0.05, |FC|>1.5) |
|----------------|-------------------|-----------|--------------------------------------|
| 5,000 | 4 guides | 3 bio | ~80% for strong effects |
| 5,000 | 6 guides | 3 bio | ~90% for moderate effects |
| 50,000 | 2 guides | 2 bio | ~60% for strong effects only |

## Pitfalls & Edge Cases

- **CRISPR screen vs MPRA measure different things**: CRISPR screens test necessity (loss-of-function), while MPRA tests sufficiency (gain-of-function). An element can be MPRA-active but CRISPR-dispensable if redundant enhancers compensate.
- **MPRA context effects**: MPRA tests elements on episomal plasmids outside their native chromatin context. Elements that require specific chromatin states or 3D contacts may score negative in MPRA but be active in vivo.
- **STARR-seq input library bias**: STARR-seq results depend heavily on input library complexity. Low-complexity libraries produce false negatives. Always check input coverage before interpreting negative results.
- **Cell-type specificity of screens**: A CRISPR screen in K562 may miss enhancers active only in primary tissues. Screen results are specific to the cell type used — do not assume they generalize across tissues.
- **Effect size vs statistical significance**: In pooled CRISPR screens, large guide RNA libraries can produce statistically significant but biologically trivial effect sizes. Always set minimum effect size thresholds alongside p-value cutoffs.
- **Guide RNA efficiency confounds**: Poor guide RNA cutting efficiency creates false negatives in CRISPR screens. Use multiple guides per element and aggregate with MAGeCK or similar tools.

## Provenance Integration

Log all screen analysis operations:

`encode_track_experiment` accepts functional characterization experiment and series accessions.

```
encode_track_experiment(
    accession="ENCSR...",
    notes="CRISPR screen analysis for [cell type] regulatory elements"
)

encode_log_derived_file(
    file_path="/path/to/screen_results.tsv",
    source_accessions=["ENCSR...", "ENCFF..."],
    description="CRISPR screen hit list: [N] significant elements at FDR<0.05 from [total] tested in [cell type]",
    file_type="screen_results",
    tool_used="MAGeCK v0.5.9.5",
    parameters="mageck test -t treatment -c control --remove-zero both; FDR<0.05, |LFC|>0.5"
)

encode_log_derived_file(
    file_path="/path/to/screen_encode_integration.tsv",
    source_accessions=["ENCSR...(screen)", "ENCSR...(H3K27ac)", "ENCSR...(ATAC)"],
    description="Integration of [N] CRISPR hits with ENCODE cCREs and H3K27ac peaks in [cell type]. [X] hits overlap cCRE-ELS, [Y] overlap H3K27ac peaks",
    file_type="integrated_screen_annotation",
    tool_used="bedtools intersect + custom enrichment",
    parameters="GRCh38, bedtools v2.31.0, H3K27ac replicated peaks, ATAC-seq IDR thresholded peaks"
)
```

Link to relevant publications:
```
encode_link_reference(
    experiment_accession="ENCSR...",
    reference_type="pmid",
    reference_id="30612741",
    description="Gasperini et al. 2019 — CRISPRi screen methodology reference"
)
```

## Walkthrough: STARR-seq Enhancer Activity in K562

**Goal**: Find ENCODE STARR-seq enhancer calls in K562 and check which of them carry active-enhancer chromatin marks in the native genome.
**Context**: STARR-seq tests whether a fragment is sufficient to drive transcription, complementing observational epigenomic data. ENCODE stores it as a functional characterization experiment; `encode_search_experiments(assay_title="STARR-seq")` searches that type.

### Step 1: See which cell types have STARR-seq

```
encode_get_facets(search_type="File", assay_title="STARR-seq")
```

Expected output (facets abridged; counts are files, as of September 2026, and include every status):
```json
{
  "biosample_ontology.term_name": [
    {"term": "A549", "count": 883},
    {"term": "K562", "count": 128},
    {"term": "pancreas", "count": 64}
  ],
  "assembly": [
    {"term": "GRCh38", "count": 603},
    {"term": "mm10", "count": 35},
    {"term": "hg19", "count": 4}
  ],
  "lab.title": [
    {"term": "Tim Reddy, Duke", "count": 1003},
    {"term": "Mark Gerstein, Yale", "count": 186},
    {"term": "Kevin White, UChicago", "count": 54},
    {"term": "Haiyuan Yu, Cornell", "count": 29}
  ]
}
```

The Mark Gerstein lab is the lab of processed files (peak calls) on other labs' experiments. Counted as experiments (`encode_get_facets(assay_title="STARR-seq")`, every status), STARR-seq has A549 17, K562 8 and pancreas 4. `encode_search_experiments(assay_title="STARR-seq", biosample_term_name="K562")` lists the K562 experiments (released only, by default).

### Step 2: Find the K562 peak files

```
encode_search_files(assay_title="STARR-seq", output_type="peaks", file_format="bed", assembly="GRCh38", search_term="K562")
```

Expected output (fields abridged):
```json
{
  "results": [
    {"accession": "ENCFF394DBM", "output_type": "peaks", "file_format": "bed", "file_type": "bed bed6+", "file_size_human": "904.7 KB", "assembly": "GRCh38", "experiment_accession": "ENCSR858MPS", "experiment_assay": "STARR-seq", "biosample_summary": ""},
    {"accession": "ENCFF045TVA", "output_type": "peaks", "file_format": "bed", "file_type": "bed element enrichments", "file_size_human": "833.8 KB", "assembly": "GRCh38", "experiment_accession": "ENCSR858MPS", "experiment_assay": "STARR-seq", "biosample_summary": ""},
    {"accession": "ENCFF717VJK", "output_type": "peaks", "file_format": "bed", "file_type": "bed bed6+", "file_size_human": "654.7 KB", "assembly": "GRCh38", "experiment_accession": "ENCSR858MPS", "experiment_assay": "STARR-seq", "biosample_summary": ""}
  ],
  "total": 3,
  "limit": 25,
  "offset": 0,
  "has_more": false,
  "next_offset": null
}
```

**Interpretation**: All three come from ENCSR858MPS (K562, Kevin White lab); `biosample_summary` is empty for these files. Compare the three file pages to see how the peak sets differ before choosing one.

### Step 3: Download and track

```
encode_download_files(file_accessions=["ENCFF394DBM"], download_dir="/data/starr_k562")
encode_track_experiment(accession="ENCSR858MPS", notes="K562 STARR-seq enhancer calls")
```

### Step 4: Cross-reference with epigenomic marks

H3K27ac ChIP-seq and ATAC-seq are `Experiment` objects, so the usual tools find them:

```
encode_search_experiments(assay_title="Histone ChIP-seq", target="H3K27ac", biosample_term_name="K562")
encode_search_experiments(assay_title="ATAC-seq", biosample_term_name="K562")
```

```bash
# STARR-seq peaks that also carry H3K27ac in K562
bedtools intersect -a ENCFF394DBM.bed.gz -b k562_h3k27ac_peaks.bed -u > starr_with_h3k27ac.bed
```

**Interpretation**: STARR-seq peaks that are also marked by H3K27ac and open chromatin in K562 are active both in the episomal assay and in the native genome. Peaks without these marks can drive a reporter but may be silenced by their chromosomal context in K562.

### Integration with downstream skills
- Feed hit enhancer coordinates into → **peak-annotation** for target gene assignment
- Overlay with → **histone-aggregation** marks to validate enhancer chromatin state
- Check enhancer variants via → **clinvar-annotation** for disease associations
- Use with → **regulatory-elements** to classify hits as promoter-proximal, enhancer, or insulator

## Code Examples

### 1. Survey available functional screens by assay type

```
encode_get_facets(search_type="FunctionalCharacterizationExperiment", organism="Homo sapiens")
```

Expected output (facets abridged; counts are experiments, as of December 2026, and include every status):
```json
{
  "assay_title": [
    {"term": "Flow-FISH CRISPR screen", "count": 353},
    {"term": "MPRA", "count": 119},
    {"term": "proliferation CRISPR screen", "count": 78},
    {"term": "Control MPRA", "count": 48},
    {"term": "STARR-seq", "count": 36},
    {"term": "Control CRISPR screen", "count": 34},
    {"term": "FACS CRISPR screen", "count": 14}
  ],
  "biosample_ontology.term_name": [
    {"term": "K562", "count": 438},
    {"term": "HepG2", "count": 69},
    {"term": "WTC11", "count": 28},
    {"term": "A549", "count": 27},
    {"term": "GM12878", "count": 17}
  ]
}
```

For one assay title, the tool counts files:
```
encode_get_facets(search_type="File", assay_title="proliferation CRISPR screen")
```

Expected output (facets abridged; counts are files, as of September 2026, and include every status):
```json
{
  "biosample_ontology.term_name": [
    {"term": "K562", "count": 188},
    {"term": "WTC11", "count": 53},
    {"term": "HCT116", "count": 25}
  ],
  "output_type": [
    {"term": "reads", "count": 176},
    {"term": "guide quantifications", "count": 107},
    {"term": "perturbation signal", "count": 25},
    {"term": "element quantifications", "count": 18}
  ]
}
```

### 2. Find MPRA element quantifications (complementary functional assay)
```
encode_search_files(assay_title="MPRA", output_type="element quantifications", file_format="tsv", search_term="HepG2", limit=2)
```

Expected output (fields abridged):
```json
{
  "results": [
    {"accession": "ENCFF847LZR", "output_type": "element quantifications", "file_format": "tsv", "file_size_human": "12.3 MB", "assembly": "", "experiment_accession": "ENCSR979TSK", "experiment_assay": "MPRA"},
    {"accession": "ENCFF484JFE", "output_type": "element quantifications", "file_format": "tsv", "file_size_human": "818.3 MB", "assembly": "", "experiment_accession": "ENCSR045VPN", "experiment_assay": "MPRA"}
  ],
  "total": 152,
  "limit": 2,
  "offset": 0,
  "has_more": true,
  "next_offset": 2
}
```

These TSVs carry no assembly. Both parent experiments, ENCSR979TSK and ENCSR045VPN, are HepG2 MPRA from the Ryan Tewhey lab.

### 3. Find STARR-seq element quantifications
```
encode_search_files(assay_title="STARR-seq", output_type="element quantifications")
```

Expected output (results abridged):
```json
{
  "results": [
    {"accession": "ENCFF253GJJ", "output_type": "element quantifications", "file_format": "bed", "file_type": "bed element enrichments", "file_size_human": "2.2 MB", "assembly": "GRCh38", "experiment_assay": "STARR-seq"},
    {"accession": "ENCFF211ARS", "output_type": "element quantifications", "file_format": "bigBed", "file_type": "bigBed element enrichments", "file_size_human": "4.7 MB", "assembly": "GRCh38", "experiment_assay": "STARR-seq"}
  ],
  "total": 127,
  "limit": 25,
  "offset": 0,
  "has_more": true,
  "next_offset": 25
}
```

## Integration

| This skill produces... | Feed into... | Purpose |
|---|---|---|
| Significant enhancer hits (BED) | **peak-annotation** | Assign target genes to validated enhancers |
| Screen effect sizes per element | **regulatory-elements** | Classify functional elements by regulatory category |
| Validated enhancer coordinates | **histone-aggregation** | Confirm H3K27ac/H3K4me1 marks at functional enhancers |
| CRISPRi-sensitive regions | **accessibility-aggregation** | Verify open chromatin at functional elements |
| Enhancer-gene pairs | **hic-aggregation** | Validate via chromatin loop support |
| Functional variant coordinates | **variant-annotation** | Annotate GWAS variants at validated enhancers |
| Screen results table | **visualization-workflow** | Generate volcano plots and Manhattan plots of screen hits |
| Validated regulatory elements | **disease-research** | Connect functional enhancers to disease mechanisms |

## Related Skills

- `regulatory-elements` — Characterizing the candidate regulatory elements that screens validate. Screens test cCRE predictions.
- `search-encode` — Finding the ChIP-seq, ATAC-seq and other `Experiment`-type data used to annotate screen hits (screens themselves are found as described in "Finding ENCODE Screen Data")
- `variant-annotation` — Screen-validated elements provide the strongest evidence for GWAS variant interpretation
- `disease-research` — Functional screens identify disease-relevant regulatory elements for translational research
- `integrative-analysis` — Combining screen results with multi-omic ENCODE data layers
- `epigenome-profiling` — Building comprehensive epigenomic profiles to contextualize screen hits
- `quality-assessment` — Evaluating screen quality metrics (guide representation, replicate correlation, control enrichment)
- `gwas-catalog` — GWAS variants in screen-validated enhancers are highest-priority causal candidates
- `histone-aggregation` — Aggregated histone peaks provide the annotation layer for screen hit classification
- `accessibility-aggregation` — Chromatin accessibility at screen targets indicates guide delivery efficiency
- `data-provenance` — Document screen analysis parameters, tool versions, and thresholds for reproducibility
- `publication-trust` — Verify literature claims backing analytical decisions

## Presenting Results

When reporting functional screen analysis results, present:

- **Screen overview**: Assay type (CRISPRi/CRISPRa/MPRA/STARR-seq), cell type, number of elements tested, library complexity
- **Hit summary**: Number of significant hits at stated FDR threshold, effect size distribution
- **QC metrics**: Guide representation, replicate correlation, positive/negative control performance
- **cCRE overlap table**: How many hits overlap each ENCODE cCRE class (PLS, pELS, dELS, CTCF-only, none)
- **Chromatin state enrichment**: Are hits enriched in specific ChromHMM states?
- **Enhancer-gene links**: For CRISPR screens, which genes are regulated by validated enhancers?
- **Volcano plot guidance**: Plot -log10(FDR) vs. effect size (log2FC). Label top hits. Mark ENCODE cCRE-overlapping hits in a distinct color.
- **Manhattan-style visualization**: For genome-wide screens, plot effect sizes across chromosomes to show spatial distribution of hits.

Example summary:
```
CRISPR Screen Analysis: K562 CRISPRi (ENCSR...)
Elements tested:    5,920 candidate enhancers
Significant hits:   664 (11.2%) at FDR < 0.05
  - 423 overlap ENCODE cCRE-ELS (63.7% of hits)
  - 141 overlap cCRE-PLS (21.2% of hits)
  - 100 no cCRE overlap (15.1% — novel functional elements)
Median effect size:  22% reduction in target gene expression
Top hit:            ENCSR... element → MYC (62% reduction, FDR = 1.2e-15)
```

## For the request: "$ARGUMENTS"
