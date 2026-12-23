# WGBS Pipeline — Literature References

**Last updated:** 2026-03-07
**Purpose:** Reference catalog for the pipeline-wgbs skill — papers defining ENCODE WGBS processing standards, bisulfite-aware alignment, methylation extraction, and quality assessment for whole-genome bisulfite sequencing.

---

## DNA Methylation Method & Standards

---

### Lister et al. 2009 — Human DNA methylomes at base resolution

- **Citation:** Lister R, Pelizzola M, Dowen RH, Hawkins RD, Hon G, Tonti-Filippini J, Nery JR, Lee L, Ye Z, Ngo QM, Edsall L, Antosiewicz-Bourget J, Stewart R, Ruotti V, Millar AH, Thomson JA, Ren B, Ecker JR. Human DNA methylomes at base resolution show widespread epigenomic differences. Nature, 462(7271):315-322, 2009.
- **DOI:** [10.1038/nature08514](https://doi.org/10.1038/nature08514)
- **PMID:** 19829295 | **PMC:** PMC2857523
- **Citations:** ~5,000
- **Key findings:** First base-resolution whole-genome DNA methylation maps for human (H1 ESCs and IMR90 fibroblasts). Demonstrated that ~25% of all methylated cytosines in embryonic stem cells are in non-CpG context (CHG, CHH), a phenomenon largely absent in differentiated cells. Identified widespread methylation differences between cell types, including large partially methylated domains (PMDs) covering ~40% of the genome in fibroblasts that correlate with gene repression and late-replicating chromatin. Established WGBS as the reference method for comprehensive methylation profiling at single-nucleotide resolution.

---

### Schultz et al. 2015 — Human body epigenome maps

- **Citation:** Schultz MD, He Y, Whitaker JW, Hariharan M, Mukamel EA, Leung D, Rajagopal N, Nery JR, Urich MA, Chen H, Lin S, Lin Y, Jung I, Schmitt AD, Selvaraj S, Ren B, Sejnowski TJ, Wang W, Ecker JR. Human body epigenome maps reveal noncanonical DNA methylation variation. Nature, 523(7559):212-216, 2015.
- **DOI:** [10.1038/nature14465](https://doi.org/10.1038/nature14465)
- **PMID:** 26030523 | **PMC:** PMC4499021
- **Citations:** ~1,500
- **Key findings:** Generated high-coverage WGBS methylomes for 18 human tissue types from four individuals as part of the Roadmap Epigenomics Project, integrated with matched transcriptomes and each individual's phased genome. Identified widespread tissue-specific differential CG methylation, partially methylated domains, allele-specific methylation and transcription, and non-CG methylation (mCH) in almost all human tissues; mCH correlated with tissue-specific functions and was used to predict genes that escape X-chromosome inactivation. Established the analytical framework for WGBS data interpretation that the downstream methylation-aggregation skill uses; this pipeline stops at per-CpG calls.

---

### ENCODE Project Consortium 2020 — Expanded encyclopaedias of DNA elements

- **Citation:** ENCODE Project Consortium et al. Expanded encyclopaedias of DNA elements in the human and mouse genomes. Nature, 583(7818):699-710, 2020.
- **DOI:** [10.1038/s41586-020-2493-4](https://doi.org/10.1038/s41586-020-2493-4)
- **PMID:** 32728249 | **PMC:** PMC7410828
- **Citations:** ~2,500
- **Key findings:** ENCODE phase III summary: 5,992 new experimental datasets covering RNA transcription, chromatin structure and modification, DNA methylation, chromatin looping and protein occupancy, and a registry of 926,535 human and 339,815 mouse candidate cis-Regulatory Elements (cCREs). ENCODE's WGBS standards are not set in this paper but on the portal (https://www.encodeproject.org/data-standards/wgbs/): two or more biological replicates, 30x coverage per replicate, a C-to-T conversion rate of at least 98%, and a replicate Pearson correlation of at least 0.8 for CpGs with at least 10x coverage, with alignment to GRCh38 or mm10.

---

### Hitz et al. 2023 — The ENCODE Uniform Analysis Pipelines

- **Citation:** Hitz BC, Lee JW, Jolanki O, Kagda MS, et al. The ENCODE Uniform Analysis Pipelines. bioRxiv (preprint), 2023.
- **DOI:** [10.1101/2023.04.04.535623](https://doi.org/10.1101/2023.04.04.535623)
- **Citations:** ~110
- **Key findings:** Describes the ENCODE Data Coordination Center's uniform processing pipelines: Docker images and WDL workflows, published on GitHub and run with Cromwell on a workstation, an HPC cluster or the cloud, with every file, reference, software version and parameter recorded on the ENCODE Portal. ENCODE's WGBS pipeline among them (`ENCODE-DCC/wgbs-pipeline`) aligns and calls methylation with gemBS; the ENCODE3 pipeline it replaced (`ENCODE-DCC/dna-me-pipeline`) used Bismark. This skill's Bismark + MethylDackel workflow is neither of them.

---

### Foox et al. 2021 — The SEQC2 epigenomics quality control (EpiQC) study

- **Citation:** Foox J, Nordlund J, Lalancette C, Gong T, Lacey M, Lent S, Langhorst BW, Ponnaluri VKC, et al. The SEQC2 epigenomics quality control (EpiQC) study. Genome Biology, 22(1):332, 2021.
- **DOI:** [10.1186/s13059-021-02529-2](https://doi.org/10.1186/s13059-021-02529-2)
- **PMID:** 34872606 | **PMC:** PMC8650396
- **Key findings:** Multi-site benchmark from the FDA's Epigenomics Quality Control Group. Seven human reference cell lines were profiled in replicate with three WGBS library protocols (TruSeq DNA Methylation, Accel-NGS MethylSeq, SPLAT), oxidative bisulfite sequencing, enzymatic methyl-seq (EM-seq), targeted capture, nanopore sequencing and EPIC arrays, and analysed with several aligners including Bismark and bwa-meth. Assays agreed well overall but differed in read-mapping efficiency, CpG capture and coverage. Useful as a reference for choosing a protocol and aligner; this pipeline's QC bands are not taken from it.

---

## Core Pipeline Tools

---

### Krueger & Andrews 2011 — Bismark

- **Citation:** Krueger F, Andrews SR. Bismark: a flexible aligner and methylation caller for Bisulfite-Seq applications. Bioinformatics, 27(11):1571-1572, 2011.
- **DOI:** [10.1093/bioinformatics/btr167](https://doi.org/10.1093/bioinformatics/btr167)
- **PMID:** 21493656 | **PMC:** PMC3102221
- **Citations:** ~4,000
- **Key findings:** Introduced Bismark, the most widely used bisulfite-aware aligner. Bismark performs in silico C-to-T conversion of both the reference genome and sequencing reads, then aligns using Bowtie2 as the backend. After alignment, it determines the original methylation state of each cytosine by comparing the unconverted read to the reference. Handles all three cytosine contexts (CpG, CHG, CHH) and generates comprehensive methylation reports. This pipeline uses Bismark with Bowtie2 as its only aligner, on read pairs given with -1/-2. Overlapping mates are not double-counted because MethylDackel, not Bismark, calls methylation and counts each overlapping position once (--no_overlap belongs to Bismark's own methylation extractor, which this pipeline does not run).

---

### Pedersen et al. 2014 — bwa-meth

- **Citation:** Pedersen BS, Eyring K, De S, Yang IV, Schwartz DA. Fast and accurate alignment of long bisulfite-seq reads. arXiv:1401.1129, 2014.
- **DOI:** [10.48550/arXiv.1401.1129](https://doi.org/10.48550/arXiv.1401.1129)
- **Citations:** ~200
- **Key findings:** Introduced bwa-meth, an alternative bisulfite-aware aligner that wraps BWA-MEM for bisulfite-converted reads. Like Bismark it aligns in-silico converted reads to C-to-T and G-to-A converted copies of the reference, but with BWA-MEM, a general-purpose mapper that supports insertions, deletions and clipped alignments. Particularly advantageous for longer reads (>100 bp) where BWA-MEM's local alignment outperforms Bowtie2's end-to-end mode. Not an option of this pipeline and not in its container image: references/02-bismark-alignment.md gives the commands for running it by hand as an alternative to Bismark.

---

### MethylDackel — Methylation extraction from BAM files

- **Citation:** Ryan DP. MethylDackel: A (mostly) universal methylation extractor for BS-seq experiments. GitHub, 2023.
- **URL:** [https://github.com/dpryan79/MethylDackel](https://github.com/dpryan79/MethylDackel)
- **Key findings:** MethylDackel (formerly PileOMeth) extracts per-base methylation metrics from BAM files produced by any bisulfite-aware aligner. This pipeline runs `MethylDackel extract --mergeContext --CHG --CHH`, which writes one bedGraph per context; an awk step converts those to the ENCODE bedMethyl format and drops sites below --min_coverage (MethylDackel's own --minDepth is not used). `MethylDackel mbias` runs on every sample for inspection only; --OT/--OB position trimming is a manual re-extraction step, not something the pipeline applies. Replaces Bismark's built-in methylation extractor with improved speed and flexibility.

---

## Quality Control

---

### Ewels et al. 2016 — MultiQC

- **Citation:** Ewels P, Magnusson M, Lundin S, Käller M. MultiQC: summarize analysis results for multiple tools and samples in a single report. Bioinformatics, 32(19):3047-3048, 2016.
- **DOI:** [10.1093/bioinformatics/btw354](https://doi.org/10.1093/bioinformatics/btw354)
- **PMID:** 27312411 | **Citations:** ~6,800
- **WGBS role:** Aggregates QC metrics from FastQC, Trim Galore, Bismark alignment reports and Bismark deduplication reports into a unified HTML report, giving a batch-level view of mapping rates, the methylation percentages in each context and duplication across all samples. MultiQC 1.21 has no MethylDackel module and the pipeline does not give it the M-bias files; those plots are in bismark/mbias/.

---

## Supplementary Tools (Non-WGBS-Specific)

See pipeline-chipseq/references/literature.md for detailed descriptions of shared tools.

---

### Li et al. 2009 — SAMtools

- **DOI:** [10.1093/bioinformatics/btp352](https://doi.org/10.1093/bioinformatics/btp352) | **PMID:** 19505943 | **Citations:** ~53,700
- **WGBS role:** Coordinate-sorts and indexes the deduplicated Bismark BAM, and indexes the genome FASTA (samtools faidx) for MethylDackel. BAM filtering (samtools view) and samtools flagstat are manual steps described in references/03-dedup-filtering.md and 05-qc-metrics.md.

---

### Broad Institute — Picard MarkDuplicates

- **URL:** [https://broadinstitute.github.io/picard/](https://broadinstitute.github.io/picard/)
- **WGBS role:** PCR duplicate marking and removal for aligners without their own deduplication, such as bwa-meth run by hand. This pipeline deduplicates with deduplicate_bismark; Picard is not in the image. Deduplication matters for WGBS because PCR amplification of bisulfite-converted DNA is biased toward unmethylated molecules (which align better after conversion), making duplicates non-random. Duplication rates above 30% indicate limited library complexity and can bias methylation estimates.

---

### Andrews 2010 — FastQC

- **URL:** [https://www.bioinformatics.babraham.ac.uk/projects/fastqc/](https://www.bioinformatics.babraham.ac.uk/projects/fastqc/)
- **WGBS role:** Raw read quality assessment. Bisulfite-converted reads have characteristic quality profiles: reduced base diversity (most Cs converted to Ts), asymmetric per-base composition, and lower quality scores than standard WGS. These patterns are expected and not cause for concern in WGBS data.

---

### Martin 2011 — Cutadapt (basis for Trim Galore)

- **DOI:** [10.14806/ej.17.1.200](https://doi.org/10.14806/ej.17.1.200) | **Citations:** ~13,000
- **WGBS role:** Adapter trimming via Trim Galore wrapper. Particularly important for WGBS because bisulfite conversion reduces sequence complexity, making adapter contamination harder to detect. Trim Galore includes bisulfite-specific adapter detection and optional RRBS-aware trimming (--rrbs flag) for reduced representation data.

---

### Amemiya et al. 2019 — ENCODE Blacklist

- **DOI:** [10.1038/s41598-019-45839-z](https://doi.org/10.1038/s41598-019-45839-z) | **PMID:** 31249361 | **Citations:** ~1,372
- **WGBS role:** Blacklist v2 filtering removes artifact-prone regions before downstream analysis. In WGBS, blacklisted regions can show aberrant methylation estimates due to alignment artifacts in repetitive sequences. This pipeline does not apply it: filter the bedMethyl files downstream, for example with `bedtools intersect -v` (bedtools is not in the container image; it ships with the conda environment).

---

## Additional Relevant Papers

---

### Hansen et al. 2012 — BSmooth: large-scale WGBS smoothing

- **Citation:** Hansen KD, Langmead B, Irizarry RA. BSmooth: from whole genome bisulfite sequencing reads to differentially methylated regions. Genome Biology, 13(10):R83, 2012.
- **DOI:** [10.1186/gb-2012-13-10-r83](https://doi.org/10.1186/gb-2012-13-10-r83)
- **PMID:** 23034175 | **PMC:** PMC3491411
- **Citations:** ~1,200
- **Key findings:** Introduced local-likelihood smoothing for WGBS data, demonstrating that single-CpG methylation estimates from WGBS are inherently noisy even at high coverage, and that smoothing across neighboring CpGs substantially improves differential methylation detection. Established the analytical framework for identifying differentially methylated regions (DMRs) from WGBS data, implemented in the bsseq R/Bioconductor package. Relevant for downstream analysis of pipeline output.

---

### Peters et al. 2015 — DMRcate: differentially methylated region analysis

- **Citation:** Peters TJ, Buckley MJ, Statham AL, Pidsley R, Samaras K, Lord RV, Clark SJ, Molloy PL. De novo identification of differentially methylated regions in the human genome. Epigenetics & Chromatin, 8:6, 2015.
- **DOI:** [10.1186/1756-8935-8-6](https://doi.org/10.1186/1756-8935-8-6)
- **PMID:** 25972926 | **PMC:** PMC4429355
- **Citations:** ~900
- **Key findings:** Introduced DMRcate, which identifies and ranks differentially methylated regions by Gaussian-kernel smoothing of the differential methylation signal from replicated Illumina 450K array measurements, with significance assigned against a null model. It outperformed Bumphunter and Probe Lasso on simulated and real data. Its array-derived DMRs were validated against DMRs from whole-genome bisulfite sequencing of the same DNA samples. Relevant as a downstream DMR method; this pipeline stops at per-CpG calls.
