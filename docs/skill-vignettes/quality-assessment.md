# Quality Assessment -- Evaluating ENCODE Experiments Before Analysis

> **Category:** Analysis | **Tools Used:** `encode_search_experiments`, `encode_get_experiment`, `encode_list_files`

## What This Skill Does

Evaluates whether ENCODE experiments meet quality standards for your analysis by combining ENCODE audit flags with assay-specific QC metrics (FRiP, NSC, RSC, NRF for ChIP-seq; TSS enrichment for ATAC-seq; mapping rate for RNA-seq). No single metric is sufficient -- quality is assessed collectively, in context.

## When to Use This

- You found several experiments and need to decide which ones to include in your analysis.
- ENCODE audit flags say WARNING or NOT_COMPLIANT and you need to know if the data is still usable.
- You are combining data from multiple labs or donors and need comparable quality across all inputs.

## Example Session

A scientist wants to study H3K4me3 at promoters in human liver tissue and needs to select only high-quality experiments. Values below are as of 2026-09; ENCODE re-runs its audits, so the counts can change.

### Step 1: Find Candidate Experiments

```
encode_search_experiments(
    assay_title="Histone ChIP-seq", target="H3K4me3",
    organ="liver", biosample_type="tissue", status="released", limit=25
)
```

Eight human experiments are returned (`total` 8), all from the Bernstein and Ren labs. Four are assessed here; the audit counts come from the `audit_*_count` fields of each result:

| Accession | Biosample | `replication_type` | ERROR / NOT_COMPLIANT / WARNING / INTERNAL_ACTION |
|---|---|---|---|
| ENCSR344TLI | right lobe of liver, female adult (53 years) | isogenic | 0 / 0 / 3 / 5 |
| ENCSR458WIH | liver, male adult (31 years) | unreplicated | 0 / 0 / 4 / 8 |
| ENCSR803JYI | liver, female adult (25 years) | unreplicated | 0 / 0 / 2 / 9 |
| ENCSR520BUX | liver, male adult (78 years) | unreplicated | 0 / 3 / 2 / 9 |

Three of the four are unreplicated, yet none carries an `unreplicated experiment` audit. Check `replication_type` rather than relying on the audits to flag missing replicates.

### Step 2: Inspect Each Experiment

```
encode_get_experiment(accession="ENCSR344TLI")
```

Repeat for all four. The tool returns the audit counts, `bio_replicate_count`, `replication_type` and the file list. It does not return per-file QC metrics: the values below are the `quality_metrics` of each experiment's default analysis on encodeproject.org (alignment files for NSC, RSC, NRF, PBC1 and usable fragments; peak files for FRiP).

| Accession | Replicates | FRiP | NSC | RSC | NRF | PBC1 | Usable fragments | Reproducible peak set |
|---|---|---|---|---|---|---|---|---|
| ENCSR344TLI | 2 bio (isogenic) | 28.5% | 1.66, 1.31 | 1.24, 1.21 | 0.88, 0.93 | 0.88, 0.93 | 17.6M, 39.9M | replicated peaks |
| ENCSR458WIH | 1 | 26.0% | 1.46 | 1.14 | 0.92 | 0.94 | 48.1M | pseudoreplicated peaks only |
| ENCSR803JYI | 1 | 15.0% | 1.17 | 0.96 | 0.93 | 0.94 | 16.3M | pseudoreplicated peaks only |
| ENCSR520BUX | 1 | 26.8% | 1.31 | 1.32 | 0.40 | 0.35 | 9.0M | pseudoreplicated peaks only |

### Step 3: Interpret the Audit Flags

The counts say how many flags there are, not which ones; the category names below are from each experiment's page on encodeproject.org.

**ENCSR344TLI** -- WARNING: `low read depth` (replicate 1 has 17.6M usable fragments; for H3K4me3 ENCODE recommends more than 20M and accepts more than 10M) and `mild to moderate bottlenecking` (PBC1 0.88 and PBC2 8.5 on replicate 1). No NOT_COMPLIANT or ERROR flags, two biological replicates, and every other metric passes Landt et al. 2012 thresholds.

**ENCSR458WIH** -- WARNING: `control low read depth` (the input control has 10.3M usable fragments) and `low read length` (36 bp reads; ENCODE recommends at least 50 bp). The ChIP library itself is deep (48.1M) and complex (NRF 0.92), but there is only one replicate.

**ENCSR803JYI** -- WARNING: `low read depth` (16.3M) and `low read length` (36 bp). FRiP 15.0% is well above the 1% Landt et al. 2012 guideline and RSC 0.96 passes 0.8, but NSC 1.17 is the weakest enrichment of the four, and there is only one replicate.

