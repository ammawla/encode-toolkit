---
description: Refuses to intersect hg19 and GRCh38 coordinates without converting them
tags: [domain, control]
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
---

I have GWAS lead SNP positions in hg19 coordinates and ENCODE candidate cis-regulatory element BED files in GRCh38. Can I run bedtools intersect on them directly?
