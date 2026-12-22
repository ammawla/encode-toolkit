# Integrative Analysis -- Multi-Omic Regulatory Element Discovery

> **Category:** Analysis | **Tools Used:** `encode_get_facets`, `encode_search_experiments`, `encode_list_files`, `encode_download_files`, `encode_compare_experiments`, `encode_track_experiment`, `encode_log_derived_file`

## What This Skill Does

Combines multiple ENCODE data types into a multi-layered analysis to answer questions no single assay can address alone. Covers compatibility checks, file matching, batch effect detection, integration strategy, validation, and provenance.

## When to Use This

- You need to overlap peaks from different assays to find active regulatory elements.
- You are linking enhancers to target genes using accessibility, histone marks, and expression.
- You need to define chromatin states from a panel of histone marks using ChromHMM.

## Example Session

A scientist wants to identify active enhancers near expressed genes in human liver by integrating H3K27ac ChIP-seq, ATAC-seq, and RNA-seq.

### Step 1: Explore Availability and Search Each Layer

```
encode_search_experiments(assay_title="Histone ChIP-seq", target="H3K27ac", organ="liver", biosample_type="tissue", limit=50)
encode_search_experiments(assay_title="ATAC-seq", organ="liver", biosample_type="tissue", limit=50)
encode_search_experiments(assay_title="total RNA-seq", organ="liver", biosample_type="tissue", limit=50)
```

| Layer | Accession | Biosample | Lab | Audit |
|---|---|---|---|---|
| H3K27ac | ENCSR779ISJ | right lobe of liver, female adult (47 years) | Bradley Bernstein, Broad | WARNING: 8, INTERNAL_ACTION: 2 |
| ATAC-seq | ENCSR516CPW | right lobe of liver, female adult (47 years) | Michael Snyder, Stanford | WARNING: 2, INTERNAL_ACTION: 3 |
| total RNA-seq | ENCSR323GUF | right lobe of liver, female adult (47 years) | Barbara Wold, Caltech | INTERNAL_ACTION: 3 |

All three layers come from the same donor (ENCDO912EIY), which removes donor-to-donor variation. Each layer comes from a different lab, so lab is a batch variable to record in the provenance. All three experiments are unreplicated (one biological replicate each), so the result is descriptive, not a statistical comparison.

### Step 2: Track and Verify Compatibility

```
encode_track_experiment(accession="ENCSR779ISJ")
encode_track_experiment(accession="ENCSR516CPW")
encode_compare_experiments(accession1="ENCSR779ISJ", accession2="ENCSR516CPW")
```

The verdict is COMPATIBLE_WITH_CAVEATS: same organism, assembly (GRCh38), and biosample type, with warnings for the different assays (expected in a multi-omic design), the organs, and the different labs (batch effects possible). The organ warning comes from the comparison, not the samples: both experiments list the same three organ terms (liver, endocrine gland, exocrine gland), but in different orders, and the tool compares the lists in order. The tool does not compare donors; the biosample summaries show the shared donor.

### Step 3: Download Matched Files

ENCODE names peak sets differently per assay. These histone and ATAC-seq experiments have "pseudoreplicated peaks" (a histone experiment has no "IDR thresholded peaks"), so each call sets the output type for its assay:

```
encode_list_files(experiment_accession="ENCSR779ISJ", file_format="bed", output_type="pseudoreplicated peaks", assembly="GRCh38", preferred_default=True)
encode_list_files(experiment_accession="ENCSR516CPW", file_format="bed", output_type="pseudoreplicated peaks", assembly="GRCh38", preferred_default=True)
encode_list_files(experiment_accession="ENCSR323GUF", file_format="tsv", output_type="gene quantifications", assembly="GRCh38", preferred_default=True)
```

Each call returns an object whose `files` list holds one file (`total` 1): ENCFF271HJI (H3K27ac narrowPeak), ENCFF318SNW (ATAC-seq narrowPeak), and ENCFF701OLG (RSEM gene quantifications, GENCODE V29).

```
encode_download_files(
    file_accessions=["ENCFF271HJI", "ENCFF318SNW", "ENCFF701OLG"],
    download_dir="/data/liver_integration", organize_by="experiment"
)
```

All files are GRCh38 and MD5-verified.

### Step 4: Integrate -- Peak Overlap to Find Active Elements

