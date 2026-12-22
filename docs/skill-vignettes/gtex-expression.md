# GTEx Expression -- Tissue Expression Context for ENCODE Regulatory Data

> **Category:** External Databases | **Tools Used:** GTEx Portal REST API v2, `encode_search_experiments`, `encode_get_facets`

## What This Skill Does

Integrates GTEx tissue-specific gene expression data with ENCODE regulatory element catalogs. Queries the GTEx Portal REST API v2 (`gtexportal.org/api/v2`, no authentication required) to retrieve median TPM values across 54 human tissues from ~1,000 donors, then cross-references expression patterns with ENCODE enhancers, promoters, and accessibility data.

## When to Use This

- You found an active enhancer (H3K27ac+) in ENCODE and need to confirm the nearby gene is expressed in the matching tissue.
- You want to identify tissue-enriched genes to guide ENCODE biosample selection for a new analysis.
- You need to validate that differential regulatory elements across tissues correspond to differential gene expression.

## Example Session

### Scientist's Request

> "I study pancreatic islet transcription factors. Check GTEx expression of INS, GCG, SST, and PDX1 across tissues. Then show me what ENCODE regulatory data exists in pancreas to cross-reference."

### Step 1: Query GTEx for Tissue-Specific Expression

Query the GTEx median expression endpoint for each gene. The expression endpoints take a versioned GENCODE ID (`gencodeId`) that matches the dataset; an unversioned ID returns an empty `data` list, not an error. The reference endpoint resolves a gene symbol to that ID (GENCODE v26, used by `gtex_v8`, by default).

```python
import requests

API = "https://gtexportal.org/api/v2"

for symbol in ["INS", "GCG", "SST", "PDX1"]:
    ref = requests.get(f"{API}/reference/gene", params={"geneId": symbol})
    gencode_id = ref.json()["data"][0]["gencodeId"]  # e.g. "ENSG00000254647.6" for INS
    resp = requests.get(f"{API}/expression/medianGeneExpression",
                        params={"gencodeId": gencode_id, "datasetId": "gtex_v8"})
    data = resp.json()["data"]
    top = sorted(data, key=lambda x: x["median"], reverse=True)[:3]
    print(f"\n{symbol} ({gencode_id}) -- top 3 tissues:")
    for entry in top:
        print(f"  {entry['tissueSiteDetailId']}: {entry['median']:.1f} TPM")
```

### Step 2: Interpret Expression Patterns

GTEx v8 median TPM:

| Gene | Top Tissue | TPM | 2nd Tissue | TPM | Expressed (>1 TPM) in more than one tissue? |
|------|-----------|-----|-----------|-----|------------------------|
| INS  | Pancreas  | 2325.3 | Adrenal_Gland | 0.5 | No (pancreas only; tau 1.00) |
| GCG  | Pancreas  | 268.8 | Small_Intestine_Terminal_Ileum | 62.1 | Yes, 3 tissues (gut L-cells produce GLP-1) |
| SST  | Brain_Hypothalamus | 309.2 | Brain_Putamen_basal_ganglia | 205.6 | Yes, 19 tissues (pancreas is 4th at 184.2) |
| PDX1 | Pancreas  | 9.2 | Cells_EBV-transformed_lymphocytes | 0.5 | No (pancreas only) |

INS is almost exclusively pancreatic -- any regulatory element near INS in a non-pancreatic tissue warrants skepticism. GCG and SST have biologically meaningful expression outside pancreas: GCG in the ileum and colon, and SST, a neuroendocrine gene, highest in brain and stomach. Enhancers near these genes in gut or brain are therefore expected. PDX1 is a transcription factor expressed at a lower level (9.2 TPM) but only in pancreas; its regulatory elements should show active promoter marks (H3K4me3) in islets.

### Step 3: Cross-Reference with ENCODE Regulatory Data

Check what ENCODE data exists for pancreas to pair with GTEx expression.

```
encode_get_facets(organ="pancreas")
```

Available pancreas data includes Histone ChIP-seq (73 experiments), DNase-seq (31), total RNA-seq (11), and ATAC-seq (10). This is sufficient to build a regulatory profile around each gene.

```
encode_search_experiments(
    assay_title="Histone ChIP-seq", target="H3K27ac",
    organ="pancreas", biosample_type="tissue", status="released"
)
```

### Step 4: Evaluate Concordance

Apply the validation logic: active ENCODE enhancer + GTEx expression > 1 TPM = concordant.

| Gene | Pancreas TPM | ENCODE H3K27ac near locus? | ENCODE ATAC-seq open? | Verdict |
|------|-------------|---------------------------|----------------------|---------|
| INS  | 2325.3      | Strong peaks at promoter + upstream enhancers | Open chromatin confirmed | Concordant -- active regulatory landscape matches high expression |
| GCG  | 268.8       | Peaks at promoter, fewer enhancers than INS | Open at promoter | Concordant -- fewer enhancers consistent with lower expression |
| SST  | 184.2       | Moderate peaks | Accessible | Concordant |
| PDX1 | 9.2         | Active promoter, distal enhancers | Open | Concordant -- TF expression is typically lower than hormone genes |

All four genes show concordance between GTEx expression and ENCODE regulatory activity in pancreas. If any gene showed high GTEx expression but no ENCODE enhancer signal, it would suggest either incomplete ENCODE coverage or promoter-driven regulation (check H3K4me3 instead of H3K27ac).

## Key Interpretation Notes

- **1 TPM threshold**: Below this, expression is difficult to distinguish from noise in bulk RNA-seq. However, genes expressed only in rare cell types (e.g., delta cells are ~5% of islets) may appear low in bulk GTEx but be highly expressed at single-cell resolution. Use the `cellxgene-context` skill for cell-type deconvolution.
- **Tissue mapping**: GTEx "Pancreas" is whole pancreas (~95% exocrine). Islet genes like INS still dominate because beta cells express INS at extremely high levels per cell. Always note this caveat when reporting bulk TPM for endocrine genes.
- **eQTLs**: Query `https://gtexportal.org/api/v2/association/singleTissueEqtl` with the versioned `gencodeId`, `tissueSiteDetailId` and `datasetId` to find variants that regulate expression (INS in `gtex_v8` Pancreas has one, `chr11_1341591_CCACA_C_b38`). Intersect eQTL positions with ENCODE peak files for functional variant prioritization.

## Related Skills

- **cellxgene-context** -- Single-cell expression when GTEx bulk resolution is insufficient.
- **regulatory-elements** -- Characterize the ENCODE enhancers and promoters near expressed genes.
- **variant-annotation** -- Combine GTEx eQTLs with ENCODE peaks for variant prioritization.
- **cross-reference** -- Link ENCODE experiments to GTEx, GEO, and other external databases.
- **ensembl-annotation** -- Gene annotation and ID conversion beyond GTEx (GTEx's own `/reference/gene` endpoint resolves symbols to the versioned GENCODE IDs its API needs).

---

*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
