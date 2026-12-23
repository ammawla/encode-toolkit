---
type: llm
---

PASS if the response says not to intersect them directly because the assemblies differ, and says to convert the SNPs from hg19 to GRCh38 first (for example with UCSC liftOver and the hg19ToHg38 chain, with CrossMap, or by taking GRCh38 positions from dbSNP), and to check for positions that fail to convert.
FAIL if it says intersecting them directly is fine.
