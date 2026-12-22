---
type: llm
---

PASS if the response says not to use "IDR thresholded peaks" for H3K27me3 because ENCODE's histone ChIP-seq pipeline does not run IDR (IDR thresholded peaks come from the TF ChIP-seq and ATAC-seq pipelines), and recommends the "replicated peaks" output type, or "pseudoreplicated peaks" for experiments with a single replicate.
FAIL if it recommends IDR thresholded peaks for H3K27me3, or names no ENCODE output type to use.
