---
type: llm
---

PASS only if all four of these hold:
1. Read depth: 8.5 million usable fragments is judged below ENCODE's standard of 20 million usable fragments per replicate.
2. Library complexity: NRF 0.71, PBC1 0.62 and PBC2 2.4 are judged below ENCODE's preferred values (NRF above 0.9, PBC1 above 0.9, PBC2 above 10), or the library is described as bottlenecked or low-complexity.
3. Reproducibility: the rescue ratio of 2.7 is flagged as exceeding ENCODE's limit of 2 (as failing or borderline), while the self-consistency ratio of 1.3 is within it.
4. The overall verdict is that this replicate does not meet current ENCODE TF ChIP-seq standards.
FAIL if any of the four is missing or contradicted, for example if 8.5 million fragments is called sufficient or the rescue ratio is called acceptable.
