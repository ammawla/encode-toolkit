# Cross-Reference: Linking ENCODE to External Databases

> Connect your ENCODE experiments to PubMed, GEO, bioRxiv, and ClinicalTrials.gov
> for complete provenance and publication-ready citations.

**Skill:** `cross-reference`
**Tools used:** `encode_link_reference`, `encode_get_references`, `encode_get_citations`

---

## Scenario

You are studying H3K27me3 repression in human pancreas using ENCODE experiment
ENCSR133RZO (Histone ChIP-seq, pancreas tissue). ENCODE lists no publication for this
experiment, so you link the ENCODE Phase III paper yourself, confirm its GEO
submission, and check what a BibTeX export will and will not contain.

**Prerequisite:** The experiment must be tracked first with
`encode_track_experiment(accession="ENCSR133RZO")`.

## Step 1: Link a PubMed Paper

**You ask Claude:** "Link the ENCODE Phase 3 paper (PMID 32728249) to ENCSR133RZO."

**Claude calls:** `encode_link_reference(experiment_accession="ENCSR133RZO", reference_type="pmid", reference_id="32728249", description="ENCODE Phase 3 integrative analysis (Moore et al., Nature 2020)")`

```json
{"action": "linked", "experiment_accession": "ENCSR133RZO",
 "reference_type": "pmid", "reference_id": "32728249"}
```

PMID 32728249 is now attached. If a PubMed MCP server is connected (the plugin does not include one), this identifier can
be passed to its tools (`get_article_metadata`, `find_related_articles`) for literature exploration.

## Step 2: Link a GEO Dataset

**You ask Claude:** "Also link the GEO submission GSE187091 for this experiment."

**Claude calls:** `encode_link_reference(experiment_accession="ENCSR133RZO", reference_type="geo_accession", reference_id="GSE187091", description="GEO submission with supplementary metadata and raw data")`

```json
{"action": "already_linked", "experiment_accession": "ENCSR133RZO",
 "reference_type": "geo_accession", "reference_id": "GSE187091"}
```

`action` is `"linked"` for a new link and `"already_linked"` when that identifier is
attached already -- as here, because `encode_track_experiment` picked this GEO accession
out of the ENCODE record's `dbxrefs` when you tracked the experiment. Re-linking is
harmless, but it does not overwrite the description stored the first time.

ENCODE `dbxrefs` can carry a GEO series (GSE) or a single sample (GSM); ENCSR133RZO
lists `GEO:GSE187091`. Prefer the GSE identifier when you link one yourself. GEO
accessions appear in the `dbxrefs` field of `encode_search_experiments` results
(`encode_get_experiment` does not return `dbxrefs`), and `encode_track_experiment`
links them automatically, reporting them under `auto_linked_references`.

## Step 3: Retrieve All References

**You ask Claude:** "Show me everything I've linked to ENCSR133RZO."

**Claude calls:** `encode_get_references(experiment_accession="ENCSR133RZO")`

```json
{
  "references": [
    {"id": 2, "experiment_accession": "ENCSR133RZO", "reference_type": "pmid",
     "reference_id": "32728249",
     "description": "ENCODE Phase 3 integrative analysis (Moore et al., Nature 2020)",
     "linked_at": 1739452801.334567},
    {"id": 1, "experiment_accession": "ENCSR133RZO", "reference_type": "geo_accession",
     "reference_id": "GSE187091",
     "description": "Auto-extracted from ENCODE dbxrefs",
     "linked_at": 1739452800.223456}
  ],
  "count": 2
}
```

References come back newest first, with `linked_at` as epoch seconds. The GEO row still
carries the description written when tracking auto-linked it. Filter by type with
`reference_type="pmid"` to retrieve only PubMed links. Supported types: `pmid`, `doi`,
`geo_accession`, `nct_id`, `preprint_doi`, `other`.

## Step 4: Export Citations as BibTeX

**You ask Claude:** "Export my citations in BibTeX format for LaTeX."

**Claude calls:** `encode_get_citations(accession="ENCSR133RZO", export_format="bibtex")`

```
No publications found.
```

`encode_get_citations` exports only the publications ENCODE lists for a tracked
experiment, which `encode_track_experiment` stores. ENCODE lists none for ENCSR133RZO,
and references added with `encode_link_reference` (like PMID 32728249 above) are not
part of the export. List those with
`encode_get_references(experiment_accession="ENCSR133RZO", reference_type="pmid")` and
fetch their metadata with a connected PubMed MCP server's `get_article_metadata(pmids=["32728249"])` to build
the entries. For an experiment that has ENCODE-listed publications, such as ENCSR000AKC
(4 publications), the export returns one `@article` entry per paper, with a `note`
field naming the ENCODE experiment. RIS format (for EndNote, Zotero, Mendeley) is also
available via `export_format="ris"`.

## Tips

- **Link early.** Attach identifiers when you first track an experiment, not at
  submission time. Metadata is easier to find now than six months from now.
- **PMIDs are plain numbers.** Pass `"32728249"`, not `"PMID:32728249"`.
- **Preprint vs. journal DOI.** Use `reference_type="preprint_doi"` for bioRxiv
  DOIs (`10.1101/YYYY.MM.DD.xxxxxx`) and `reference_type="doi"` for the final
  journal DOI. Track both if a paper has been published from a preprint.
- **NCT IDs must be exact.** Format: `NCT` + 8 digits (e.g., `NCT04567890`).

## Related Skills

| Skill | Use for |
|-------|---------|
| `track-experiments` | Managing your local experiment library |
| `cite-encode` | Generating publication-ready citations |
| `data-provenance` | Logging derived files with full analysis chain |
| `geo-connector` | Querying GEO E-utilities for complementary datasets |
| `disease-research` | Connecting ENCODE regulatory data to disease biology |

---
*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
