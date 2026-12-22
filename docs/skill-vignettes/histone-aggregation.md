# Histone Aggregation -- Union Peak Catalogs Across Experiments

> **Category:** Data Aggregation | **Tools Used:** `encode_search_experiments`, `encode_list_files`, `encode_download_files`, `encode_log_derived_file`

## What This Skill Does

Builds a comprehensive map of histone mark binding for a tissue by merging narrowPeak files from multiple ENCODE experiments into a single union peak set. The core principle: if a mark is detected in ANY sample, it CAN bind there -- we want the UNION of all detections, not a consensus.

## When to Use This

- You need to answer "where does this mark bind in my tissue?" by combining peaks across donors and labs.
- You are building a tissue-level regulatory catalog with maximum sensitivity -- singletons included.

## Example Session

A scientist aggregates all H3K27ac peaks across human pancreas tissue experiments.

### Step 1: Find H3K27ac Experiments on Pancreas

```
encode_search_experiments(
    assay_title="Histone ChIP-seq", target="H3K27ac",
    organ="pancreas", biosample_type="tissue", status="released", limit=50
)
```

Twelve experiments are returned from three labs (Bernstein/Broad, Ren/UCSD, Costello/UCSF), each from a different donor (ages 16-61, both sexes). Two of them (Costello, ENCSR324JDC and ENCSR492PXH) are endocrine pancreas (islets); the rest are pancreas or body of pancreas.

### Step 2: Quality-Gate the Experiments

Each search result carries its audit counts. ENCSR492PXH (Costello) has `audit_error_count: 1` and is excluded; the other 11 have no ERROR flags. Only two of the 11, ENCSR520BIM and ENCSR029SIG, have two biological replicates. The other nine are single-replicate tissue experiments, which is common, and are kept: the union approach does not require replication.

### Step 3: Choose One Peak File per Experiment

ENCODE does not run IDR on histone ChIP-seq, so there are no IDR thresholded peaks to download. The peak files are `replicated peaks` (experiments with 2+ biological replicates) and `pseudoreplicated peaks` (the only set for single-replicate experiments; a replicated experiment has one too, and it can be the preferred default), all `bed narrowPeak`:

```
encode_list_files(
    experiment_accession="ENCSR520BIM", file_format="bed",
    output_type="replicated peaks", assembly="GRCh38"
)
```

```json
{
  "files": [
    {"accession": "ENCFF412SNU", "file_type": "bed narrowPeak", "output_type": "replicated peaks", "assembly": "GRCh38", "biological_replicates": [1, 2], "file_size_human": "1.7 MB", "preferred_default": false, "date_created": "2020-12-11T19:39:28.868246+00:00"},
    {"accession": "ENCFF292JKC", "file_type": "bed narrowPeak", "output_type": "replicated peaks", "assembly": "GRCh38", "biological_replicates": [1, 2], "file_size_human": "2.0 MB", "preferred_default": true, "date_created": "2016-10-30T22:11:48.235627+00:00"}
  ],
  "total": 2,
  "has_more": false,
  "next_offset": null
}
```

The two files come from two runs of the ENCODE pipeline. Keep one per experiment -- here the newer ENCFF412SNU, which belongs to the experiment's default analysis (that analysis flags its pseudoreplicated peaks, ENCFF731GWD, as the preferred default, so its replicated peaks show `preferred_default: false`) -- so that one experiment cannot count twice. The same call gives ENCFF906FPM for ENCSR029SIG, and `output_type="pseudoreplicated peaks"` gives the files of the nine single-replicate experiments.

### Step 4: Download the Peak Files

```
encode_download_files(
    file_accessions=["ENCFF412SNU", "ENCFF906FPM", "ENCFF062NKK", "ENCFF987GGX", "ENCFF271OHD", "ENCFF610VHP",
                     "ENCFF714JDQ", "ENCFF498SSN", "ENCFF654QRM", "ENCFF659NCA", "ENCFF450OXP"],
    download_dir="/data/h3k27ac_pancreas/peaks", organize_by="flat"
)
```

All 11 files are GRCh38 narrowPeak, saved under their ENCODE names as gzipped files (`ENCFF412SNU.bed.gz`, ...) and verified by MD5 checksum.

### Step 5: Blacklist Filter + SignalValue Filter

