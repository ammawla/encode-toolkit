# Search ENCODE -- Finding the Right Experiments

> **Category:** Core | **Tools Used:** `encode_search_experiments`, `encode_get_facets`, `encode_get_metadata`

## What This Skill Does

Searches and explores the ENCODE Project catalog of functional genomic elements. Finds experiments by assay type, organ, biosample, target, and organism, then presents results with quality audit flags and suggested next steps.

## When to Use This

- You need to find all available ChIP-seq, ATAC-seq, or RNA-seq experiments for a specific tissue or cell line.
- You want to survey what ENCODE data exists before designing an analysis -- e.g., checking whether both ATAC-seq and DNase-seq are available alongside ChIP-seq for your organ of interest.
- You are building a multi-experiment comparison and need to identify matching datasets across biosamples, targets, or labs.

## Example Session

### Scientist's Request

> "Find all H3K27ac ChIP-seq experiments on human pancreatic islets. I want released data only."

### Step 1: Explore Available Data

Before searching, check what pancreas data exists to set expectations.

```
encode_get_facets(organ="pancreas", assay_title="Histone ChIP-seq")
```

The top-level keys are ENCODE's own facet field names, and each holds a list of
`{"term", "count"}` objects. Four of the facets, with live counts from September 2026:

```json
{
  "assay_title": [
    {"term": "Histone ChIP-seq", "count": 73},
    {"term": "DNase-seq", "count": 31},
    {"term": "Control ChIP-seq", "count": 28},
    {"term": "TF ChIP-seq", "count": 25}
  ],
  "target.label": [
    {"term": "H3K4me3", "count": 14},
    {"term": "H3K27ac", "count": 13},
    {"term": "H3K27me3", "count": 12},
    {"term": "H3K9me3", "count": 12},
    {"term": "H3K4me1", "count": 11},
    {"term": "H3K36me3", "count": 10}
  ],
  "biosample_ontology.classification": [
    {"term": "tissue", "count": 66},
    {"term": "cell line", "count": 7}
  ],
  "biosample_ontology.term_name": [
    {"term": "pancreas", "count": 34},
    {"term": "body of pancreas", "count": 18},
    {"term": "endocrine pancreas", "count": 14},
    {"term": "Panc1", "count": 7}
  ]
}
```

Thirteen H3K27ac experiments exist in pancreas. The `assay_title` facet ignores its own filter, so it lists the other assays done on pancreas too. There is no "islet of Langerhans" term among the Histone ChIP-seq biosamples: ENCODE files its islet tissue (biosample descriptions such as "Pancreas islet tissue from a 59 year old Caucasian donor") under "endocrine pancreas", which has 14 histone experiments across all marks.

### Step 2: Search for Matching Experiments

```
encode_search_experiments(
  assay_title="Histone ChIP-seq", organ="pancreas",
  biosample_term_name="endocrine pancreas", target="H3K27ac",
  status="released", limit=25
)
```

Each result also carries `organism`, `date_released`, `description`, `life_stage`, `dbxrefs` and `url`; they are left out here:

```json
{
  "results": [
    {"accession": "ENCSR492PXH", "assay_title": "Histone ChIP-seq", "target": "H3K27ac",
     "biosample_summary": "Homo sapiens endocrine pancreas tissue adult (59 years)",
     "organ": "pancreas", "biosample_type": "tissue", "status": "released",
     "lab": "Joseph Costello, UCSF", "file_count": 24, "replication_type": "unreplicated",
     "assembly": ["GRCh38", "hg19"],
     "audit_error_count": 1, "audit_not_compliant_count": 2, "audit_warning_count": 1,
     "audit_internal_action_count": 13},
    {"accession": "ENCSR324JDC", "assay_title": "Histone ChIP-seq", "target": "H3K27ac",
     "biosample_summary": "Homo sapiens endocrine pancreas tissue male adult (45 years)",
     "organ": "pancreas", "biosample_type": "tissue", "status": "released",
     "lab": "Joseph Costello, UCSF", "file_count": 29, "replication_type": "unreplicated",
     "assembly": ["GRCh38"],
     "audit_error_count": 0, "audit_not_compliant_count": 0, "audit_warning_count": 3,
     "audit_internal_action_count": 9}
  ],
  "total": 2,
  "limit": 25,
  "offset": 0,
  "has_more": false,
  "next_offset": null
}
```

Searching with `biosample_term_name="islet of Langerhans"` instead matches nothing: the call returns `results: []` and `total: 0`, with a `suggestion` to broaden the filters.

### Step 3: Interpret Results

Two experiments, both from one lab (Joseph Costello, UCSF), from adult donors aged 45 and 59.

- **ENCSR324JDC** has no ERROR or NOT_COMPLIANT audits (3 warnings) -- prioritize this for analysis.
- **ENCSR492PXH** has an ERROR and two NOT_COMPLIANT flags. The tool returns only the counts; the experiment's page on encodeproject.org lists them ("extremely low read depth", and insufficient read depth in the controls). Check them before including it.
- Both are unreplicated, so ENCODE's peak calls for them are pseudoreplicated peaks.
- For more H3K27ac data from the organ, drop `biosample_term_name`: pancreas and body of pancreas tissue add 10 more experiments, and the Panc1 cell line one more.

Next steps: use `encode_list_files` on these accessions with `output_type="pseudoreplicated peaks"` and `assembly="GRCh38"` to retrieve the peak files (Histone ChIP-seq has no "IDR thresholded peaks"; replicated experiments have "replicated peaks"), or track them locally with `encode_track_experiment`.

## Key Search Parameters

| Parameter | Description | Example Values |
|---|---|---|
| `assay_title` | Assay type (must match ENCODE vocabulary) | `"Histone ChIP-seq"`, `"ATAC-seq"`, `"total RNA-seq"` |
| `organ` | Broad anatomical system | `"pancreas"`, `"brain"`, `"liver"`, `"heart"` |
| `biosample_term_name` | Specific cell or tissue name | `"endocrine pancreas"`, `"GM12878"`, `"K562"` |
| `biosample_type` | Sample classification | `"tissue"`, `"cell line"`, `"primary cell"`, `"organoid"` |
| `target` | ChIP-seq target | `"H3K27ac"`, `"H3K4me3"`, `"CTCF"`, `"EP300"` |
| `organism` | Species (default: Homo sapiens) | `"Homo sapiens"`, `"Mus musculus"` |
| `life_stage` | Developmental stage | `"adult"`, `"embryonic"`, `"child"` |
| `status` | Data release status (default: released) | `"released"`, `"archived"` |

**Tip:** Run `encode_get_metadata(metadata_type="assays")` to see all valid assay names before searching. A search that matches nothing -- including one with a mistyped value -- returns an empty result (`total: 0`) with a `suggestion`, not an error.

CRISPR screens, MPRA and STARR-seq are `FunctionalCharacterizationExperiment` objects, not Experiments. `encode_search_experiments` and `encode_get_facets` with one of these assay titles search that object type, and `encode_get_facets(search_type="FunctionalCharacterizationExperiment")` counts them all. See the skill's Pitfall 7.

## Related Skills

- **download-encode** -- Download files after finding experiments.
- **quality-assessment** -- Evaluate ChIP-seq QC metrics (FRiP, NSC, RSC) for flagged experiments.
- **track-experiments** -- Save found experiments to a local collection for provenance tracking.
- **compare-biosamples** -- Compare data across tissues or cell lines found in search results.
- **epigenome-profiling** -- Build comprehensive chromatin profiles from multiple search results.

---

*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
