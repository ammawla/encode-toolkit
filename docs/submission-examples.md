# ENCODE Toolkit Plugin -- Submission Examples

> These examples demonstrate core functionality of the ENCODE Toolkit plugin, an
> independent client of the ENCODE portal. All output shown is from real ENCODE API
> queries, rechecked against the live portal in December 2026.
> ENCODE accessions are permanent identifiers -- these results remain valid indefinitely.

---

## Example 1: Discovering Available Data

**Scientist asks Claude:**
> "What ENCODE data exists for human pancreas?"

**Claude calls:** `encode_get_facets(organ="pancreas")`

**Response (trimmed to key facets):**
```json
{
  "assay_title": [
    { "term": "Histone ChIP-seq", "count": 73 },
    { "term": "DNase-seq", "count": 31 },
    { "term": "Control ChIP-seq", "count": 28 },
    { "term": "TF ChIP-seq", "count": 25 },
    { "term": "snATAC-seq", "count": 17 },
    { "term": "Mint-ChIP-seq", "count": 12 },
    { "term": "total RNA-seq", "count": 11 },
    { "term": "ATAC-seq", "count": 10 }
  ],
  "target.label": [
    { "term": "CTCF", "count": 16 },
    { "term": "H3K4me3", "count": 16 },
    { "term": "H3K27ac", "count": 15 },
    { "term": "H3K27me3", "count": 14 },
    { "term": "H3K9me3", "count": 14 },
    { "term": "H3K4me1", "count": 13 }
  ],
  "biosample_ontology.term_name": [
    { "term": "pancreas", "count": 108 },
    { "term": "body of pancreas", "count": 72 },
    { "term": "Panc1", "count": 47 }
  ]
}
```

**What the scientist learns:**
- 288 total pancreas experiments span 30 assay types
- Histone ChIP-seq dominates (73 experiments) with all six major marks profiled
- Most data comes from tissue (200) rather than cell lines (51), in vitro differentiated cells (32) or organoids (5)
- The scientist can now narrow down to a specific mark, assay, or biosample

---

## Example 2: Searching for Experiments

**Scientist asks Claude:**
> "Find me histone ChIP-seq experiments on human pancreas."

**Claude calls:** `encode_search_experiments(assay_title="Histone ChIP-seq", organ="pancreas", limit=2)`

**Response (first 2 of 73 matching experiments; each result trimmed to key fields):**
```json
{
  "results": [
    {
      "accession": "ENCSR133RZO",
      "assay_title": "Histone ChIP-seq",
      "target": "H3K27me3",
      "biosample_summary": "Homo sapiens pancreas tissue female child (16 years)",
      "organ": "pancreas",
      "biosample_type": "tissue",
      "lab": "Bradley Bernstein, Broad",
      "file_count": 14,
      "assembly": ["GRCh38"],
      "audit_error_count": 0,
      "audit_not_compliant_count": 0,
      "dbxrefs": ["GEO:GSE187091"],
      "url": "https://www.encodeproject.org/experiments/ENCSR133RZO/"
    },
    {
      "accession": "ENCSR511LIV",
      "assay_title": "Histone ChIP-seq",
      "target": "H3K27me3",
      "biosample_summary": "Homo sapiens pancreas tissue female adult (61 years)",
      "lab": "Bradley Bernstein, Broad",
      "file_count": 14,
      "audit_error_count": 0,
      "audit_not_compliant_count": 0,
      "dbxrefs": ["GEO:GSE187520"],
      "url": "https://www.encodeproject.org/experiments/ENCSR511LIV/"
    }
  ],
  "total": 73,
  "limit": 2,
  "offset": 0,
  "has_more": true,
  "next_offset": 2
}
```

**What the scientist learns:**
- 73 histone ChIP-seq experiments match, spanning multiple marks and donors
- Each result includes donor demographics, GEO cross-references, and audit status
- The `total: 73` field tells them how many more results exist beyond the preview
- Neither experiment has an ERROR or NOT_COMPLIANT audit flag (each carries 8 WARNING flags)

---

## Example 3: Getting Experiment Details and Files

