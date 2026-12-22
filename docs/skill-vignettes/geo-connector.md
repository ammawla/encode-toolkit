# GEO Connector: Finding Complementary Datasets in NCBI GEO

> Search the Gene Expression Omnibus for datasets that complement your ENCODE
> experiments, link GEO accessions for provenance, and build cross-study
> collections for meta-analysis.

**Skill:** `geo-connector` | **Tools used:** `encode_search_experiments`, `encode_track_experiment`, `encode_link_reference`, `encode_get_references`, `encode_log_derived_file`

---

## Scenario

You are profiling chromatin accessibility in human liver and have identified
ENCODE ATAC-seq experiments on liver tissue. You want to find complementary
GEO datasets -- more donors, disease cohorts, or model systems -- that expand
your analysis beyond ENCODE's reference samples.

## Step 1: Find ENCODE Experiments and Check for GEO Cross-References

**You ask Claude:** "Find ATAC-seq experiments on human liver tissue in ENCODE."

**Claude calls:** `encode_search_experiments(assay_title="ATAC-seq", organ="liver", biosample_type="tissue")`

The search returns 8 released experiments, all from the Michael Snyder lab
(Stanford). Each result carries the experiment's `dbxrefs`, which is where
ENCODE records its GEO deposit:

| Accession | Biosample | GEO (from `dbxrefs`) |
|-----------|-----------|----------------------|
| ENCSR516CPW | right lobe of liver tissue female adult (47 years) | GSE170430 |
| ENCSR124NNL | liver tissue male adult (67 years) | GSE215589 |
| ENCSR607BTF | right lobe of liver tissue male adult (45 years) | GSE170876 |
| ENCSR624ODL | left lobe of liver tissue female adult (61 years) | GSE170899 |
| ENCSR836FIL | right lobe of liver tissue male adult (40 years) | GSE170250 |
| ENCSR952SPO | right lobe of liver tissue female child (16 years) | GSE170761 |
| ENCSR685ZMP | right lobe of liver tissue female adult (41 years) | GSE170971 |
| ENCSR373TDL | right lobe of liver tissue female adult (53 years) | GSE172863 |

These GEO series are ENCODE's own deposits (GSE170430 is titled "ATAC-seq from
right lobe of liver (ENCSR516CPW)"). Not every ENCODE experiment has one, and
older ENCODE2 experiments list a sample accession (`GEO:GSM...`) instead. The
ENCODE Portal is the canonical source; GEO is the secondary archive.

## Step 2: Search GEO for Complementary Liver Datasets

**You ask Claude:** "Search GEO for human liver ATAC-seq datasets that are not from ENCODE."

Claude queries E-utilities to find liver accessibility data with processed peak files:

```bash
# Human liver ATAC-seq series with BED supplementary files
# (-g stops curl from reading the [ORGN] field tags as a URL glob)
curl -g "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=gds&term=liver+AND+ATAC-seq+AND+%22Homo+sapiens%22[ORGN]+AND+gse[ETYP]+AND+bed[suppFile]&retmax=50&retmode=json&tool=encode_mcp&email=YOUR_EMAIL"
```

The search returns GDS UIDs; Claude passes them to ESummary for accessions and
titles. The free-text term `liver` matches anywhere in a record, so many hits
are not liver studies; Claude reads the titles and keeps the liver ones:

| GEO Accession | Title | Samples | Released |
|---------------|-------|:-------:|----------|
| GSE264684 | Genetic effects on chromatin accessibility uncover mechanisms of liver gene regulation and quantitative traits | 477 | 2025 |
| GSE298719 | A Human Single-cell Atlas Identifies OLR1+ Scar-associated Macrophages as a Therapeutic Target for Chronic Liver Disease (human and mouse) | 41 | 2026 |
| GSE159557 | Integrative analysis of transcriptomic and epigenomic dynamics of liver organoids using single cell RNA-seq and ATAC-seq | 8 | 2023 |

These datasets add donor-level genetic variation (GSE264684 maps chromatin
accessibility QTLs in liver from 138 donors), disease context (GSE298719), and
an organoid model (GSE159557) -- none of which exist in ENCODE's reference
collection.

## Step 3: Link GEO Accessions to Tracked ENCODE Experiments

**You ask Claude:** "Track ENCSR516CPW and link it to GSE264684 for our caQTL comparison."

