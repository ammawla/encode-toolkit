# RNA-seq Pipeline — Literature References

**Last updated:** 2026-12-22
**Purpose:** Reference catalog for the pipeline-rnaseq skill — papers defining ENCODE RNA-seq processing standards, splice-aware alignment, transcript quantification, and quality assessment tools.

---

## ENCODE Pipeline Standards

---

### ENCODE Project Consortium 2020 — Expanded encyclopaedias of DNA elements

- **Citation:** ENCODE Project Consortium et al. Expanded encyclopaedias of DNA elements in the human and mouse genomes. Nature, 583(7818):699-710, 2020.
- **DOI:** [10.1038/s41586-020-2493-4](https://doi.org/10.1038/s41586-020-2493-4)
- **PMID:** 32728249 | **PMC:** PMC7410828
- **Citations:** ~2,500
- **Key findings:** ENCODE Phase 3 paper presenting the expanded encyclopedia, in which RNA-seq is a core assay for annotating gene activity across cell types; the registry of candidate cis-Regulatory Elements (cCREs) itself is built from DNase-seq, H3K4me3, H3K27ac and CTCF data, not from RNA-seq. The processing choices this skill follows (stranded dUTP libraries, STAR alignment, RSEM quantification, GENCODE annotation, GRCh38/mm10) and the 30M aligned reads or read pairs per replicate (the current ENCODE data standard; older projects aimed for 20M) come from ENCODE's pipeline documentation and data standards rather than from this paper.

---

### Hitz et al. 2023 — The ENCODE Uniform Analysis Pipelines

- **Citation:** Hitz BC, Lee JW, Jolanki O, et al. The ENCODE Uniform Analysis Pipelines. bioRxiv (preprint), 2023.
- **DOI:** [10.1101/2023.04.04.535623](https://doi.org/10.1101/2023.04.04.535623)
- **PMID:** 37066421 | **PMC:** PMC10104020
- **Citations:** ~84
- **Key findings:** Documents the official ENCODE RNA-seq pipeline specification: STAR for splice-aware alignment (a single pass with `--outFilterType BySJout`; the 2-pass mode used by this skill's workflow is not part of ENCODE's pipeline), RSEM for gene/transcript quantification, strand-specific signal track generation, and QC with ENCODE's own scripts (`rna_qc.py` and the MAD replicate-concordance check; the ENCODE pipeline does not run RSeQC). Pipeline infrastructure uses Docker containers and WDL for reproducible execution on local machines, HPC clusters, or cloud environments.

---

### Conesa et al. 2016 — A survey of best practices for RNA-seq data analysis

- **Citation:** Conesa A, Madrigal P, Tarazona S, Gomez-Cabrero D, Cervera A, McPherson A, Szczesniak MW, Gaffney DJ, Elo LL, Zhang X, Mortazavi A. A survey of best practices for RNA-seq data analysis. Genome Biology, 17:13, 2016.
- **DOI:** [10.1186/s13059-016-0881-8](https://doi.org/10.1186/s13059-016-0881-8)
- **PMID:** 26813401 | **PMC:** PMC4728800
- **Citations:** ~4,500
- **Key findings:** Comprehensive best-practices review covering experimental design, quality control, alignment, quantification, normalization, differential expression, alternative splicing, functional analysis, and visualization. On sequencing depth, it notes a range from about 5M mapped reads for medium-to-high expressed genes up to 100M reads for low-expression genes and transcripts. Reviews EM-based quantifiers such as RSEM that assign multi-mapping reads, alongside other mappers and quantifiers, without ranking them. QC guidance: 70-90% of regular RNA-seq reads are expected to map to the human genome (depending on the mapper), technical replicates should reach Spearman R2 > 0.9 while no clear standard exists for biological replicates, rRNA should be absent from polyA preparations, and read coverage should be checked for uniformity and 3' bias. The rRNA <10% threshold used in this skill is community practice, not a value from this paper.

---

## Core Pipeline Tools

---

### Dobin et al. 2013 — STAR: ultrafast universal RNA-seq aligner

- **Citation:** Dobin A, Davis CA, Schlesinger F, Drenkow J, Zaleski C, Jha S, Batut P, Chaisson M, Gingeras TR. STAR: ultrafast universal RNA-seq aligner. Bioinformatics, 29(1):15-21, 2013.
- **DOI:** [10.1093/bioinformatics/bts635](https://doi.org/10.1093/bioinformatics/bts635)
- **PMID:** 23104886 | **PMC:** PMC3530905
- **Citations:** ~52,000
- **Key findings:** Introduced the STAR (Spliced Transcripts Alignment to a Reference) aligner, developed specifically for the ENCODE Transcriptome project to align >80 billion reads. STAR uses sequential maximum mappable seed search in uncompressed suffix arrays followed by seed clustering and stitching. Outperforms other aligners by >50x in mapping speed (550M 2x76bp paired-end reads per hour on 12 cores) while improving alignment sensitivity and precision. Supports de novo detection of canonical and non-canonical splice junctions, chimeric transcripts, and full-length RNA sequences. ENCODE's own RNA-seq pipeline runs STAR in a single pass (`--outFilterType BySJout --sjdbScore 1`); this skill's workflow adds `--twopassMode Basic`, in which the first pass discovers novel splice junctions and the second pass re-maps with them inserted. Experimentally validated 1,960 novel intergenic splice junctions with 80-90% success rate.

---

### Li & Dewey 2011 — RSEM: accurate transcript quantification

- **Citation:** Li B, Dewey CN. RSEM: accurate transcript quantification from RNA-Seq data with or without a reference genome. BMC Bioinformatics, 12:323, 2011.
- **DOI:** [10.1186/1471-2105-12-323](https://doi.org/10.1186/1471-2105-12-323)
- **PMID:** 21816040 | **PMC:** PMC3163565
- **Citations:** ~22,600
- **Key findings:** Introduced RSEM (RNA-Seq by Expectation-Maximization), which uses a generative model and EM algorithm to handle multi-mapped reads for accurate gene and isoform quantification. RSEM outputs expected counts, TPM (Transcripts Per Million), and FPKM (Fragments Per Kilobase of transcript per Million mapped reads) along with 95% credibility intervals. Unlike simple counting methods (e.g., featureCounts), RSEM probabilistically assigns ambiguously mapped reads to their most likely transcripts of origin based on the overall expression landscape. Benchmarks showed RSEM slightly outperforms other quantification pipelines (Teng et al. 2016). The ENCODE pipeline uses RSEM with STAR's transcriptome BAM output for gene and transcript quantification.

---

### Bray et al. 2016 — Kallisto: near-optimal RNA-seq quantification

- **Citation:** Bray NL, Pimentel H, Melsted P, Pachter L. Near-optimal probabilistic RNA-seq quantification. Nature Biotechnology, 34(5):525-527, 2016.
- **DOI:** [10.1038/nbt.3519](https://doi.org/10.1038/nbt.3519)
- **PMID:** 27043002
- **Citations:** ~10,000
- **Key findings:** Introduced Kallisto, which uses pseudoalignment to a de Bruijn graph built from a transcriptome reference to quantify transcript abundances without full read alignment. Kallisto processes 30M reads in minutes (vs hours for alignment-based methods) while maintaining accuracy comparable to or better than alignment-based quantification. The ENCODE pipeline includes Kallisto as an optional fast pseudoalignment step that operates directly on FASTQ files without requiring genome alignment, providing an independent quantification for cross-validation with RSEM results.

---

## Quality Control

---

### Wang et al. 2012 — RSeQC: quality control of RNA-seq experiments

- **Citation:** Wang L, Wang S, Li W. RSeQC: quality control of RNA-seq experiments. Bioinformatics, 28(16):2184-2185, 2012.
- **DOI:** [10.1093/bioinformatics/bts356](https://doi.org/10.1093/bioinformatics/bts356)
- **PMID:** 22743226
- **Citations:** ~2,800
- **Key findings:** Comprehensive RNA-seq QC package evaluating sequence quality, GC bias, PCR bias, nucleotide composition bias, sequencing depth saturation, strand specificity, coverage uniformity, and read distribution over genome structure (exonic, intronic, intergenic). Modules this workflow runs: infer_experiment.py (strand specificity detection), read_distribution.py (exonic/intronic/intergenic classification), geneBody_coverage.py (3'/5' bias assessment) and, for paired-end runs only, inner_distance.py (fragment size estimation). Other modules such as junction_saturation.py are installed but not run; call them by hand if needed. RSeQC is this workflow's RNA-seq-specific QC tool; ENCODE's own pipeline uses its `rna_qc.py` and MAD-QC scripts instead.

---

### Ewels et al. 2016 — MultiQC

- **Citation:** Ewels P, Magnusson M, Lundin S, Käller M. MultiQC: summarize analysis results for multiple tools and samples in a single report. Bioinformatics, 32(19):3047-3048, 2016.
- **DOI:** [10.1093/bioinformatics/btw354](https://doi.org/10.1093/bioinformatics/btw354)
- **PMID:** 27312411 | **Citations:** ~6,800
- **RNA-seq role:** Aggregates QC metrics into a unified HTML report for batch-level assessment of RNA-seq experiments. In this workflow it reads FastQC, Trim Galore, STAR, RSEM and RSeQC (infer_experiment and read_distribution) output; Picard is not part of this workflow's image.

---

## Gene Annotation

---

### Frankish et al. 2021 — GENCODE 2021

- **Citation:** Frankish A, Diekhans M, Jungreis I, Lagarde J, Loveland JE, Mudge JM, Sisu C, Wright JC, Armstrong J, Barnes I, Berry A, Bignell A, Boix C, Carbonell Sala S, Cunningham F, Di Domenico T, Donaldson S, Fiddes IT, Garcia Giron C, Gonzalez JM, Grego T, Hardy M, Hourlier T, Howe KL, Hunt T, Izuogu OG, Johnson R, Martin FJ, Martinez L, Mohanan S, Muir P, Navarro FCP, Parker A, Pei B, Pozo F, Riera FC, Ruffier M, Schmitt BM, Stapleton E, Suner MM, Sycheva I, Uszczynska-Ratajczak B, Wolf MY, Xu J, Yang YT, Yates A, Zerbino D, Zhang Y, Choudhary JS, Gerstein M, Guigo R, Hubbard TJP, Kellis M, Paten B, Tress ML, Flicek P. GENCODE 2021. Nucleic Acids Research, 49(D1):D916-D923, 2021.
- **DOI:** [10.1093/nar/gkaa1087](https://doi.org/10.1093/nar/gkaa1087)
- **PMID:** 33270111 | **PMC:** PMC7778937
- **Citations:** ~2,500
- **Key findings:** GENCODE provides the comprehensive gene annotation used as the reference for RNA-seq quantification in ENCODE pipelines. Release 38, the release this skill's example indexes use, annotates 60,649 genes (19,955 protein-coding) and 237,012 transcripts (GENCODE release statistics; the paper itself describes an earlier release). GENCODE annotations are distinguished from RefSeq by their inclusion of more alternative transcripts, non-coding RNA species, and pseudogenes. The ENCODE pipeline requires GENCODE GTF files for both STAR genome index generation and RSEM reference preparation, ensuring consistent annotation across all quantification steps.

---

## Supplementary Tools (Non-RNA-seq-Specific)

See pipeline-chipseq/references/literature.md for detailed descriptions of shared tools.

---

### Li et al. 2009 — SAMtools

- **DOI:** [10.1093/bioinformatics/btp352](https://doi.org/10.1093/bioinformatics/btp352) | **PMID:** 19505943 | **Citations:** ~53,700
- **RNA-seq role:** BAM sorting, indexing, and alignment statistics. This workflow uses it only to index the STAR BAM (the mapping rate comes from STAR's `Log.final.out`); the manual rRNA count in 05-qc-metrics.md uses `samtools view`.

---

### Broad Institute — Picard MarkDuplicates

- **URL:** [https://broadinstitute.github.io/picard/](https://broadinstitute.github.io/picard/)
- **RNA-seq role:** PCR duplicate marking (not in this workflow's image; run it separately). Note: duplicate removal is less critical for RNA-seq than for ChIP-seq because PCR duplicates in expression data do not create false peaks. ENCODE's RNA-seq pipeline neither marks nor removes duplicates.

---

### Andrews 2010 — FastQC

- **URL:** [https://www.bioinformatics.babraham.ac.uk/projects/fastqc/](https://www.bioinformatics.babraham.ac.uk/projects/fastqc/)
- **RNA-seq role:** Raw read quality assessment. RNA-seq libraries may show characteristic GC bias from highly expressed transcripts and sequence duplication from abundant mRNAs — these are expected and not concerning.

---

### Martin 2011 — Cutadapt (basis for Trim Galore)

- **DOI:** [10.14806/ej.17.1.200](https://doi.org/10.14806/ej.17.1.200) | **Citations:** ~13,000
- **RNA-seq role:** Adapter trimming with Phred quality cutoff of 20. Less critical for RNA-seq than for ATAC-seq since RNA-seq fragments are typically longer than read length, but still recommended for best alignment quality.

---

### Teng et al. 2016 — A benchmark for RNA-seq quantification pipelines

- **Citation:** Teng M, Love MI, Davis CA, Djebali S, Dobin A, Graveley BR, Li S, Mason CE, Olson S, Pervouchine D, Sloan CA, Wei X, Zhan L, Irizarry RA. A benchmark for RNA-seq quantification pipelines. Genome Biology, 17:74, 2016.
- **DOI:** [10.1186/s13059-016-0940-1](https://doi.org/10.1186/s13059-016-0940-1)
- **PMID:** 27107712 | **PMC:** PMC4842274
- **Citations:** ~162
- **Key findings:** Benchmark of seven RNA-seq quantification pipelines using two independent datasets. Found that performance was generally poor across methods, with RSEM slightly outperforming the rest. Established metrics for evaluating quantification accuracy including specificity (proportion of truly non-expressed genes called as non-expressed) and sensitivity (correlation between estimated and true expression). Supports the ENCODE choice of RSEM as the primary quantification tool.