**Scientist asks Claude:**
> "Show me the details and available files for experiment ENCSR133RZO."

**Claude calls:** `encode_get_experiment(accession="ENCSR133RZO")`

**Response (trimmed -- 14 files total, 3 shown):**
```json
{
  "accession": "ENCSR133RZO",
  "assay_title": "Histone ChIP-seq",
  "target": "H3K27me3",
  "biosample_summary": "Homo sapiens pancreas tissue female child (16 years)",
  "lab": "Bradley Bernstein, Broad",
  "organ": "pancreas",
  "biosample_type": "tissue",
  "possible_controls": ["ENCSR618UQQ"],
  "files": [
    {
      "accession": "ENCFF635JIA",
      "file_format": "bed",
      "output_type": "pseudoreplicated peaks",
      "file_size_human": "39.5 KB",
      "assembly": "GRCh38",
      "preferred_default": true
    },
    {
      "accession": "ENCFF186PZN",
      "file_format": "bigWig",
      "output_type": "fold change over control",
      "file_size_human": "1.2 GB",
      "assembly": "GRCh38"
    },
    {
      "accession": "ENCFF977UZL",
      "file_format": "bam",
      "output_type": "alignments",
      "file_size_human": "3.3 GB",
      "assembly": "GRCh38"
    }
  ],
  "url": "https://www.encodeproject.org/experiments/ENCSR133RZO/"
}
```

**Then the scientist asks:**
> "Just show me the BED peak files."

**Claude calls:** `encode_list_files(experiment_accession="ENCSR133RZO", file_format="bed")`

**Response (the file record trimmed to key fields):**
```json
{
  "files": [
    {
      "accession": "ENCFF635JIA",
      "file_format": "bed",
      "file_type": "bed narrowPeak",
      "output_type": "pseudoreplicated peaks",
      "file_size_human": "39.5 KB",
      "assembly": "GRCh38",
      "preferred_default": true,
      "download_url": "https://www.encodeproject.org/files/ENCFF635JIA/@@download/ENCFF635JIA.bed.gz",
      "md5sum": "2a41c04233d7ba1cac7b73b912161d50"
    }
  ],
  "total": 1,
  "has_more": false,
  "next_offset": null
}
```

**What the scientist learns:**
- The experiment has 14 files total: raw FASTQs, alignments, signal tracks, and peak calls
- ENCFF635JIA is the recommended peak file (`preferred_default: true`) in GRCh38
- The file includes an MD5 checksum for download verification
- The experiment used ENCSR618UQQ as its input control

---

## Example 4: Building a Research Library

**Scientist asks Claude:**
> "Track experiment ENCSR186QKH in my local library with its publications."

ENCSR186QKH is another pancreas H3K27me3 experiment (Bing Ren lab, male donor, 34 years)
whose ENCODE record cites a paper.

**Claude calls:** `encode_track_experiment(accession="ENCSR186QKH", fetch_publications=True, fetch_pipelines=True)`

**Response (`authors`, `abstract` and the pipeline list shortened):**
```json
{
  "tracking": {
    "accession": "ENCSR186QKH",
    "action": "tracked"
  },
  "auto_linked_references": [
    { "type": "geo_accession", "id": "GSM910563" }
  ],
  "publications_found": 1,
  "publications": [
    {
      "pmid": "32728046",
      "doi": "10.1038/s41467-020-14743-w",
      "title": "An integrative ENCODE resource for cancer genomics",
      "authors": "Jing Zhang*, Donghoon Lee*, Vineet Dhiman*, ...",
      "journal": "Nature Communications",
      "year": "2020",
      "abstract": "ENCODE comprises thousands of functional genomics datasets, ..."
    }
  ],
  "pipelines_found": 4,
  "pipelines": [
    {
      "title": "ENCODE4 v1.6.1 GRCh38",
      "version": "1.6.1",
      "software": [
        "...",
        { "name": "Bowtie 2", "version": "2.3.4.3" },
        { "name": "Samtools", "version": "1.9" },
        "..."
      ],
      "status": "released"
    },
    "..."
  ]
}
```

