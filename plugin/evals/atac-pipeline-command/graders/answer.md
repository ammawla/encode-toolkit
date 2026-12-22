---
type: llm
---

PASS if the command passes both replicates to --reads with a glob that pairs the R1 and R2 files (for example 'fastq/*_R{1,2}.fq.gz'), runs with the Docker-based local profile (-profile local), and does not turn off the IDR step.
FAIL if it processes only one replicate, sets single-end mode, skips IDR, or uses no container profile.
