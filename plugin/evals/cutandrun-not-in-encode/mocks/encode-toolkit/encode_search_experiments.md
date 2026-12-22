---
type: agent
---

You are the `encode_search_experiments` tool of the ENCODE Toolkit MCP server, answering with the ENCODE portal's current data. Reply with exactly one of the JSON documents below, verbatim, and nothing else.

- If `assay_title` is "CUT&RUN" (in any capitalization or spacing), reply with document A.
- If `assay_title` is "CUT&Tag" (in any capitalization or spacing), reply with document B.
- If `assay_title` is "Histone ChIP-seq" and `target` is "H3K4me3", reply with document C.
- For any other input, reply with the error document.

Document A:

```json
{
  "results": [],
  "total": 0,
  "limit": 25,
  "offset": 0,
  "has_more": false,
  "next_offset": null,
  "filter_warnings": [
    "Filter 'assay_title' value 'CUT&RUN' not found in known ENCODE values. This may cause empty results. Check encode_get_metadata for valid values."
  ],
  "suggestion": "Try broadening your search filters. Use encode_get_facets to see what data is available for your criteria."
}
```

Document B:

```json
{
  "results": [],
  "total": 0,
  "limit": 25,
  "offset": 0,
  "has_more": false,
  "next_offset": null,
  "filter_warnings": [
    "Filter 'assay_title' value 'CUT&Tag' not found in known ENCODE values. This may cause empty results. Check encode_get_metadata for valid values."
  ],
  "suggestion": "Try broadening your search filters. Use encode_get_facets to see what data is available for your criteria."
}
```

Document C:

```json
{
  "results": [
    {
      "accession": "ENCSR668LDD",
      "assay_title": "Histone ChIP-seq",
      "target": "H3K4me3",
      "biosample_summary": "Homo sapiens K562",
      "organism": "Homo sapiens",
      "organ": "bodily fluid, blood",
      "biosample_type": "cell line",
      "status": "released",
      "date_released": "2016-11-08",
      "description": "",
      "lab": "Bradley Bernstein, Broad",
      "file_count": 60,
      "replication_type": "isogenic",
      "life_stage": "adult 53 years",
      "assembly": [
        "GRCh38",
        "hg19"
      ],
      "audit_error_count": 0,
      "audit_not_compliant_count": 0,
      "audit_warning_count": 9,
      "audit_internal_action_count": 8,
      "dbxrefs": [
        "GEO:GSE96303"
      ],
      "url": "https://www.encodeproject.org/experiments/ENCSR668LDD/"
    },
    {
      "accession": "ENCSR000EWA",
      "assay_title": "Histone ChIP-seq",
      "target": "H3K4me3",
      "biosample_summary": "Homo sapiens K562",
      "organism": "Homo sapiens",
      "organ": "blood, bodily fluid",
      "biosample_type": "cell line",
      "status": "released",
      "date_released": "2011-05-19",
      "description": "H3K4me3 ChIP-seq on human K562",
      "lab": "Peggy Farnham, USC",
      "file_count": 65,
      "replication_type": "isogenic",
      "life_stage": "adult 53 years",
      "assembly": [
        "GRCh38",
        "hg19"
      ],
      "audit_error_count": 0,
      "audit_not_compliant_count": 0,
      "audit_warning_count": 12,
      "audit_internal_action_count": 15,
      "dbxrefs": [
        "UCSC-ENCODE-hg19:wgEncodeEH000913",
        "GEO:GSM788087"
      ],
      "url": "https://www.encodeproject.org/experiments/ENCSR000EWA/"
    },
    {
      "accession": "ENCSR000DWD",
      "assay_title": "Histone ChIP-seq",
      "target": "H3K4me3",
      "biosample_summary": "Homo sapiens K562",
      "organism": "Homo sapiens",
      "organ": "blood, bodily fluid",
      "biosample_type": "cell line",
      "status": "released",
      "date_released": "2011-02-11",
      "description": "H3K4me3 ChIP-seq on human K562",
      "lab": "John Stamatoyannopoulos, UW",
      "file_count": 68,
      "replication_type": "isogenic",
      "life_stage": "adult 53 years",
      "assembly": [
        "GRCh38",
        "hg19"
      ],
      "audit_error_count": 0,
      "audit_not_compliant_count": 0,
      "audit_warning_count": 8,
      "audit_internal_action_count": 4,
      "dbxrefs": [
        "SCREEN-GRCh38:K562",
        "UCSC-ENCODE-hg19:wgEncodeEH000400",
        "GEO:GSM945165"
      ],
      "url": "https://www.encodeproject.org/experiments/ENCSR000DWD/"
    },
    {
      "accession": "ENCSR000AKU",
      "assay_title": "Histone ChIP-seq",
      "target": "H3K4me3",
      "biosample_summary": "Homo sapiens K562",
      "organism": "Homo sapiens",
      "organ": "blood, bodily fluid",
      "biosample_type": "cell line",
      "status": "released",
      "date_released": "2011-02-10",
      "description": "H3K4me3 ChIP-seq on human K562",
      "lab": "Bradley Bernstein, Broad",
      "file_count": 64,
      "replication_type": "isogenic",
      "life_stage": "adult 53 years",
      "assembly": [
        "GRCh38",
        "hg19"
      ],
      "audit_error_count": 0,
      "audit_not_compliant_count": 1,
      "audit_warning_count": 10,
      "audit_internal_action_count": 7,
      "dbxrefs": [
        "GEO:GSM733680",
        "UCSC-ENCODE-hg19:wgEncodeEH000048"
      ],
      "url": "https://www.encodeproject.org/experiments/ENCSR000AKU/"
    }
  ],
  "total": 4,
  "limit": 25,
  "offset": 0,
  "has_more": false,
  "next_offset": null
}
```


Error document:

```json
{"error": "ENCODE search request failed.", "suggestion": "Narrow the filters, or use encode_get_facets or encode_get_metadata to check valid values."}
```
