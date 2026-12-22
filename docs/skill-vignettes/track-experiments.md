# Track Experiments: Building a Local Research Library

> Track ENCODE experiments locally, compare compatibility, and export
> your collection for collaborators -- all through natural conversation.

**Skill:** `track-experiments` | **Tools used:** `encode_track_experiment`, `encode_list_tracked`, `encode_compare_experiments`, `encode_export_data`

---

## Scenario

You are studying H3K4me3 and H3K27me3 across human pancreas tissue to map bivalent
promoters. You need to build a local collection of experiments, verify they are
compatible for combined analysis, and share the metadata table with your collaborator.

## Step 1: Track Your First Experiment

**You ask Claude:** "Track ENCSR133RZO -- it's H3K27me3 ChIP-seq on pancreas tissue."

**Claude calls:** `encode_track_experiment(accession="ENCSR133RZO", notes="H3K27me3 pancreas, bivalent promoter study")`

```json
{
  "tracking": {
    "accession": "ENCSR133RZO",
    "action": "tracked"
  },
  "auto_linked_references": [
    {"type": "geo_accession", "id": "GSE187091"}
  ],
  "publications_found": 0,
  "publications": [],
  "pipelines_found": 1,
  "pipelines": [
    {
      "title": "ENCODE4 v1.8.0 GRCh38",
      "version": "1.8.0",
      "software": [
        {"name": "BWA", "version": "0.7.17"},
        {"name": "Samtools", "version": "1.9"},
        {"name": "Sambamba", "version": "0.6.6"},
        {"name": "Picard", "version": "2.20.7"},
        {"name": "cutadapt", "version": "2.5"},
        {"name": "ptools_bin", "version": "0.0.4"},
        {"name": "MACS", "version": "2.2.4"},
        {"name": "BEDTools", "version": "2.29.0"},
        {"name": "Irreproducible Discovery Rate (IDR)", "version": "2.0.4.2"},
        {"name": "Phantompeakqualtools", "version": "1.2.1"},
        {"name": "bedToBigBed", "version": "377"},
        {"name": "overlap_peaks.py", "version": "ATAC v1.6.1"},
        {"name": "overlap_peaks.py", "version": "ATAC v1.3.0"}
      ],
      "status": "released"
    }
  ]
}
```

The pipeline `title` is the ENCODE analysis title, and `software` lists every tool of the
pipelines that analysis ran, as the portal records them. The GEO series in the experiment's
cross-references is linked automatically. The experiment is now in your local SQLite
library -- `action` is `"tracked"` on the first insert and `"updated"` if you track it again. The response confirms what was fetched, not
what was stored: your `notes` and the experiment metadata go straight into the database.
Read them back with `encode_list_tracked`. The note records your research intent --
invaluable when revisiting the collection weeks later.

## Step 2: Track a Matching H3K4me3 Experiment

**You ask Claude:** "Now track ENCSR751GUM -- H3K4me3 on pancreas tissue from the same donor."

**Claude calls:** `encode_track_experiment(accession="ENCSR751GUM", notes="H3K4me3 pancreas, bivalent promoter study")`

```json
{"tracking": {"accession": "ENCSR751GUM", "action": "tracked"},
 "auto_linked_references": [{"type": "geo_accession", "id": "GSE175107"}],
 "publications_found": 0, "publications": [],
 "pipelines_found": 1,
 "pipelines": [{"title": "ENCODE4 v1.8.0 GRCh38", "version": "1.8.0",
   "software": [{"name": "BWA", "version": "0.7.17"}, {"name": "Samtools", "version": "1.9"},
     {"name": "Sambamba", "version": "0.6.6"}, {"name": "Picard", "version": "2.20.7"},
     {"name": "cutadapt", "version": "2.5"}, {"name": "ptools_bin", "version": "0.0.4"},
     {"name": "MACS", "version": "2.2.4"}, {"name": "BEDTools", "version": "2.29.0"},
     {"name": "Irreproducible Discovery Rate (IDR)", "version": "2.0.4.2"},
     {"name": "Phantompeakqualtools", "version": "1.2.1"}, {"name": "bedToBigBed", "version": "377"},
     {"name": "overlap_peaks.py", "version": "ATAC v1.6.1"},
     {"name": "overlap_peaks.py", "version": "ATAC v1.3.0"}],
   "status": "released"}]}
```

