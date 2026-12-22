---
description: Produces a correct command for the toolkit's ATAC-seq Nextflow pipeline
tags: [pipeline]
max_turns: 15
allowed_tools: [Read, Glob, Grep, Skill]
---

I have paired-end ATAC-seq FASTQs for two biological replicates of a human cell line: rep1_R1.fq.gz, rep1_R2.fq.gz, rep2_R1.fq.gz and rep2_R2.fq.gz in a fastq/ folder. Give me the exact command to run this toolkit's ATAC-seq pipeline on them with Docker, through peak calling and IDR.
