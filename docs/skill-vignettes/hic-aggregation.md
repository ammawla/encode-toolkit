# Hi-C Aggregation -- Union Catalogs of Chromatin Loops

> **Category:** Data Aggregation | **Tools Used:** `encode_search_experiments`, `encode_search_files`, `encode_download_files`, `encode_track_experiment`, `encode_log_derived_file`

## What This Skill Does

Builds a comprehensive catalog of chromatin loops (BEDPE) for a tissue by merging loop calls across multiple ENCODE Hi-C experiments, donors, and labs. Uses resolution-aware anchor matching to create a union set of both constitutive and individual-specific 3D contacts.

## Why Union Matters for Hi-C

Loop callers disagree substantially. Wolff et al. 2022 (GigaScience) compared HiCExplorer, HiCCUPS, HOMER, chromosight, cooltools, Fit-Hi-C 2 and Peakachu and found their loop sets intersect by roughly 50% at most. The Loop Catalog (Reyna et al. 2025, Genome Biology) pooled loop calls from 1,334 HiChIP samples and 44 Hi-C samples into one catalog of more than 4.19M unique loops, a precedent for combining calls across samples. If a loop is detected in one donor but absent in another, the contact is real; absence reflects depth or caller sensitivity.

## Example Session

### Scientist's Request

> "I need all known chromatin loops in human brain tissue. Build me a union catalog from ENCODE Hi-C data."

### Step 1: Find Hi-C Experiments and Download Loop Calls

ENCODE files Hi-C experiments under several assay titles (`intact Hi-C`, `in situ Hi-C`, `dilution Hi-C`, `Hi-C`, `capture Hi-C`), and the portal matches `assay_title` exactly. As of September 2026 all released human brain tissue Hi-C is `intact Hi-C`: 5 experiments (dorsolateral prefrontal cortex, posterior cingulate gyrus, head of caudate nucleus). For other tissues, repeat the search with `in situ Hi-C`.

```
encode_search_experiments(
    assay_title="intact Hi-C", organ="brain", biosample_type="tissue",
    organism="Homo sapiens", status="released", limit=50)
```

Search for the loop files directly. The 5 experiments have 12 GRCh38 loops files; `preferred_default=True` keeps one per experiment:

```
encode_search_files(
    assay_title="intact Hi-C", organ="brain",
    output_type="loops", file_format="bedpe", assembly="GRCh38",
    preferred_default=True, limit=50)
```

ENCODE loop files are HiCCUPS output from Juicer, served gzipped (`ENCFF....bedpe.gz`) with `#` header lines. Each row is one loop: the first six columns are the two anchors, `name`, `score` and the two strands (columns 7-10) are `.`, and the significance values (observed, expected, FDR) are in columns 12-20 (24 columns, or 33 in files from juicer_tools 2.13.07):

```
chr1  1200000  1205000  chr1  1450000  1455000  .  .  .  .  <color>  <observed>  <expectedBL>  ...
```

Download the files and track each source experiment:

```
encode_download_files(
    file_accessions=["ENCFF186VRA", "ENCFF915NNQ", "ENCFF467KEZ", "ENCFF730RTY", "ENCFF216IAK"],
    download_dir="/data/hic_brain_loops", organize_by="experiment")
encode_track_experiment(accession="ENCSR538WAP")   # repeat for each of the 5 experiments
```

The awk steps below read plain text, so decompress each file first (`gunzip -k ENCFF....bedpe.gz`).

### Step 2: Resolution-Aware Anchor Matching

Hi-C loop anchors are binned regions. A 5kb experiment produces 5,000 bp anchors; a 10kb experiment produces 10,000 bp anchors. Merging them directly creates false mismatches, and ENCODE HiCCUPS files mix anchor widths within one file (for example 1, 2, 5 and 10 kb) because HiCCUPS merges calls made at several resolutions. Harmonize every file first:

```bash
# Re-bin anchors to 10kb resolution; '#' header lines pass through unchanged
# and all other columns are kept
awk -v res=10000 'BEGIN{OFS="\t"} /^#/{print; next} {
    $2 = int($2/res) * res; $3 = $2 + res
    $5 = int($5/res) * res; $6 = $5 + res
    print
}' fine_res_loops.bedpe > harmonized.bedpe
```

### Step 3: Union Merge

After blocklist and short-range filtering, each sample's loops are in one `*.clean.bedpe` file. Bin the anchors into a loop ID, then count **distinct samples** per loop; a sample can put more than one call into the same bin pair, and counting calls would overstate support:

```bash
# ENCODE HiCCUPS files are intra-chromosomal with anchor 1 upstream of anchor 2;
# put anchors from other sources in that order first
awk -v res=10000 'BEGIN{OFS="\t"} /^#/{next} {
    id = $1 ":" int($2/res)*res "-" $4 ":" int($5/res)*res
    print id, FILENAME, $1, $2, $3, $4, $5, $6
}' sample*.clean.bedpe | sort -k1,1 -k2,2 | \
awk 'BEGIN{OFS="\t"} {
    if ($1 != prev) {
        if (NR > 1) print c1, s1, e1, c2, s2, e2, n
        prev = $1; ps = $2; c1 = $3; s1 = $4; e1 = $5; c2 = $6; s2 = $7; e2 = $8; n = 1
    } else if ($2 != ps) { n++; ps = $2 }
} END { if (NR > 0) print c1, s1, e1, c2, s2, e2, n }' > union_loops.bedpe
# Columns: chr1, start1, end1, chr2, start2, end2, n_supporting_samples
```

Alternatively, mariner (Davis et al. 2024) clusters loop pairs across files within a set distance with `mergePairs()`, and AQuA Tools (Chakraborty et al. 2025) merges pairs whose two anchors both overlap with `union_bedpe` (no distance tolerance and no support count).

### Step 4: Annotate Caller Concordance

With N source experiments, label each loop by detection breadth:

| Label | Criterion | Meaning |
|---|---|---|
| HIGH | >=50% of samples | Constitutive loop across individuals |
| SUPPORTED | 2+ samples | Likely real, some donor variation |
| SINGLETON | 1 sample | May reflect depth or individual biology |

Singletons are not noise -- many validate when depth increases.

### Step 5: Log Provenance

```
encode_log_derived_file(
    file_path="/data/hic_brain_loops/union_loops.annotated.bedpe",
    source_accessions=["ENCSR538WAP", "ENCSR169JKC", "ENCSR165UJN", "ENCSR874HTT", "ENCSR968JCS"],
    description="Union chromatin loops across 5 brain intact Hi-C experiments",
    file_type="aggregated_loops", tool_used="awk resolution-binned merge at 10kb",
    parameters="blocklist filtered, self-ligation >=20kb, 10kb resolution binning")
```

## Key Pitfalls

- **Never mix assemblies.** Hi-C resolution binning makes liftOver error-prone. Use GRCh38 throughout.
- **Resolution mismatch silently inflates counts.** Always harmonize anchor widths before merging.
- **Loops are not TADs.** Loops are paired anchors; TADs are domains. Aggregate them separately.
- **Short-range artifacts.** Remove anchor pairs less than 20kb apart -- typically undigested chromatin.
- **No score column.** The `score` column of ENCODE loop files is `.`. To rank loops, use donut enrichment, observed (column 12) / expectedDonut (column 14).

## Related Skills

- **histone-aggregation** -- Annotate loop anchors with H3K27ac/H3K4me1 for enhancer-promoter contacts.
- **accessibility-aggregation** -- Validate loop anchors by requiring overlap with accessible chromatin.
- **pipeline-hic** -- Process raw Hi-C FASTQ through the ENCODE-aligned pipeline.
- **regulatory-elements** -- Connect distal enhancers to target promoters via loop-based linkage.

---

*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
