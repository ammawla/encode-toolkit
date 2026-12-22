# Accessibility Aggregation -- Union Catalogs from ATAC-seq and DNase-seq

> **Category:** Data Aggregation | **Tools Used:** `encode_search_experiments`, `encode_list_files`, `encode_download_files`, `encode_log_derived_file`

## What This Skill Does

Builds a comprehensive open chromatin map by merging ATAC-seq and DNase-seq narrowPeak files into a union peak set. Both assays detect nucleosome-depleted regions through different enzymes (Tn5 transposase vs. DNase I). Corces et al. 2017 showed ~75% overlap, making a combined union scientifically justified.

## When to Use This

- You need a complete catalog of accessible regions, not just one assay's view.
- ENCODE has DNase-seq from earlier phases and ATAC-seq from newer submissions for your organ.
- You are building regulatory element maps and need accessibility as the foundation layer.

## Example Session

> "Build a union chromatin accessibility map for human liver using all available ATAC-seq and DNase-seq."

### Step 1: Search for Both Assay Types

```
encode_search_experiments(assay_title="ATAC-seq", organ="liver", biosample_type="tissue", limit=50)
encode_search_experiments(assay_title="DNase-seq", organ="liver", biosample_type="tissue", limit=50)
```

The search is limited to Homo sapiens and released experiments by default:

```
ATAC-seq (8):   ENCSR607BTF (M,45y), ENCSR373TDL (F,53y), ENCSR952SPO (F,16y), ENCSR836FIL (M,40y),
                ENCSR516CPW (F,47y), ENCSR624ODL (F,61y), ENCSR685ZMP (F,41y), ENCSR124NNL (M,67y)  -- michael-snyder
DNase-seq (10): ENCSR164TBP (F,16y), ENCSR608NWP (F,16y), ENCSR628NEA (M,45y), ENCSR802ZYE (M,45y),
                ENCSR909HFI (F,53y), ENCSR933GMM (F,41y), ENCSR131KDD (F,16y), ENCSR824IRT (F,41y),
                ENCSR158YXM (2 embryos), ENCSR562FNN (2 embryos)  -- john-stamatoyannopoulos
```

Four DNase-seq experiments stay out of this adult map: ENCSR131KDD and ENCSR824IRT have only "bed bed3+" peaks on GRCh38 (no signalValue or qValue column), and ENCSR158YXM and ENCSR562FNN pool embryonic donors. The other 6 DNase-seq experiments come from 4 of the 8 ATAC-seq donors, so the merge below counts donors, not experiments.

### Step 2: Find and Download Peak Files

```
encode_list_files(experiment_accession="ENCSR607BTF", file_format="bed",
    output_type="IDR thresholded peaks", assembly="GRCh38", status="released")
encode_list_files(experiment_accession="ENCSR628NEA", file_format="bed",
    output_type="peaks", assembly="GRCh38", status="released", preferred_default=True)
```

ATAC-seq experiments get IDR thresholded peaks; DNase-seq has no IDR outputs, so it gets the preferred_default Hotspot2 "peaks" narrowPeak file. Each reply is `{"files": [...], "total": N, "has_more": ..., "next_offset": ...}`. Without `status="released"` the ATAC-seq call also returns revoked files (ENCSR607BTF has a revoked IDR thresholded peaks file, ENCFF912IDR). Every experiment gives one file except ENCSR909HFI, which returns ENCFF558OLX (archived ENCODE3 analysis) and ENCFF905THS (ENCODE4 analysis); keep ENCFF905THS.

```
encode_download_files(
    file_accessions=["ENCFF347HUL","ENCFF522FNJ","ENCFF958VMM","ENCFF658LHI",
                     "ENCFF912MCC","ENCFF012SCX","ENCFF425EJD","ENCFF654SUU",
                     "ENCFF629FBJ","ENCFF030GBB","ENCFF096WOZ","ENCFF644RPH",
                     "ENCFF905THS","ENCFF912XTH"],
    download_dir="/data/liver/accessibility", organize_by="flat")
```

### Step 3: Filter -- Blacklist, Signal, and ATAC Artifacts

Write `samples.tsv` with each file's accession, its donor (from the experiment's biosample) and its assay, one file per line:

```
ENCFF347HUL ENCDO757VPQ atac
ENCFF522FNJ ENCDO793LXB atac
ENCFF958VMM ENCDO575EGL atac
ENCFF658LHI ENCDO392CRK atac
ENCFF912MCC ENCDO912EIY atac
ENCFF012SCX ENCDO186XRB atac
ENCFF425EJD ENCDO575WHY atac
ENCFF654SUU ENCDO747MSG atac
ENCFF629FBJ ENCDO575EGL dnase
ENCFF030GBB ENCDO575EGL dnase
ENCFF096WOZ ENCDO757VPQ dnase
ENCFF644RPH ENCDO757VPQ dnase
ENCFF905THS ENCDO793LXB dnase
ENCFF912XTH ENCDO575WHY dnase
```

```bash
while read -r f donor assay; do
    # 3a. ENCODE blacklist removal (Amemiya et al. 2019)
    gzip -dc "$f.bed.gz" | bedtools intersect -a stdin -b hg38-blacklist.v2.bed -v > "$f.bl.bed"
    # 3b. Per-sample signalValue filter (remove bottom 25%)
    THR=$(sort -k7,7n "$f.bl.bed" | awk -v p="$(wc -l < "$f.bl.bed")" 'NR==int(p*0.25){print $7}')
    awk -v t="$THR" '$7 >= t' "$f.bl.bed" > "$f.qf.bed"
    # 3c. ATAC-only: remove Tn5 insertion artifacts (<50 bp peaks), then tag each peak with the donor
    if [ "$assay" = atac ]; then awk '($3 - $2) >= 50' "$f.qf.bed"; else cat "$f.qf.bed"; fi \
        | awk -v sid="$donor" 'BEGIN{OFS="\t"}{$4=sid; print}' > "$f.tagged.bed"
done < samples.tsv
```

### Step 4: Union Merge

```bash
cat *.tagged.bed | bedtools sort -i - | \
    bedtools merge -i - -c 4,7,9 -o count_distinct,max,max \
    > liver_union_accessible.bed
# Output: chr, start, end, n_donors, max_signalValue, max_qValue
# DNase Hotspot2 narrowPeak files set qValue (column 9) to -1, so max_qValue
# is -1 for regions supported only by DNase peaks
```

No gap tolerance (`-d 0`) -- accessibility peaks are narrow/point-source. Counting unique donors keeps a donor profiled by both assays, or by two DNase-seq experiments, from counting twice.

### Step 5: Annotate Confidence and Inspect Output

```bash
awk -v N=8 '{
    if ($4 >= N*0.5) conf="HIGH"; else if ($4 >= 2) conf="SUPPORTED"; else conf="SINGLETON";
    print $0"\t"conf"\t"$4"/"N
}' liver_union_accessible.bed > liver_union_accessible.annotated.bed
```

Example rows (illustrative values):

```
chr1  1013468  1014280  8  42.7  118.3  HIGH       8/8    <- constitutive open chromatin
chr1  1026840  1027510  5  28.1   67.9  HIGH       5/8
chr1  1189280  1189740  2  14.3   22.1  SUPPORTED  2/8
chr1  1256710  1257090  1   9.8   -1    SINGLETON  1/8    <- DNase-only; keep: individual-specific or depth-limited
```

### Step 6: Log Provenance

```
encode_log_derived_file(
    file_path="/data/liver/accessibility/liver_union_accessible.annotated.bed",
    source_accessions=["ENCSR607BTF","ENCSR373TDL","ENCSR952SPO","ENCSR836FIL",
                       "ENCSR516CPW","ENCSR624ODL","ENCSR685ZMP","ENCSR124NNL",
                       "ENCSR164TBP","ENCSR608NWP","ENCSR628NEA","ENCSR802ZYE",
                       "ENCSR909HFI","ENCSR933GMM"],
    description="Union accessible regions (8 ATAC-seq + 6 DNase-seq experiments) across 8 liver donors",
    file_type="aggregated_accessibility", tool_used="bedtools merge v2.31.0",
    parameters="blacklist filtered, signalValue >= 25th pctl, ATAC min width 50bp, merge -d 0, support counted per donor")
```

## Why Combine ATAC-seq and DNase-seq

ENCODE's historical catalog is richest in DNase-seq; newer experiments favor ATAC-seq. Combining both adds donors where the two assays profiled different donors, and captures regions one assay may miss due to enzymatic bias. Detection is binary: if open chromatin is found by either enzyme in any sample, the site is real.

## Related Skills

- **histone-aggregation** -- Same union merge approach for ChIP-seq narrowPeak data.
- **regulatory-elements** -- Intersect accessibility with histone marks to classify enhancers and promoters.
- **motif-analysis** -- Find enriched TF motifs in accessible regions (HOMER, MEME).
- **pipeline-atacseq** -- Process raw ATAC-seq FASTQ through the ENCODE-aligned Nextflow pipeline.

---
*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
