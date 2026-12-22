---
name: hic-aggregation
description: Build comprehensive chromatin contact maps by aggregating Hi-C loop calls (BEDPE) across multiple ENCODE experiments, donors, and labs. Use when the user wants to answer "what regions are in 3D contact in my tissue?" by creating a union catalog of chromatin loops. Handles resolution-aware anchor matching, cross-lab variation, and Hi-C-specific quality metrics.
---

# Aggregate Hi-C Chromatin Contacts Across Studies

## When to Use

- User wants to build a comprehensive catalog of chromatin loops from multiple Hi-C experiments
- User asks "what regions are in 3D contact in my tissue?" or "aggregate loop calls across donors"
- User needs a union catalog of BEDPE loops with resolution-aware anchor matching
- User wants to identify high-confidence loops supported by multiple experiments
- Example queries: "aggregate Hi-C loops for K562", "combine chromatin contacts across labs", "find consensus TAD boundaries in liver"

Build a comprehensive catalog of chromatin loops for a tissue/cell type by merging BEDPE loop calls from multiple ENCODE Hi-C experiments.

## Scientific Rationale

**The question**: "What regions are in 3D physical contact in my tissue?"

Like histone marks and accessibility, chromatin loops are a **detection question**. If a loop between Region A and Region B is detected in one donor but not another, the contact is still real — individual variation, sequencing depth, and computational resolution explain absence. We want the **union of all detected contacts**.

### Key Concepts

**Hi-C data** measures pairwise chromatin interactions genome-wide. After processing:
- **Contact matrix** (`.hic` file): Genome-wide interaction frequencies at multiple resolutions
- **Loop calls** (BEDPE): Statistically significant point interactions (loops) identified by algorithms like HICCUPS or Juicer
- **TAD boundaries**: Topologically associating domain boundaries
- **Compartments**: A/B compartment assignments

**BEDPE format** (Paired-End BED):
```
chr1  start1  end1  chr2  start2  end2  name  score  strand1  strand2  [extra columns]
```
Each row represents a contact between two genomic anchor regions. The first six columns are always the two anchors.

**ENCODE Hi-C loop files** are HiCCUPS output from Juicer, served gzipped (`ENCFF....bedpe.gz`):
- Files from the ENCODE processing pipeline start with two `#` header lines: the column names and `# juicer_tools version ...`. Older lab-submitted files have only the column-name line.
- 24 columns. Files from juicer_tools 2.13.07 append 9 localizer columns (`highRes_start_1` ... `localPeakID`), which are `NA` when unset, for 33 in total.
- `name`, `score`, `strand1` and `strand2` (columns 7-10) are `.`. The significance values are in columns 12-20:

| Column(s) | Field(s) |
|-----------|----------|
| 11 | color |
| 12 | observed |
| 13-16 | expectedBL, expectedDonut, expectedH, expectedV |
| 17-20 | fdrBL, fdrDonut, fdrH, fdrV |
| 21-24 | numCollapsed, centroid1, centroid2, radius |

- Anchor widths can differ within one file (for example 1, 2, 5 and 10 kb), because HiCCUPS merges calls made at several resolutions.

