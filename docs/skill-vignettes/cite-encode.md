# Cite ENCODE: Publication-Ready Citations and Compliance

> Generate BibTeX, RIS, and acknowledgment text for ENCODE data -- ensuring
> your manuscript meets ENCODE data use policy before submission.

**Skill:** `cite-encode` | **Tools used:** `encode_track_experiment`, `encode_get_citations`, `encode_export_data`

---

## Scenario

You are preparing a manuscript that uses four ENCODE experiments: H3K27ac Histone ChIP-seq
on motor neurons from a donor with amyotrophic lateral sclerosis (ENCSR425FUS), H3K27me3
Histone ChIP-seq on human pancreas (ENCSR133RZO), and two ATAC-seq experiments on human
pancreas (ENCSR918TVE, ENCSR251POP). You need BibTeX for LaTeX, a data availability
statement, and an acknowledgment section -- all compliant with ENCODE data use policy.

## Step 1: Track Experiments to Auto-Link Publications

**You ask Claude:** "Track ENCSR425FUS so I can cite it properly."

**Claude calls:** `encode_track_experiment(accession="ENCSR425FUS", fetch_publications=True)`

```json
{"tracking": {"accession": "ENCSR425FUS", "action": "tracked"},
 "auto_linked_references": [{"type": "geo_accession", "id": "GSE187594"}],
 "publications_found": 1,
 "publications": [{"pmid": "35045337", "doi": "10.1016/j.neuron.2021.12.019",
   "title": "Genome-wide Identification of the Genetic Basis of Amyotrophic Lateral Sclerosis",
   "authors": "Sai Zhang, Johnathan Cooper-Knock, Annika K. Weimer, ..., Pamela J. Shaw, and Michael P. Snyder",
   "journal": "Neuron", "year": "2022",
   "abstract": "Amyotrophic lateral sclerosis (ALS) is a complex disease ..."}],
 "pipelines_found": 1,
 "pipelines": [{"title": "ENCODE4 v1.9.0 GRCh38", "version": "1.9.0",
   "software": [{"name": "BWA", "version": "0.7.17"}, {"name": "MACS", "version": "2.2.4"}],
   "status": "released"}]}
```

When `fetch_publications=True` (the default), tracking automatically discovers and stores
associated publications. No manual linking required for papers in the ENCODE portal. Each
publication carries the seven fields shown; `year` is the first four characters of the
publication date, so it is a string, and `authors` is the portal's full author string (this
paper lists 26 names; the author list and abstract are abridged above, and 2 of the
13 software entries are shown). The
experiment's GEO cross-reference is linked automatically from its ENCODE `dbxrefs`. Many
experiments list no publication on the portal (ENCSR133RZO, ENCSR918TVE and ENCSR251POP
are three): `publications_found` is then 0, and you cite the ENCODE consortium papers instead.

`encode_get_citations` reads only what tracking stored. If a tracked experiment shows no
publications and you expect some, run `encode_track_experiment` on it again to fetch them.

## Step 2: Export BibTeX for LaTeX

**You ask Claude:** "Export all my citations as BibTeX."

**Claude calls:** `encode_get_citations(export_format="bibtex")`

```bibtex
@article{35045337,
  title = {Genome-wide Identification of the Genetic Basis of Amyotrophic Lateral Sclerosis},
  author = {Sai Zhang and Johnathan Cooper-Knock and Annika K. Weimer and ...},
  journal = {Neuron},
  year = {2022},
  doi = {10.1016/j.neuron.2021.12.019},
  pmid = {35045337},
  note = {ENCODE experiment: ENCSR425FUS},
}
```

The author list is abridged here; the export writes every stored name. Paste the entry into
your `.bib` file. The entry key is the publication's PMID (when there is no PMID, the DOI with `/` and `.`
replaced by `_`).
Only the fields the stored record holds are written -- there is no `volume` or `pages`, so
add those by hand if your style needs them. The `note` field ties each publication back to
its ENCODE accession -- useful when reviewers ask which paper corresponds to which dataset.
A paper linked to several tracked experiments is exported once, and its note lists all of
them (`ENCODE experiments: ENCSR..., ENCSR...`).

## Step 3: Export RIS for Reference Managers

