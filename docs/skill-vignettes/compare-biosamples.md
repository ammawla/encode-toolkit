# Compare Biosamples -- Finding Tissue-Specific Enhancers Across Organs

> **Category:** Analysis | **Tools Used:** `encode_get_facets`, `encode_search_experiments`, `encode_track_experiment`, `encode_compare_experiments`, `encode_list_files`, `encode_download_files`, `encode_log_derived_file`

## What This Skill Does

Guides systematic comparison of ENCODE experiments across different biosamples to identify tissue-specific regulatory elements and cross-tissue differences. Handles availability mapping, compatibility checking, batch effect detection, and file selection.

## When to Use This

- You want to find enhancers active in one tissue but not another.
- You need to verify that two experiments from different organs are technically comparable.
- You are designing a multi-tissue comparison and need to map data availability.

## Example Session

A scientist compares H3K27ac ChIP-seq between pancreas and liver tissue to identify pancreas-specific enhancers -- regulatory elements that drive tissue identity (Heintzman et al. 2009).

### Step 1: Map Data Availability

Before committing to a comparison, check what exists for each tissue.

```
encode_get_facets(organ="pancreas", assay_title="Histone ChIP-seq", organism="Homo sapiens", biosample_type="tissue")
encode_get_facets(organ="liver", assay_title="Histone ChIP-seq", organism="Homo sapiens", biosample_type="tissue")
```

The target facet lists H3K27ac for both organs: 12 experiments on pancreas tissue and 8 on liver tissue. The facets count every status; the Step 2 searches (released only) return 12 and 7, all with GRCh38 files. Sufficient for a cross-tissue comparison.

### Step 2: Search for Matched Experiments

```
encode_search_experiments(
    assay_title="Histone ChIP-seq", target="H3K27ac",
    organ="pancreas", biosample_type="tissue", limit=10
)
encode_search_experiments(
    assay_title="Histone ChIP-seq", target="H3K27ac",
    organ="liver", biosample_type="tissue", limit=10
)
```

Select one experiment per tissue, matching on biosample type, life stage, and assembly:

| Accession | Organ | Biosample | Life Stage | Replication | Lab | Audit |
|---|---|---|---|---|---|---|
| ENCSR612BWE | pancreas | pancreas tissue, male, 34 years | adult | unreplicated | Bing Ren, UCSD | WARNING: 6 |
| ENCSR230IMS | liver | liver tissue, male, 31 years | adult | unreplicated | Bradley Bernstein, Broad | WARNING: 8 |

Both are adult male tissue, same assay and target. The lab difference is a known batch effect risk (Leek et al. 2010), but unavoidable here -- document it.

### Step 3: Track and Check Compatibility

```
encode_track_experiment(accession="ENCSR612BWE", notes="Cross-tissue H3K27ac - pancreas")
encode_track_experiment(accession="ENCSR230IMS", notes="Cross-tissue H3K27ac - liver")

encode_compare_experiments(accession1="ENCSR612BWE", accession2="ENCSR230IMS")
```

The compatibility report returns verdict `COMPATIBLE_WITH_CAVEATS`: organism, assembly (GRCh38 and hg19), assay, biosample type (tissue), and target all match. Two warnings are raised -- organ (pancreas vs liver) and lab (Bing Ren, UCSD vs Bradley Bernstein, Broad). The organ difference is the variable of interest, so that is expected. The lab difference is the real concern: for publication-grade analysis, include a second pair from matching labs, or verify via PCA that signal clusters by tissue rather than by lab.

### Step 4: Select Files, Download, and Compare

Histone ChIP-seq has no IDR thresholded peaks; its peak files are replicated peaks or pseudoreplicated peaks, and an experiment with a single replicate has only pseudoreplicated peaks. Both experiments here are unreplicated, so use pseudoreplicated peaks (narrowPeak) for both -- never mix replicated peaks from one tissue with pseudoreplicated peaks from another, as the stringency difference confounds biology.

```
encode_list_files(
    experiment_accession="ENCSR612BWE", file_format="bed",
    output_type="pseudoreplicated peaks", assembly="GRCh38", preferred_default=True
)
```

Each experiment returns two such bed files, one from its ENCODE3 processing and one from its ENCODE4 processing. Take the ENCODE4 file of each: ENCFF062NKK for pancreas (pipeline v1.5.1) and ENCFF805YRQ for liver (pipeline v1.7.0), and record the pipeline version difference.

```
encode_download_files(
    file_accessions=["ENCFF062NKK", "ENCFF805YRQ"],
    download_dir="/data/cross_tissue/h3k27ac", organize_by="experiment"
)
```

After blacklist filtering (Amemiya et al. 2019), find tissue-specific peaks:

```bash
# Pancreas-specific enhancers: present in pancreas, absent in liver
bedtools intersect -a pancreas_h3k27ac.narrowPeak -b liver_h3k27ac.narrowPeak -v \
    > pancreas_specific_h3k27ac.bed

# Constitutive elements: shared between both tissues
bedtools intersect -a pancreas_h3k27ac.narrowPeak -b liver_h3k27ac.narrowPeak -u \
    > shared_h3k27ac.bed
```

Expected: enhancer peaks are predominantly tissue-specific (~95% not shared across all tissues per Andersson et al. 2014), while promoter-proximal H3K27ac is largely constitutive.

### Step 5: Log Provenance

```
encode_log_derived_file(
    file_path="/data/cross_tissue/h3k27ac/pancreas_specific_h3k27ac.bed",
    source_accessions=["ENCSR612BWE", "ENCSR230IMS", "ENCFF062NKK", "ENCFF805YRQ"],
    description="Pancreas-specific H3K27ac peaks absent in liver",
    file_type="differential_peaks",
    tool_used="bedtools intersect v2.31.0",
    parameters="bedtools intersect -a pancreas.bed -b liver.bed -v; blacklist=hg38-blacklist.v2.bed"
)
```

## Key Principles

- **H3K27ac at enhancers is the best tissue discriminator.** If you can only compare one mark, start here (Heintzman et al. 2009, Roadmap 2015).
- **Organ mismatch is the signal, not a problem.** In cross-tissue comparisons, the compatibility tool will flag the organ difference -- that is expected and correct.
- **Lab mismatch is the noise.** When experiments come from different labs, verify that signal clusters by tissue (biology) not by lab (batch). Use CTCF or housekeeping promoters as batch-effect controls.
- **Same file type across all tissues.** Use one peak output type and one assembly for every tissue: replicated peaks for Histone ChIP-seq (pseudoreplicated peaks for all when any tissue has a single replicate); IDR thresholded peaks for TF ChIP-seq and ATAC-seq.

## Related Skills

- **histone-aggregation** -- Merge peaks across multiple experiments for the SAME tissue before cross-tissue comparison.
- **quality-assessment** -- Evaluate each experiment's quality before including it in a comparison.
- **integrative-analysis** -- Layer RNA-seq, ATAC-seq, and ChIP-seq for deeper cross-tissue characterization.
- **regulatory-elements** -- Annotate tissue-specific peaks as enhancers, promoters, or insulators.
- **data-provenance** -- Record comparison parameters and derived files for reproducibility.

---

*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