### Literature Support
- **Loop Catalog** (Reyna et al. 2025, Genome Biology): Database of loop calls from 1,334 HiChIP samples (over 1,000 distinct) and 44 high-resolution Hi-C samples, with more than 4.19M unique loops at 5 kb resolution. Loops were called at 5, 10 and 25 kb. A precedent for pooling loop calls from many samples into one catalog.
- **AQuA Tools** (Chakraborty et al. 2025, Bioinformatics): Shell and R command-line tools for BEDPE operations, including union and intersection of loop sets.
- **mariner** (Davis et al. 2024, Bioinformatics): R/Bioconductor package for Hi-C data that clusters and merges loop pairs across files within a set distance (`mergePairs`).
- **ENCODE Blacklist** (Amemiya et al. 2019, Scientific Reports, 1,372 citations): Problematic genomic regions to filter from loop anchors. [DOI](https://doi.org/10.1038/s41598-019-45839-z)
- **Mustache** (Roayaei Ardakany et al. 2020, Genome Biology, 165 citations): Multi-scale loop caller that recovers more validated loops than HICCUPS. Different callers produce discordant loop sets.
- **Wolff et al. 2022** (GigaScience): Benchmark showing loop callers intersect by **~50% at most** — critical context for why union approach is necessary.

## Step 1: Find All Available Hi-C Data

ENCODE files Hi-C experiments under several assay titles: mostly `intact Hi-C` and `in situ Hi-C`, plus a few `dilution Hi-C` and plain `Hi-C`. The portal matches `assay_title` exactly, so run one search per title and merge the results:

```
encode_search_experiments(
    assay_title="intact Hi-C",
    organ="pancreas",           # user's tissue of interest
    biosample_type="tissue",
    limit=100
)
encode_search_experiments(
    assay_title="in situ Hi-C",
    organ="pancreas",
    biosample_type="tissue",
    limit=100
)
```

Present a summary to the user:
- Total Hi-C experiments
- Labs represented
- Unique donors/biosamples
- Resolution(s) available (check experiment metadata)

Use `encode_get_facets` to check availability, again once per assay title:
```
encode_get_facets(assay_title="intact Hi-C", organ="pancreas")
encode_get_facets(assay_title="in situ Hi-C", organ="pancreas")
```

**Note**: Hi-C data is computationally expensive to produce, so there are typically fewer experiments per tissue than ChIP-seq or ATAC-seq. Even 2-3 experiments can be valuable for union catalogs.

## Step 2: Quality-Gate Each Experiment

```
encode_get_experiment(accession="ENCSR...")
```

### Hi-C Quality Checks
- Audit status: no ERROR flags
- **Sequencing depth**: 400M+ valid read pairs for loop calling at 5-10 kb resolution
- **Cis/trans ratio**: >60% cis contacts expected (low cis suggests noisy library)
- **Hi-C-specific QC**: Library complexity, PCR duplicate rate
- Has loop calls (BEDPE output) — not all Hi-C experiments have called loops
- Resolution: at least 5-10kb resolution for loop detection

The MCP tools do not return valid read pairs or cis/trans ratio. Read them from the quality metrics on the experiment's page at encodeproject.org; the audit counts from `encode_get_experiment` flag experiments whose metrics fall below ENCODE's thresholds.

### Include if:
- Has BEDPE loop calls at consistent resolution
- Passes ENCODE audit (no ERROR flags)
- Adequate sequencing depth for loop resolution

### Exclude if:
- ERROR audit flags
- Only contact matrices without loop calls
- Very low sequencing depth (<200M valid pairs — insufficient for loop calling)

Track all included experiments:
```
encode_track_experiment(accession="ENCSR...")
```

## Step 3: Download Loop Call Files

For each experiment, get BEDPE loop calls:

```
# Search for loop/interaction files
encode_list_files(
    experiment_accession="ENCSR...",
    file_format="bedpe",
    assembly="GRCh38"
)

# Or ask for loop calls by output type
encode_list_files(
    experiment_accession="ENCSR...",
    output_type="loops",
    assembly="GRCh38"
)

# Or contact domains
encode_list_files(
    experiment_accession="ENCSR...",
    output_type="contact domains",
    assembly="GRCh38"
)
```

**File selection priority:**
1. **Chromatin interactions** (loop calls from HICCUPS or similar)
2. **Contact domains** (TADs — different analysis, handle separately)
3. **Replicated loops** (if available)

Prefer `preferred_default=True` files when available.

```
encode_download_files(
    file_accessions=["ENCFF...", ...],
    download_dir="/path/to/data/hic_loops",
    organize_by="flat"
)
```

Validate the downloaded BEDPE files before filtering. The report gives the detected
anchor resolution, which Step 4 needs; gzipped inputs are read directly.

```bash
python3 scripts/validate_loops.py sample.bedpe [--min-distance 20000] [--expected-resolution 10000]
```

The awk and bedtools steps below read plain text, so decompress each file first (`gunzip -k ENCFF....bedpe.gz`).

## Step 4: Understanding Hi-C Resolution and Anchors

### Critical: Resolution-Aware Processing

Hi-C loop anchors are **binned regions**, not precise positions. The resolution determines anchor size:

| Resolution | Anchor Width | Best For | Typical Loop Count |
|-----------|-------------|---------|-------------------|
| 5 kb | 5,000 bp | Fine-scale promoter-enhancer loops | More loops |
| 10 kb | 10,000 bp | Standard analysis | Moderate |
| 25 kb | 25,000 bp | Large-scale domain contacts | Fewer loops |

**All loops being merged must be at the same resolution**, or anchors must be harmonized to a common resolution.

### Harmonizing Resolution
If experiments have loops called at different resolutions, or a file mixes anchor widths (ENCODE HiCCUPS files do):
```bash
# Expand 5kb anchors to 10kb resolution; '#' header lines pass through unchanged,
# and all other columns are kept (Step 5b needs the HiCCUPS columns)
awk -v res=10000 'BEGIN{OFS="\t"} /^#/{print; next} {
    # Bin anchor 1
    $2 = int($2/res) * res
    $3 = $2 + res
    # Bin anchor 2
    $5 = int($5/res) * res
    $6 = $5 + res
    print
}' fine_res_loops.bedpe > harmonized_loops.bedpe
```

## Step 5: Per-Sample Filtering

### 5a. ENCODE Blocklist Filtering (Amemiya et al. 2019)
Remove loops with anchors in artifact-prone regions (download from https://github.com/Boyle-Lab/Blacklist/blob/master/lists/hg38-blacklist.v2.bed.gz):
```bash
# Filter loops where EITHER anchor overlaps a blocklist region
gunzip -k hg38-blacklist.v2.bed.gz

# First, extract anchor 1 and anchor 2 as separate BED files
awk 'BEGIN{OFS="\t"} {print $1,$2,$3,NR}' sample.bedpe > anchors1.bed
awk 'BEGIN{OFS="\t"} {print $4,$5,$6,NR}' sample.bedpe > anchors2.bed

# Find anchor rows NOT in blocklist
bedtools intersect -a anchors1.bed -b hg38-blacklist.v2.bed -v | cut -f4 > clean_rows_1.txt
bedtools intersect -a anchors2.bed -b hg38-blacklist.v2.bed -v | cut -f4 > clean_rows_2.txt

# Keep only rows where BOTH anchors pass
comm -12 <(sort clean_rows_1.txt) <(sort clean_rows_2.txt) > clean_rows.txt
awk 'NR==FNR{a[$1];next} FNR in a' clean_rows.txt sample.bedpe > sample.filtered.bedpe
```

### 5b. Enrichment Filtering
The `score` column (col 8) of ENCODE loop files is `.`, so it cannot be used. Every loop in the file has already passed HiCCUPS's FDR cutoff (default 0.1), and the donut FDR (col 18) of the calls is usually far below that, so an FDR cut removes little. Rank loops by donut enrichment instead, observed (col 12) / expectedDonut (col 14), and drop the weakest 25%:
```bash
# Needs the HiCCUPS columns: a file with fewer than 14 columns has nothing to rank, so skip this step for it
awk '!/^#/ && NF < 14 {print "not HiCCUPS output: skip Step 5b" > "/dev/stderr"; exit 1}' sample.filtered.bedpe
# Keep the top 75% by enrichment (true distribution quantile, not range-based)
awk 'BEGIN{OFS="\t"} /^#/{next} $14 + 0 > 0 {print $12 / $14, $0}' sample.filtered.bedpe | \
    sort -k1,1g > sample.ranked.tmp
DROP=$(awk 'END{printf "%d", NR * 0.25}' sample.ranked.tmp)
tail -n +$((DROP + 1)) sample.ranked.tmp | cut -f2- > sample.qfiltered.bedpe
```

### 5c. Remove Self-Ligation Artifacts
Loops where both anchors are very close are likely artifacts:
```bash
# Remove loops where anchors are on same chromosome and < 20kb apart
awk '{
    if ($1 != $4) print $0;  # inter-chromosomal: keep (rare but real)
    else if (($5 - $3) >= 20000) print $0;  # > 20kb apart: keep
}' sample.qfiltered.bedpe > sample.clean.bedpe
```

## Step 6: Union Merge of Loops

### The Paired-Region Matching Problem

Unlike peaks (single regions), loops are **pairs of regions**. Two loops match if **both anchors overlap**:

```
Loop 1:  [anchor1A]--------[anchor1B]
Loop 2:    [anchor2A]------[anchor2B]
```

These should merge if anchor1A overlaps anchor2A AND anchor1B overlaps anchor2B.

Both methods below read each sample's `*.clean.bedpe` directly, one file per sample, and count **distinct samples** per loop. A sample can put more than one call into the same bin pair (rare at 10 kb in ENCODE HiCCUPS files, more common at coarser bins), and counting calls would then overstate support.

### Method A: Loop IDs from Binned Anchors (awk)

```bash
# 1. Bin anchors to the resolution to build a loop ID; tag each call with its file (sample)
# 2. Group calls by loop ID
# 3. Count distinct samples per loop ID
# ENCODE HiCCUPS files are intra-chromosomal with anchor 1 upstream of anchor 2;
# for other sources, put anchors in that order first (see Method B)
awk -v res=10000 'BEGIN{OFS="\t"} /^#/{next} {
    loop_id = $1 ":" int($2/res)*res "-" $4 ":" int($5/res)*res
    print loop_id, FILENAME, $1, $2, $3, $4, $5, $6
}' sample*.clean.bedpe | \
sort -k1,1 -k2,2 | \
awk 'BEGIN{OFS="\t"} {
    if ($1 != prev_id) {
        if (NR > 1) print chr1, start1, end1, chr2, start2, end2, n_samples
        prev_id = $1; prev_sample = $2
        chr1=$3; start1=$4; end1=$5; chr2=$6; start2=$7; end2=$8
        n_samples = 1
    } else {
        if ($2 != prev_sample) { n_samples++; prev_sample = $2 }
        # Expand anchors to encompass all overlapping calls
        if ($4 < start1) start1 = $4
        if ($5 > end1) end1 = $5
        if ($7 < start2) start2 = $7
        if ($8 > end2) end2 = $8
    }
} END {
    if (NR > 0) print chr1, start1, end1, chr2, start2, end2, n_samples
}' > union_loops.bedpe
# Columns: chr1, start1, end1, chr2, start2, end2, n_supporting_samples
```

### Method B: Resolution-Binned Approach

Every anchor is binned to a fixed resolution; loops that fall in the same pair of bins are the same loop.

```bash
# Bin each sample's loop anchors, tagging every row with its file (sample)
awk -v res=10000 'BEGIN{OFS="\t"} /^#/{next} {
    a1_start = int($2/res) * res
    a1_end = a1_start + res
    a2_start = int($5/res) * res
    a2_end = a2_start + res
    # Canonical ordering
    if ($1 < $4 || ($1 == $4 && a1_start <= a2_start))
        print $1, a1_start, a1_end, $4, a2_start, a2_end, FILENAME
    else
        print $4, a2_start, a2_end, $1, a1_start, a1_end, FILENAME
}' sample*.clean.bedpe | \
sort -u | \
cut -f1-6 | \
sort -k1,1 -k2,2n -k4,4 -k5,5n | \
uniq -c | \
awk 'BEGIN{OFS="\t"} {print $2,$3,$4,$5,$6,$7,$1}' > union_loops_binned.bedpe
# sort -u keeps one row per (loop, sample); uniq -c then counts samples
# Columns: chr1, start1, end1, chr2, start2, end2, n_supporting_samples
```

### Method C: Using Specialized Tools

**mariner** (R/Bioconductor):
```r
library(mariner)
# read.table skips the '#' header lines (comment.char = "#" is the default)
loops <- lapply(bedpe_files, read.table, sep = "\t")
# as_ginteractions takes one data.frame, so convert each file's anchor columns separately
gi <- lapply(loops, function(d) as_ginteractions(d[, 1:6], starts.in.df.are.0based = TRUE))
merged <- mergePairs(gi, radius = 10000)  # 10kb tolerance
```

**AQuA Tools** (shell and R; installed from https://github.com/axiotl/aqua-tools, which sets up `union_bedpe` as an alias for `union_bedpe.sh`):
```bash
# Merges pairs whose two anchors both overlap and prints the six anchor columns (no support count).
# It rejects '#' lines, so pass the header-free *.clean.bedpe files.
union_bedpe -P sample1.clean.bedpe -P sample2.clean.bedpe > union_aqua.bedpe
```

## Step 7: Confidence Annotation

Given N total experiments:

| Confidence | Criteria | Interpretation |
|-----------|----------|----------------|
| **High** | Detected in >=50% of samples | Constitutive loop, present across individuals |
| **Supported** | Detected in 2+ samples | Likely real, some variation |
| **Singleton** | Detected in 1 sample only | May be individual-specific or depth-dependent |

```bash
awk -v N=4 '{
    if ($7 >= N*0.5) conf="HIGH";
    else if ($7 >= 2) conf="SUPPORTED";
    else conf="SINGLETON";
    print $0"\t"conf"\t"$7"/"N
}' union_loops_binned.bedpe > union_loops.annotated.bedpe
```

**Context for singletons**: Hi-C loop detection is very sensitive to sequencing depth. Many singletons may simply be under-powered in other samples rather than biologically absent.

## Step 8: Separate Analysis for TADs and Compartments

**TAD boundaries** and **A/B compartments** require different aggregation than loops:

### TAD Boundaries
TAD boundaries are single genomic positions. Aggregate like narrow peaks:
```bash
# Extract TAD boundary BED from contact domain files
# Each boundary is a narrow region
cat tad_boundaries_sample*.bed | \
bedtools sort -i - | \
bedtools merge -i - -d 40000 -c 1 -o count > union_tad_boundaries.bed
# 40kb gap tolerance because TAD boundaries are resolution-dependent
```

### A/B Compartments
Compartment calls (eigenvector sign at each bin) should be aggregated by majority vote:
```bash
# For each resolution bin, assign A or B based on majority of samples
# This is more complex and typically done in R/Python
```

## Step 9: Log Provenance

```
encode_log_derived_file(
    file_path="/path/to/union_loops.annotated.bedpe",
    source_accessions=["ENCSR...", "ENCSR...", ...],
    description="Union chromatin loops across N pancreas Hi-C experiments",
    file_type="aggregated_loops",
    tool_used="bedtools + custom merge at 10kb resolution",
    parameters="blocklist filtered, donut enrichment (observed/expectedDonut) >= 25th pctl, self-ligation >= 20kb removed, 10kb resolution binning"
)
```

## Step 10: Summary Statistics

Report to the user:
- Total input experiments: N
- Experiments passing QC: M
- Resolution used: Xkb
- Total loops before merge: X
- Union loops after merge: Y
- High-confidence loops: Z (≥50% support)
- Supported loops: W (2+ support)
- Singleton loops: V (1 sample only)
- Distance distribution: median and range of loop sizes (anchor-to-anchor)
- Inter-chromosomal loops: count (expect very few)

## Pitfalls Specific to Hi-C Data

1. **Resolution mismatch**: Loop calls at 5kb vs 25kb resolution will have very different anchor sizes. Always harmonize to a common resolution before merging.

2. **Sequencing depth sensitivity**: Loop calling requires deep sequencing (400M+ valid pairs). Shallowly sequenced experiments will call far fewer loops — this is under-detection, not absence.

3. **Algorithm differences are LARGE**: Wolff et al. 2022 (GigaScience) found that the HiCExplorer, HiCCUPS, HOMER, chromosight, cooltools, Fit-Hi-C 2 and Peakachu loop callers **intersect by ~50% at most**. Mustache, not part of that comparison, recovers more validated loops than HiCCUPS (Roayaei Ardakany et al. 2020). If mixing callers, note this in provenance — and this discordance is itself a reason to prefer the union approach.

4. **Orientation matters**: BEDPE anchors should be canonically ordered (anchor1 < anchor2 by genomic coordinate) before merging to avoid duplicate counting.

5. **Inter-chromosomal contacts**: These are rare but real. Handle separately — they cannot be distance-filtered.

6. **Distance distribution**: Most loops are 100kb-2Mb. Very short-range contacts (<20kb) are often noise from undigested chromatin. Very long-range (>10Mb) are rare.

7. **Do NOT mix assemblies**: All files must be GRCh38 or all hg19. Hi-C resolution binning makes liftOver of loops particularly error-prone.

8. **TADs vs loops**: These are different features. TADs are domains (regions), loops are point contacts (pairs). Do not mix them in the same union.

9. **Micro-C as complement**: Micro-C achieves higher resolution than Hi-C and can detect sub-TAD loops. Treat Micro-C loops as compatible with Hi-C loops in a union (Mustache works on both). ENCODE has no released Micro-C experiments, so Micro-C loops come from the user's own data or other sources.

## Walkthrough: Building a Cross-Tissue Loop Catalog for the MYC Locus

**Goal**: Aggregate Hi-C chromatin loops across tissues to identify conserved and tissue-specific 3D contacts at the MYC gene locus.
**Context**: Cancer research — MYC is regulated by distal enhancers via chromatin looping.

### Step 1: Find Hi-C experiments across tissues

```
encode_search_experiments(assay_title="intact Hi-C", organism="Homo sapiens", limit=50)
encode_search_experiments(assay_title="in situ Hi-C", organism="Homo sapiens", limit=50)
```

Expected output of the first call (results abridged; totals as of September 2026):
```json
{
  "results": [
    {"accession": "ENCSR874EIH", "assay_title": "intact Hi-C", "biosample_summary": "Homo sapiens right lobe of liver tissue female adult (41 years)", "status": "released"},
    {"accession": "ENCSR498AFT", "assay_title": "intact Hi-C", "biosample_summary": "Homo sapiens heart left ventricle tissue female adult (59 years)", "status": "released"},
    {"accession": "ENCSR569OBN", "assay_title": "intact Hi-C", "biosample_summary": "Homo sapiens stomach tissue female adult (53 years)", "status": "released"}
  ],
  "total": 340,
  "limit": 50,
  "offset": 0,
  "has_more": true,
  "next_offset": 50
}
```

**Interpretation**: 340 released human intact Hi-C experiments, plus 98 in situ Hi-C from the second call. Most are cell lines; 84 of the intact Hi-C experiments are tissues. Select 5–10 spanning diverse tissue types for cross-tissue comparison.

### Step 2: List loop files for each experiment

```
encode_list_files(experiment_accession="ENCSR874EIH", file_format="bedpe", assembly="GRCh38")
```

Expected output (the file records are under `files`; 2 of the 5 records shown, fields abridged):
```json
{
  "files": [
    {"accession": "ENCFF859TNL", "output_type": "contact domains", "file_format": "bedpe", "preferred_default": true, "file_size_human": "135.4 KB"},
    {"accession": "ENCFF961GKA", "output_type": "loops", "file_format": "bedpe", "preferred_default": true, "file_size_human": "270.6 KB"}
  ],
  "total": 5,
  "has_more": false,
  "next_offset": null
}
```

**Interpretation**: The 5 bedpe files are two loops files, two contact domains files and one chromatin stripes file. Use "loops" files for loop aggregation. Contact domains are TADs and chromatin stripes are a separate feature, not loops. When an experiment has several loops files, take the one with `preferred_default: true`.

### Step 3: Download loop files

```
encode_download_files(file_accessions=["ENCFF961GKA", "ENCFF702BOL", "ENCFF483FPD"], download_dir="/data/hic_loops")
```

Expected output (one of the three `downloaded` entries shown):
```json
{
  "downloaded": [
    {
      "accession": "ENCFF961GKA",
      "file_path": "/data/hic_loops/ENCFF961GKA.bedpe.gz",
      "file_size": 277085,
      "file_size_human": "270.6 KB",
      "success": true,
      "error": "",
      "md5_verified": true
    }
  ],
  "errors": [],
  "summary": {
    "total_requested": 3,
    "successful": 3,
    "failed": 0,
    "total_size": 1974311,
    "total_size_human": "1.9 MB"
  }
}
```

### Step 4: Aggregate loops with resolution-aware anchor matching

Apply union merge across tissues:
- Decompress the files and harmonize anchors to one resolution (see "Harmonizing Resolution")
- Merge with Step 6 Method A; with one loops file per tissue, `n_supporting_samples` is the number of tissues
- Filter: require ≥2 tissue support for conserved loops

### Step 5: Filter to MYC locus

```bash
# MYC locus: chr8:127,700,000-128,000,000
awk '$1=="chr8" && $2>=127700000 && $3<=128000000' union_loops.bedpe > myc_loops.bedpe
```

**Interpretation**: Loops anchored at the MYC promoter connecting to distal enhancers. Conserved loops (≥3 tissues) likely represent fundamental regulatory architecture; tissue-specific loops may drive context-dependent MYC activation.

### Integration with downstream skills
- Feed loop anchors into → **peak-annotation** for gene assignment at anchor regions
- Overlay with → **histone-aggregation** H3K27ac peaks to identify active enhancer-promoter loops
- Cross-reference loop-disrupting variants via → **variant-annotation**
- Visualize in → **ucsc-browser** as interaction tracks

## Code Examples

### 1. Survey available Hi-C data by tissue
```
encode_get_facets(assay_title="intact Hi-C", organism="Homo sapiens")
```

Repeat with `assay_title="in situ Hi-C"`. Expected output (facet field names are the top-level keys; counts as of September 2026, all statuses):
```json
{
  "biosample_ontology.organ_slims": [
    {"term": "blood", "count": 103},
    {"term": "bodily fluid", "count": 103}
  ]
}
```

### 2. Get details for a specific Hi-C experiment
```
encode_get_experiment(accession="ENCSR545YBD")
```

Expected output (fields abridged):
```json
{
  "accession": "ENCSR545YBD",
  "assay_title": "in situ Hi-C",
  "biosample_summary": "Homo sapiens K562",
  "assembly": ["GRCh38", "hg19"],
  "bio_replicate_count": 4,
  "status": "released",
  "lab": "Erez Aiden, Baylor",
  "audit_error_count": 0,
  "audit_not_compliant_count": 0,
  "audit_warning_count": 8,
  "audit_internal_action_count": 2
}
```

### 3. Compare loop sets between two cell types

Both experiments must already be tracked; otherwise the tool returns `{"error": "Experiment ... not tracked. Track it first."}`.
```
encode_compare_experiments(accession1="ENCSR382RFU", accession2="ENCSR545YBD")
```

Expected output:
```json
{
  "experiment_1": {"accession": "ENCSR382RFU", "assay": "in situ Hi-C", "biosample": "Homo sapiens GM12878"},
  "experiment_2": {"accession": "ENCSR545YBD", "assay": "in situ Hi-C", "biosample": "Homo sapiens K562"},
  "verdict": "COMPATIBLE_WITH_CAVEATS",
  "recommendation": "These experiments can be compared, but the warnings should be addressed in your analysis.",
  "compatible_aspects": [
    "Same organism: Homo sapiens",
    "Same assembly: GRCh38, hg19",
    "Same assay: in situ Hi-C",
    "Same biosample type: cell line",
    "Same organ: blood, bodily fluid",
    "Same lab: Erez Aiden, Baylor"
  ],
  "issues": [],
  "warnings": [
    "Different replication: unreplicated vs isogenic."
  ]
}
```

## Integration

| This skill produces... | Feed into... | Purpose |
|---|---|---|
| Union loop catalog (BEDPE) | **peak-annotation** | Assign genes to loop anchors |
| Conserved loop coordinates | **histone-aggregation** | Overlay H3K27ac at anchors to find active enhancer-promoter loops |
| Tissue-specific loops | **accessibility-aggregation** | Check if loop anchors overlap open chromatin |
| Loop anchor BED intervals | **variant-annotation** | Find GWAS/clinical variants disrupting loop anchors |
| Loop anchor coordinates | **liftover-coordinates** | Convert hg19 loops to GRCh38 |
| Aggregated loop statistics | **visualization-workflow** | Generate loop frequency heatmaps |
| Loop-gene assignments | **disease-research** | Connect loop disruptions to disease phenotypes |

## Related Skills

- **histone-aggregation**: Loop anchors often overlap with H3K27ac/H3K4me1 peaks — integrate with histone union sets to annotate loop function
- **accessibility-aggregation**: Loop anchors frequently coincide with accessible chromatin — validate loops by requiring anchor accessibility
- **regulatory-elements**: Use loops to connect distal enhancers (H3K27ac) to target promoters (H3K4me3)
- **epigenome-profiling**: Loops add 3D context to 1D chromatin state maps
- **pipeline-hic**: Process raw Hi-C data through the full ENCODE-aligned pipeline
- **batch-analysis**: Batch processing workflows for systematic Hi-C loop aggregation
- **publication-trust**: Verify literature claims backing analytical decisions

## Presenting Results

- Present aggregated loops as: chr | anchor1_start | anchor1_end | anchor2_start | anchor2_end | sample_count | resolution. Show loop statistics. Suggest: "Would you like to check if any GWAS variants overlap loop anchors?"

## For the request: "$ARGUMENTS"