**You ask Claude:** "I also need RIS format for Zotero."

**Claude calls:** `encode_get_citations(accession="ENCSR425FUS", export_format="ris")`

```ris
TY  - JOUR
TI  - Genome-wide Identification of the Genetic Basis of Amyotrophic Lateral Sclerosis
AU  - Sai Zhang
AU  - Johnathan Cooper-Knock
AU  - Annika K. Weimer
...
JO  - Neuron
PY  - 2022
DO  - 10.1016/j.neuron.2021.12.019
AN  - PMID:35045337
N1  - ENCODE experiment: ENCSR425FUS
AB  - Amyotrophic lateral sclerosis (ALS) is a complex disease ...
ER  -
```

The export splits the portal author string on commas into `AU` lines and writes the stored
abstract as `AB` (both abridged here). Check the last author of each entry before importing:
when the portal string ends ", and <name>", that line keeps the "and". Import directly into Zotero, Endnote, or Mendeley via File > Import.

## Step 4: Generate Data Availability Statement

**You ask Claude:** "Write my data availability section for ENCSR425FUS, ENCSR133RZO, ENCSR918TVE, and ENCSR251POP." Claude drafts from the ENCODE-compliant template:

> Histone ChIP-seq data for motor neurons and human pancreas tissue, and ATAC-seq data for
> human pancreas tissue, were obtained from the ENCODE Project (https://www.encodeproject.org).
> Experiment accessions: ENCSR425FUS, ENCSR133RZO, ENCSR918TVE, ENCSR251POP. All ENCODE data
> are freely available under unrestricted use policy.

Always list specific ENCSR accessions -- "data were obtained from ENCODE" alone is
insufficient for reproducibility.

## Step 5: Write the Acknowledgment Section

**You ask Claude:** "Draft an acknowledgment section for my ENCODE data."

> This work used data generated by the ENCODE Consortium (encodeproject.org). The
> ENCODE Project is funded by the National Human Genome Research Institute (NHGRI).
> We thank the Michael Snyder laboratory (Stanford University) for generating the
> motor neuron histone ChIP-seq and pancreas ATAC-seq data, and the Bradley Bernstein
> laboratory (Broad Institute) for generating the pancreas histone ChIP-seq data used
> in this study.

Lab-specific acknowledgments are drawn from the `lab` field of the tracked experiments.
NHGRI acknowledgment is required by ENCODE data use policy.

## Step 6: Build a Supplementary Table

**You ask Claude:** "Export a supplementary table of all experiments I used."

**Claude calls:** `encode_export_data(format="tsv")` -- the output is a 17-column table:
accession, assay_title, target, organism, organ, biosample_type, biosample_summary, lab,
assembly, status, date_released, replication_type, life_stage, publication_count, pmids,
derived_file_count and external_reference_count. Include this as Supplementary Table S1.

## Best Practices

- **Follow ENCODE's citing policy.** [Citing ENCODE](https://www.encodeproject.org/help/citing-encode/) asks for the integrative analysis paper (PMID 22955616), the portal papers (Luo et al. 2020, PMID 31713622; Kagda et al. 2025, PMID 41168159), the uniform pipelines preprint (Hitz et al. 2023, DOI 10.1101/2023.04.04.535623), an acknowledgment of the consortium and production labs, and the ENCSR/ENCFF accessions you used.
- **Cite both consortium and lab papers.** Add ENCODE Phase 3 (PMID 32728249) when you use phase III data or cCREs, and the individual experiment publications for specific datasets.
- **Check publication trust first.** Run `publication-trust` on each cited paper to catch retractions before submission.
- **Cite the published version, not the preprint.** Use `convert_article_ids` to check whether a bioRxiv preprint has a journal DOI.
- **Include ENCFF accessions in methods.** Beyond ENCSR accessions, list specific file accessions (peak files, signal tracks) you analyzed.

## Related Skills

| Skill | Use for |
|-------|---------|
| `track-experiments` | Building and managing your local experiment library |
| `cross-reference` | Linking experiments to PubMed, GEO, DOI, and other identifiers |
| `data-provenance` | Logging derived files for the methods section |
| `publication-trust` | Verifying cited papers are not retracted or compromised |

---
*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