**ENCSR520BUX** -- NOT_COMPLIANT: `insufficient read depth` (9.0M, below the 10M minimum), `poor library complexity` (NRF 0.40, below 0.5) and `severe bottlenecking` (PBC1 0.35, below 0.5); WARNING: `mild to moderate bottlenecking` (PBC2 1.37) and `low read length`. Three metrics below standard is a pattern, not a fluke. Its FRiP of 26.8% looks fine, which is why no single metric decides quality.

### Step 4: Check File Availability

```
encode_list_files(
    experiment_accession="ENCSR344TLI", file_format="bed",
    output_type="replicated peaks", assembly="GRCh38"
)
```

Expected output (fields abridged):
```json
{
  "files": [
    {"accession": "ENCFF636VXP", "output_type": "replicated peaks", "file_format": "bed", "file_type": "bed narrowPeak", "assembly": "GRCh38", "file_size": 1023639, "file_size_human": "999.6 KB", "preferred_default": true},
    {"accession": "ENCFF491JYA", "output_type": "replicated peaks", "file_format": "bed", "file_type": "bed narrowPeak", "assembly": "GRCh38", "file_size": 947015, "file_size_human": "924.8 KB", "preferred_default": false}
  ],
  "total": 2,
  "has_more": false,
  "next_offset": null
}
```

Histone ChIP-seq has no IDR thresholded peaks on ENCODE: its reproducible peak sets are `replicated peaks` (overlap between true replicates) and `pseudoreplicated peaks`. The two files above come from two processing runs of the same data; take all files for an experiment from one run and check its pipeline version on the portal. The three unreplicated experiments have only `pseudoreplicated peaks` (for example ENCFF416SIL for ENCSR458WIH), the single-replicate fallback.

### Step 5: Assign Quality Tiers

| Accession | Tier | Verdict | Rationale |
|---|---|---|---|
| ENCSR344TLI | Usable with caveats | Include | Two replicates, replicated peaks available, WARNING flags only. Document the low depth of replicate 1. |
| ENCSR458WIH | Use with caution | Include if a second donor is needed | Single replicate and an under-sequenced control; the ChIP library itself is deep and complex. Document both. |
| ENCSR803JYI | Use with caution | Exclude unless no alternative | Single replicate, low depth and the weakest enrichment of the four. |
| ENCSR520BUX | Not recommended | Exclude | Three NOT_COMPLIANT flags: low depth, poor library complexity and severe bottlenecking. |

### Final Selection

ENCSR344TLI is the only replicated experiment and the primary choice. ENCSR458WIH adds a second donor, with its single replicate and weak control documented. Most ENCODE H3K4me3 liver tissue experiments are single-donor and unreplicated, so biological replication here comes from combining donors rather than from replicates within one experiment.

ENCSR520BUX could be rescued only by re-sequencing a new library; deeper sequencing of the same library would add PCR duplicates, not unique fragments.

## Key Principles

- **No single metric decides quality.** FRiP alone can mislead -- ENCSR520BUX has a good FRiP and a failed library, and focal transcription factor binding legitimately produces low FRiP. Evaluate FRiP, NSC, RSC, NRF and PBC together.
- **Read depth cannot fix a bad library.** If NRF is below 0.8, the library complexity is exhausted. Sequencing deeper yields only more PCR duplicates, not more unique fragments (Landt et al. 2012).
- **Audit severity matters.** WARNING flags are usually safe to proceed with after documenting. NOT_COMPLIANT requires investigation. ERROR means stop and look for alternatives.
- **Audits do not catch everything.** Many unreplicated experiments carry no `unreplicated experiment` audit; read `replication_type` and `bio_replicate_count`.
- **Assay thresholds are not interchangeable.** ChIP-seq FRiP of 5% is acceptable; ATAC-seq FRiP of 5% is a red flag. CUT&RUN FRiP of 5% is also a red flag (ENCODE has no CUT&RUN data; this applies to your own). Always apply assay-appropriate thresholds.
- **Always apply the ENCODE Blacklist.** Quality metrics computed before blacklist filtering (Amemiya et al. 2019) can be inflated by artifact regions. Confirm blacklist was applied in the pipeline.

## Related Skills

- **batch-analysis** -- Screen QC metrics across dozens of experiments systematically before filtering.
- **histone-aggregation** -- Quality filtering is a prerequisite before merging peaks into union catalogs.
- **data-provenance** -- Log which experiments were kept, which were excluded, and why.
- **compare-biosamples** -- Ensure comparable quality across the samples being compared.

---

*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