The other three pipeline records are archived analyses (ENCODE3 GRCh38, ENCODE3 hg19 and a
lab-custom hg19 run); the two ENCODE3 analyses ran BWA 0.7.10. The experiment metadata itself is written to the local database rather
than echoed back -- `encode_list_tracked` reads it out again. Many experiments cite no paper:
tracking ENCSR133RZO gives `"publications_found": 0`.

**Then the scientist asks:**
> "Export the citations for my tracked experiments."

**Claude calls:** `encode_get_citations(accession="ENCSR186QKH", export_format="bibtex")`

**Response (raw BibTeX text, not JSON; the author list is shortened here):**
```bibtex
@article{32728046,
  title = {An integrative ENCODE resource for cancer genomics},
  author = {Jing Zhang* and Donghoon Lee* and Vineet Dhiman* and ...},
  journal = {Nature Communications},
  year = {2020},
  doi = {10.1038/s41467-020-14743-w},
  pmid = {32728046},
  note = {ENCODE experiment: ENCSR186QKH},
}
```

**What the scientist learns:**
- Experiments are saved to a local SQLite database for offline access
- Publications and pipeline metadata are fetched automatically from ENCODE
- Citations can be exported in BibTeX (for LaTeX) or RIS (for Zotero/Mendeley/Endnote)
- The local library persists across sessions and can be queried later

---

## Example 5: Cross-Database Integration

**Scientist asks Claude:**
> "Link PubMed article 32728249 to my tracked experiment ENCSR186QKH -- it's the ENCODE
> consortium paper that provides context for this data."

**Claude calls:** `encode_link_reference(experiment_accession="ENCSR186QKH", reference_type="pmid", reference_id="32728249", description="ENCODE consortium paper for pancreas H3K27me3")`

**Response:** `{"action": "linked", "experiment_accession": "ENCSR186QKH", "reference_type": "pmid", "reference_id": "32728249"}`

(`action` is `"already_linked"` if that same reference was stored before -- for example
by the GEO/PMID auto-linking that runs during `encode_track_experiment`.)

**Then the scientist asks:**
> "Show me all external references linked to my ENCODE experiments."

**Claude calls:** `encode_get_references()`

**Response:**
```json
{
  "references": [
    {
      "id": 2,
      "experiment_accession": "ENCSR186QKH",
      "reference_type": "pmid",
      "reference_id": "32728249",
      "description": "ENCODE consortium paper for pancreas H3K27me3",
      "linked_at": 1772928051.442137
    },
    {
      "id": 1,
      "experiment_accession": "ENCSR186QKH",
      "reference_type": "geo_accession",
      "reference_id": "GSM910563",
      "description": "Auto-extracted from ENCODE dbxrefs",
      "linked_at": 1772928000.118904
    }
  ],
  "count": 2
}
```

`linked_at` is epoch seconds (newest first), not a formatted date.

**What the scientist learns:**
- ENCODE experiments can be linked to PubMed IDs, DOIs, bioRxiv preprints, GEO accessions, and ClinicalTrials.gov NCT IDs
- References are stored locally alongside the tracked experiment metadata
- PubMed IDs from linked references can be passed directly to a PubMed MCP tool for full article retrieval
- This creates a unified provenance chain connecting ENCODE data to the broader literature

---

## Summary of Tools Demonstrated

| Example | Tools Used | Capability |
|---------|-----------|------------|
| 1. Discovering data | `encode_get_facets` | Explore what exists before searching |
| 2. Searching experiments | `encode_search_experiments` | Find experiments by assay, organ, target |
| 3. Experiment details | `encode_get_experiment`, `encode_list_files` | Drill into metadata and files |
| 4. Research library | `encode_track_experiment`, `encode_get_citations` | Local tracking with citation export |
| 5. Cross-database | `encode_link_reference`, `encode_get_references` | Connect ENCODE to PubMed, GEO, bioRxiv |

These five examples cover the plugin's core workflow: discover, search, inspect, track, and integrate. The plugin provides 20 tools total, including batch download with MD5 verification (`encode_batch_download`), experiment compatibility comparison (`encode_compare_experiments`), and derived file provenance logging (`encode_log_derived_file`).