Two per-sample noise filters are applied BEFORE merging. First, remove artifact-prone regions with the ENCODE Blacklist v2 (Amemiya et al. 2019; 636 regions for GRCh38). Then keep the top 75% of peaks by signalValue, i.e. drop the bottom quartile. The 25th-percentile cut-off is a heuristic noise filter, not a published threshold (see the skill's `references/signal-filtering.md`), and samples with fewer than 1,000 peaks are left unfiltered. Each sample has a different signal distribution, so thresholds are computed per sample:

```bash
cd /data/h3k27ac_pancreas/peaks
for f in ENCFF*.bed.gz; do
    id="${f%.bed.gz}"
    # Remove blacklisted regions (centromeres, telomeres, rDNA repeats); bedtools reads .gz directly
    bedtools intersect -a "$f" -b hg38-blacklist.v2.bed -v > "$id.bl.narrowPeak"
    # Keep the top 75% by signalValue (column 7); sets under 1,000 peaks are kept whole
    TOTAL=$(wc -l < "$id.bl.narrowPeak")
    if [ "$TOTAL" -lt 1000 ]; then
        cp "$id.bl.narrowPeak" "$id.qf.narrowPeak"
    else
        LINE_25=$(echo "$TOTAL" | awk '{printf "%d", $1 * 0.25}')
        THRESHOLD=$(sort -k7,7n "$id.bl.narrowPeak" | awk -v line="$LINE_25" 'NR==line{print $7}')
        awk -v t="$THRESHOLD" '$7 >= t' "$id.bl.narrowPeak" > "$id.qf.narrowPeak"
    fi
done
```

### Step 6: Union Merge with bedtools

Tag peaks with their file accession, concatenate, sort, and merge. H3K27ac is a narrow mark -- no gap tolerance needed:

```bash
# Tag each sample with its accession in the name column
for f in ENCFF*.qf.narrowPeak; do
    awk -v sid="${f%.qf.narrowPeak}" 'BEGIN{OFS="\t"} {$4=sid; print}' "$f" > "${f%.qf.narrowPeak}.tagged.bed"
done

# Concatenate, sort, merge -- count_distinct avoids inflating support
cat ENCFF*.tagged.bed | bedtools sort -i - > all_peaks.sorted.bed
bedtools merge -i all_peaks.sorted.bed -c 4,7,9 -o count_distinct,max,max \
    > ../h3k27ac_pancreas_union.bed
```

Output columns: chr, start, end, n_samples, max_signalValue, max_qValue. Using `count_distinct` on column 4 ensures overlapping peaks from the same sample count as one.

### Step 7: Confidence Annotation and Report

With N = 11 samples, HIGH means detected in at least half of them (6 or more):

```bash
awk -v N=11 '{
    if ($4 >= N*0.5) conf="HIGH";
    else if ($4 >= 2) conf="SUPPORTED";
    else conf="SINGLETON";
    print $0"\t"conf"\t"$4"/"N
}' /data/h3k27ac_pancreas/h3k27ac_pancreas_union.bed > /data/h3k27ac_pancreas/h3k27ac_pancreas_union.annotated.bed
```

The report to the user lists:

```
Input:        11 experiments, 11 donors, 3 labs (ENCSR492PXH excluded: ERROR audit)
Peak files:   2 replicated peaks + 9 pseudoreplicated peaks, GRCh38 bed narrowPeak
Peaks in:     total after the per-sample filters
Union peaks:  number of merged regions, split into
                HIGH (6-11 samples), SUPPORTED (2-5 samples), SINGLETON (1 sample)
Coverage:     bp covered by the union set, as a fraction of GRCh38
```

The counts depend on the files and filters, so they are not quoted here. Singletons are NOT discarded. A peak detected in one donor is a real binding event -- individual variation and antibody lot differences explain absence in other samples, not that presence is spurious.

### Step 8: Log Provenance

```
encode_log_derived_file(
    file_path="/data/h3k27ac_pancreas/h3k27ac_pancreas_union.annotated.bed",
    source_accessions=["ENCSR520BIM", "ENCSR029SIG", "ENCSR612BWE", "ENCSR596PFU", "ENCSR748TFF", "ENCSR868ZOR",
                       "ENCSR245GEV", "ENCSR137ZID", "ENCSR432DPY", "ENCSR324JDC", "ENCSR402HFW"],
    description="Union H3K27ac peaks across 11 pancreas tissue samples, confidence-annotated",
    file_type="aggregated_peaks", tool_used="bedtools merge v2.31.0",
    parameters="blacklist=hg38-blacklist.v2.bed; signalValue>=25th pctl per sample (sets under 1000 peaks unfiltered); merge -d 0"
)
```

## Key Principles

- **Filter noise per-sample, not post-merge.** Each experiment has a different signal distribution. A universal threshold biases toward high-depth samples.
- **Union, not consensus.** For cataloging questions ("where CAN this mark bind?"), requiring presence in N/M samples discards real biology. Consensus is for high-confidence subsets only.
- **One peak file per experiment.** Histone experiments have `replicated peaks` or `pseudoreplicated peaks`, sometimes from more than one pipeline run; pick one so no experiment is counted twice.
- **Broad marks need gap tolerance.** H3K27me3 and H3K9me3 span 10-100kb domains, and ENCODE provides them as narrowPeak only -- use `bedtools merge -d 1000` for those marks instead of the overlap-only merge shown here.

## Related Skills

- **accessibility-aggregation** -- Same union approach for ATAC-seq and DNase-seq open chromatin regions.
- **peak-annotation** -- Annotate the union peak set with nearest genes and genomic features.
- **regulatory-elements** -- Combine union peaks from multiple marks to identify enhancers and promoters.
- **pipeline-chipseq** -- Process raw FASTQ data through the ENCODE Toolkit ChIP-seq pipeline, an independent Nextflow workflow that follows ENCODE standards, before aggregation.

---

*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
