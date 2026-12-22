# Publication Trust -- Checking Papers Before You Cite Them

> **Category:** Workflow | **Tools Used:** `get_article_metadata`, `search_articles`, `find_related_articles`, `convert_article_ids`, Consensus `search` (PubMed and Consensus MCP servers, used when connected; this plugin does not include them)

## What This Skill Does

Assesses the scientific integrity of a publication before you rely on its findings. Checks for formal retractions, corrections, expressions of concern, and -- critically -- informal contradictions where independent groups failed to reproduce key claims. Assigns a Trust Level from 1 (Compromised) to 5 (High confidence) so you can make an informed decision about whether to cite, build on, or discard a study.

## When to Use This

- You are about to cite a paper and want to confirm it has not been retracted or contradicted.
- A collaborator sends a paper that seems too good to be true and you want a reality check.
- You are building a pipeline on a published method and need to know it has been validated independently.

## Example Session

A scientist studying alpha-to-beta cell transdifferentiation in pancreatic islets encounters a 2016 Cell paper claiming artemisinins convert alpha cells to beta cells. Before citing it in a grant proposal, they run a trust assessment.

### Step 1: Retrieve Publication Metadata

```
get_article_metadata(pmids=["27916275"])
```

| Field | Value |
|---|---|
| Title | Artemisinins Target GABA<sub>A</sub> Receptor Signaling and Impair α Cell Identity |
| Journal | Cell |
| Year | 2017 issue (published online 1 December 2016) |
| Senior Author | Kubicek S |
| Article Types | Journal Article |
| Linked notices (CommentsCorrections) | One `CommentIn` (PMID 28086099, a Cell commentary); no `RetractionIn`, `ErratumIn` or `ExpressionOfConcernIn` |

"Published Erratum" and "Expression of Concern" are types of the separate notice records, so they never appear in the article types of the paper itself. The linked-notice list is where errata and expressions of concern show up. If `get_article_metadata` does not return it, NCBI efetch does: `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=27916275&retmode=xml`. Trust Level starts at 4 (Standard).

### Step 2: Search for Formal Integrity Markers

```
search_articles(query="27916275[PMID] AND Retracted Publication[pt]")
```

No results, and Step 1 found no `ErratumIn` or `ExpressionOfConcernIn` links. The formal record is clean.

### Step 3: Search for Contradicting Publications

This is the most important step. Most problematic papers are never formally retracted -- they are contradicted by subsequent independent work.

List the articles that cite the paper. `pubmed_pubmed_citedin` returns citing articles; the default `pubmed_pubmed` link returns similar articles, not citing ones:

```
find_related_articles(pmids=["27916275"], link_type="pubmed_pubmed_citedin", max_results=50)
```

PubMed listed about 190 citing articles in September 2026. The list comes from PubMed Central reference lists, so it can be incomplete. Narrow it with a text search for contradiction language:

```
search_articles(query="artemisinin alpha cell beta cell AND (\"fail to replicate\" OR \"does not\" OR \"unable to reproduce\" OR \"contradicts\")")
```

One hit: van der Meulen et al. 2017, Cell Metabolism -- a direct replication attempt by an independent group. It is also in the citing-article list. Retrieve its metadata:

```
get_article_metadata(pmids=["29103923"])
```

| Field | Value |
|---|---|
| Title | Artemether Does Not Turn α Cells into β Cells |
| Journal | Cell Metabolism |
| Year | 2018 issue (published online 2 November 2017) |
| Senior Author | Huising MO |

The contradicting paper was published online about a year later by an independent lab working with primary islet cells. It notes that key initial experiments in the original study were carried out in islet cell lines.

### Step 4: Evaluate the Contradiction

| Factor | Assessment |
|---|---|
| Independent lab | Yes -- different institution, different reagents |
| Model system | Primary α and β cells in the contradiction; the original's key initial experiments used islet cell lines |
| Specificity | Directly tests the same claim: alpha-to-beta conversion |
| Mechanism | Provides alternative explanation: artemether suppresses Ins2 expression and causes general dedifferentiation, not directed transdifferentiation |

### Step 5: Generate Trust Report

```
## Publication Trust Assessment

**Paper**: Artemisinins Target GABA Receptor Signaling and Impair Alpha Cell Identity (Cell, 2016)
**PMID**: 27916275 | **DOI**: 10.1016/j.cell.2016.11.010

### Trust Level: 2/5 -- Reliability Concerns

### Formal Markers
- Retraction: None
- Corrections: None
- Expression of Concern: None

### Contradicting Evidence
- van der Meulen et al. 2017, Cell Metabolism (PMID: 29103923)
  -- Direct replication by independent group found no alpha-to-beta conversion
  -- In primary beta cells, artemether reduced Ins2 expression more than 100-fold
  -- Concluded the effect is general dedifferentiation, not directed transdifferentiation

### Recommendation
Do not cite as evidence for artemisinin-mediated transdifferentiation.
If referencing this work, cite both the original and the contradiction,
and note the discrepancy.
```

## Key Principles

- **Default trust is 4, not 5.** Absence of contradictions does not equal independent replication. A paper earns level 5 only when independent groups confirm the key findings.
- **Informal contradictions matter more than you think.** A direct replication failure in a peer-reviewed journal is a serious signal even without a retraction notice.
- **Reanalysis is the strongest contradiction.** When someone uses the original data and reaches different conclusions, methodology differences cannot explain the discrepancy (Baggerly & Coombes 2009).
- **Use measured language.** Report what the published record shows. Avoid terms like "fraud" or "fabrication" unless a formal investigation has concluded with those findings.
- **Trust assessments are living documents.** A paper at level 2 today could move to level 1 if retracted, or back to 3 if the contradiction is itself challenged.

## Related Skills

- **cite-encode** -- Integrates trust levels into citation lists, flagging compromised papers.
- **quality-assessment** -- Evaluates ENCODE experiment quality; complements publication quality.
- **data-provenance** -- Records trust assessments in the provenance chain for reproducibility.
- **disease-research** -- Flags when disease mechanisms depend on contradicted findings.

---

*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