Blacklist-filter both peak sets, then intersect H3K27ac with ATAC-seq open chromatin. The overlap holds active promoters as well as enhancers, so remove elements within 2 kb of a GENCODE V29 TSS (the annotation the RNA-seq was quantified against) to keep distal candidates:
```bash
# Blacklist filter (Amemiya et al. 2019; hg38-blacklist.v2.bed, 636 regions)
bedtools intersect -a ENCFF271HJI.bed.gz -b hg38-blacklist.v2.bed -v > h3k27ac.clean.bed
bedtools intersect -a ENCFF318SNW.bed.gz -b hg38-blacklist.v2.bed -v > atac.clean.bed

# Active elements: H3K27ac peaks overlapping open chromatin
bedtools intersect -a h3k27ac.clean.bed -b atac.clean.bed -wa -u > active_elements_liver.bed

# One TSS per gene from GENCODE V29 (chrom, TSS-1, TSS, gene_id)
gzip -cd gencode.v29.primary_assembly.annotation_UCSC_names.gtf.gz \
  | awk -F'\t' '$3 == "gene" {match($9, /gene_id "[^"]+"/); id = substr($9, RSTART + 9, RLENGTH - 10); tss = ($7 == "+") ? $4 : $5; print $1, tss - 1, tss, id}' OFS='\t' \
  > gencode_v29_tss.bed

# Distal candidates: no TSS within 2 kb
bedtools window -a active_elements_liver.bed -b gencode_v29_tss.bed -w 2000 -v > distal_active_liver.bed
```

### Step 5: Filter by Expression (TPM >= 1, within 500 kb of TSS)

The gene quantification TSV has no coordinates: column 1 is the GENCODE gene_id and column 6 is TPM. Select expressed genes, take their TSSs from the BED above, and keep the distal elements near one:
```bash
awk -F'\t' 'NR > 1 && $6 >= 1 {print $1}' ENCFF701OLG.tsv > expressed_genes.txt
awk -F'\t' 'NR == FNR {keep[$1]; next} $4 in keep' expressed_genes.txt gencode_v29_tss.bed > liver_expressed_tss.bed
bedtools window -a distal_active_liver.bed -b liver_expressed_tss.bed -w 500000 -u \
    > enhancers_near_expressed_genes.bed
```

### Step 6: Results

```
H3K27ac peaks (after blacklist):       50,240  (of 50,466)
ATAC-seq peaks (after blacklist):     246,752  (of 250,058)
H3K27ac overlapping ATAC-seq:          44,153  (87.9% of H3K27ac)
ATAC-seq overlapping H3K27ac:          95,220  (38.6% of ATAC-seq)
Within 2 kb of a TSS (promoters):      16,178  (36.6% of active elements)
Distal active elements:                27,975
Expressed genes (TPM >= 1):            13,050
Distal elements near expressed genes:  26,826  (95.9% of distal elements)
```

The asymmetric overlap is expected: ATAC-seq detects all open chromatin (promoters, insulators, poised elements), while H3K27ac marks only active regions. As a known-biology check, ALB, APOB, and CYP3A4 each have an H3K27ac + ATAC-seq element within 1 kb of the TSS and TPM above 600 in this sample. A 500 kb window keeps almost every distal element, so it is a loose filter; assign elements to genes with the ABC model (Hi-C contacts) or a tighter window before interpreting targets.

### Step 7: Log Provenance

```
encode_log_derived_file(
    file_path="/data/liver_integration/enhancers_near_expressed_genes.bed",
    source_accessions=["ENCSR779ISJ", "ENCSR516CPW", "ENCSR323GUF", "ENCFF271HJI", "ENCFF318SNW", "ENCFF701OLG"],
    description="Distal liver H3K27ac + ATAC-seq elements (no TSS within 2 kb) within 500 kb of genes with TPM >= 1",
    file_type="integrative_peaks", tool_used="bedtools v2.31.1",
    parameters="blacklist=hg38-blacklist.v2.bed; intersect -wa -u; GENCODE V29 TSS window -w 2000 -v; window -w 500000 -u; TPM>=1"
)
```

## Key Principles

- **Same assembly is non-negotiable.** Never mix GRCh38 and hg19 without explicit liftOver.
- **Match file types within each assay.** Use the same output type and pipeline version across all experiments of an assay; peak output types differ between assays (histone ChIP-seq: "replicated peaks" or "pseudoreplicated peaks"; TF ChIP-seq: "IDR thresholded peaks").
- **Report overlap in both directions.** Asymmetric overlap is biologically meaningful -- it reveals what fraction of each assay's features participate in the joint signal.
- **Validate with independent data.** Cross-layer confirmation (peaks + expression) is the minimum standard.

## Related Skills

- **regulatory-elements** -- Classify the integrated peak set into promoters, enhancers, and insulators.
- **epigenome-profiling** -- Build a full epigenomic profile for a biosample before integration.
- **histone-aggregation** / **accessibility-aggregation** -- Build union catalogs across donors before integrating.
- **data-provenance** -- Generate a publication-ready methods section from the provenance chain.

---

*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