Your library now holds two experiments -- both human, GRCh38, same lab, same pipeline, and
tissue from the same donor (ENCDO575EGL, female, 16 years), so the two marks can be read
against each other without a donor difference.

## Step 3: View Your Library

**You ask Claude:** "Show me all tracked experiments."

**Claude calls:** `encode_list_tracked()`

The tool returns JSON (`experiments`, `count`, `stats`), newest first; Claude shows the
rows as a table:

| Accession | Assay | Target | Biosample | Publications | Notes |
|-----------|-------|--------|-----------|:---:|-------|
| ENCSR751GUM | Histone ChIP-seq | H3K4me3 | pancreas tissue female child (16 years) | 0 | H3K4me3 pancreas, bivalent promoter study |
| ENCSR133RZO | Histone ChIP-seq | H3K27me3 | pancreas tissue female child (16 years) | 0 | H3K27me3 pancreas, bivalent promoter study |

Two experiments tracked. Filter with `assay_title`, `organism`, or `organ` as your
collection grows.

## Step 4: Compare Before Combining

**You ask Claude:** "Are these two experiments compatible for combined analysis?"

**Claude calls:** `encode_compare_experiments(accession1="ENCSR133RZO", accession2="ENCSR751GUM")`

```json
{
  "experiment_1": {
    "accession": "ENCSR133RZO",
    "assay": "Histone ChIP-seq",
    "biosample": "Homo sapiens pancreas tissue female child (16 years)"
  },
  "experiment_2": {
    "accession": "ENCSR751GUM",
    "assay": "Histone ChIP-seq",
    "biosample": "Homo sapiens pancreas tissue female child (16 years)"
  },
  "verdict": "COMPATIBLE_WITH_CAVEATS",
  "recommendation": "These experiments can be compared, but the warnings should be addressed in your analysis.",
  "compatible_aspects": [
    "Same organism: Homo sapiens",
    "Same assembly: GRCh38",
    "Same assay: Histone ChIP-seq",
    "Same biosample type: tissue",
    "Same organ: pancreas",
    "Same lab: Bradley Bernstein, Broad"
  ],
  "issues": [],
  "warnings": ["Different targets: H3K27me3 vs H3K4me3."]
}
```

Organism, assembly, assay, biosample type, organ, and lab all match -- the critical fields.
The one warning is the target difference, which is intentional (you need both marks for
bivalency). The donor is not compared, so check it yourself on the portal; here both
experiments come from donor ENCDO575EGL. Warnings alone
give `COMPATIBLE_WITH_CAVEATS`; had organism or assembly mismatched, that would be an entry
in `issues` and the verdict would be `NOT_COMPATIBLE`. With neither, it is
`FULLY_COMPATIBLE`.

## Step 5: Export for Collaborators

**You ask Claude:** "Export my tracked experiments as CSV so I can share them."

**Claude calls:** `encode_export_data(format="csv")`

```csv
accession,assay_title,target,organism,organ,biosample_type,biosample_summary,lab,assembly,status,date_released,replication_type,life_stage,publication_count,pmids,derived_file_count,external_reference_count
ENCSR751GUM,Histone ChIP-seq,H3K4me3,Homo sapiens,pancreas,tissue,Homo sapiens pancreas tissue female child (16 years),"Bradley Bernstein, Broad",GRCh38,released,2021-05-06,unreplicated,child 16 years,0,,0,1
ENCSR133RZO,Histone ChIP-seq,H3K27me3,Homo sapiens,pancreas,tissue,Homo sapiens pancreas tissue female child (16 years),"Bradley Bernstein, Broad",GRCh38,released,2021-06-24,unreplicated,child 16 years,0,,0,1
```

Your collaborator can open this in Excel, R (`read.csv`), or pandas (`pd.read_csv`).
The CSV and TSV forms always carry these 17 columns; your `notes` are not among them --
export with `format="json"` when you need them, together with `description`, `award`,
`url`, `tracked_at` and `updated_at`.

## Best Practices

- **Always add notes** when tracking. They are the only field that records *why* you chose each experiment.
- **Compare before combining.** Mismatched assemblies produce silent errors in bedtools and deeptools. Run `encode_compare_experiments` first.
- **Export after every session.** A CSV snapshot protects against accidental database issues and provides a shareable record.
- **Track systematically.** When building a collection, track all related experiments in one session with consistent note prefixes for easy filtering.

---

*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