**Claude calls:** `encode_track_experiment(accession="ENCSR516CPW", notes="Liver ATAC-seq, reference for caQTL comparison")`

Tracking links the GEO accession from the experiment's ENCODE `dbxrefs` on its
own. Excerpt of the output (the `publications` and `pipelines` keys follow):

```json
{
  "tracking": {"accession": "ENCSR516CPW", "action": "tracked"},
  "auto_linked_references": [{"type": "geo_accession", "id": "GSE170430"}],
  "publications_found": 0
}
```

**Claude calls:** `encode_link_reference(experiment_accession="ENCSR516CPW", reference_type="geo_accession", reference_id="GSE264684", description="Liver caQTL ATAC-seq, 138 donors")`

```json
{"action": "linked", "experiment_accession": "ENCSR516CPW",
 "reference_type": "geo_accession", "reference_id": "GSE264684"}
```

## Step 4: Build a Cross-Study Collection for Meta-Analysis

**You ask Claude:** "Also link GSE159557 for the organoid comparison, then show me all references."

**Claude calls:**
1. `encode_link_reference(experiment_accession="ENCSR516CPW", reference_type="geo_accession", reference_id="GSE159557", description="Liver organoid scRNA-seq and ATAC-seq")`
2. `encode_get_references(experiment_accession="ENCSR516CPW")`

```json
{
  "references": [
    {"id": 3, "experiment_accession": "ENCSR516CPW", "reference_type": "geo_accession",
     "reference_id": "GSE159557",
     "description": "Liver organoid scRNA-seq and ATAC-seq",
     "linked_at": 1790150655.214306},
    {"id": 2, "experiment_accession": "ENCSR516CPW", "reference_type": "geo_accession",
     "reference_id": "GSE264684",
     "description": "Liver caQTL ATAC-seq, 138 donors",
     "linked_at": 1790150521.873402},
    {"id": 1, "experiment_accession": "ENCSR516CPW", "reference_type": "geo_accession",
     "reference_id": "GSE170430",
     "description": "Auto-extracted from ENCODE dbxrefs",
     "linked_at": 1790150498.402117}
  ],
  "count": 3
}
```

After running your combined analysis, log the output for provenance:

**Claude calls:** `encode_log_derived_file(file_path="/data/liver_meta/encode_geo_union_peaks.bed", source_accessions=["ENCSR516CPW"], description="Union peak set from ENCODE and GEO liver ATAC-seq; GEO source GSE264684", tool_used="bedtools merge v2.31.0", parameters="bedtools merge -d 200 -c 5 -o max")`

`source_accessions` only accepts ENCODE accessions -- a GSE identifier is rejected before
anything is written -- so name the GEO studies in the description and keep them attached to
the experiment through `encode_link_reference`. Together that gives a full provenance chain
from your derived file back to both ENCODE and GEO source data.

## Tips

- **GEO UIDs are not accessions.** E-utilities search returns numeric UIDs. Call
  ESummary to convert them to GSE/GSM accession numbers.
- **Use `curl -g` with field tags.** Without it curl treats `[ORGN]`, `[ETYP]` and
  the other field tags as a URL glob and exits with error 3.
- **Use series matrix for expression data.** It downloads 10-100x faster than
  SOFT format and loads directly into R or Python. A series on more than one
  platform has one matrix file per platform.
- **Filter with `suppFile`.** Adding `bed[suppFile]` or `bw[suppFile]` to your
  GEO query restricts results to series that provide processed peak or signal files.
- **Rate limits apply.** Without an NCBI API key, you are limited to 3 requests
  per second. Always include `tool=encode_mcp` and `email=` parameters.
- **ENCODE Portal is canonical.** If a dataset exists in both ENCODE and GEO,
  always download from ENCODE -- the Portal applies standardized processing
  pipelines and quality audits that GEO submissions may lack.

## Related Skills

| Skill | Use for |
|-------|---------|
| `cross-reference` | Linking PubMed, DOI, NCT, and other external identifiers |
| `data-provenance` | Logging derived files from ENCODE + GEO combined analyses |
| `search-encode` | Finding ENCODE experiments before cross-referencing |
| `track-experiments` | Building your local experiment library |
| `ensembl-annotation` | Annotating genomic coordinates from merged peak sets |

---
*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
