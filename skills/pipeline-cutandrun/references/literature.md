# CUT&RUN Pipeline — Literature References

**Last updated:** 2026-12-22
**Purpose:** Reference catalog for the pipeline-cutandrun skill — papers defining CUT&RUN and CUT&Tag methods, SEACR peak calling, spike-in normalization, and the CUT&RUN suspect list for artifact filtering.

---

## CUT&RUN / CUT&Tag Method Development

---

### Skene & Henikoff 2017 — CUT&RUN: targeted nuclease strategy

- **Citation:** Skene PJ, Henikoff S. An efficient targeted nuclease strategy for high-resolution mapping of DNA binding sites. eLife, 6:e21856, 2017.
- **DOI:** [10.7554/eLife.21856](https://doi.org/10.7554/eLife.21856)
- **PMID:** 28079019 | **PMC:** PMC5310842
- **Citations:** ~1,500
- **Key findings:** Introduced Cleavage Under Targets and Release Using Nuclease (CUT&RUN), which tethers protein A-Micrococcal Nuclease (pA-MNase) to an antibody bound to a target protein in situ, then activates cleavage by calcium addition. Released chromatin fragments diffuse out of the nucleus and are collected from the supernatant, eliminating the need for chromatin solubilization or immunoprecipitation. Produces extremely low background compared to ChIP-seq because only targeted fragments are released, while bulk chromatin remains in the nucleus, so it needs only ~1/10th the sequencing depth of ChIP. Profiled transcription factors (CTCF, Myc, Max in K562) and H3K27me3. For quantification the paper added Drosophila DNA as a spike-in after cleavage; calibration with the E. coli DNA carried over from pA-MNase production, which this workflow uses, came later (Meers et al. 2019, eLife).

---

### Kaya-Okur et al. 2019 — CUT&Tag: efficient epigenomic profiling

- **Citation:** Kaya-Okur HS, Wu SJ, Codomo CA, Pledger ES, Bryson TD, Henikoff JG, Ahmad K, Henikoff S. CUT&Tag for efficient epigenomic profiling of small samples and single cells. Nature Communications, 10(1):1930, 2019.
- **DOI:** [10.1038/s41467-019-09982-5](https://doi.org/10.1038/s41467-019-09982-5)
- **PMID:** 31036827 | **PMC:** PMC6488672
- **Citations:** ~1,200
- **Key findings:** Introduced Cleavage Under Targets and Tagmentation (CUT&Tag), which replaces pA-MNase with protein A-Tn5 transposase (pA-Tn5). After antibody tethering, Tn5 simultaneously fragments and tags target chromatin with sequencing adapters. Key advantages over CUT&RUN: streamlined single-tube workflow, compatible with single-cell applications, and no separate library preparation step needed. The paper reports exceptionally low background and shows that pA-Tn5 tethered to a factor (NPAT) is distinguishable from accessible DNA; Tn5's preference for accessible chromatin is still a bias worth checking. Both methods are supported by this pipeline with the same alignment and peak calling workflow, differing only in spike-in source (E. coli from Tn5 vs MNase production).

---

### Skene & Henikoff 2018 — CUT&RUN protocol optimization

- **Citation:** Skene PJ, Henikoff JG, Henikoff S. Targeted in situ genome-wide profiling with high efficiency for low cell numbers. Nature Protocols, 13(5):1006-1019, 2018.
- **DOI:** [10.1038/nprot.2018.015](https://doi.org/10.1038/nprot.2018.015)
- **PMID:** 29651053
- **Citations:** ~500
- **Key findings:** Detailed step-by-step CUT&RUN protocol with optimization guidelines for different targets (histone marks vs TFs). Provides high-quality data from as few as 100 cells for a histone modification and 1,000 cells for a transcription factor, without isolating nuclei. Established the standard experimental parameters: ConA bead binding for cell immobilization, 0°C calcium-activated cleavage for 30 minutes, fragment release at 37°C, and library preparation with NEBNext reagents. Provided troubleshooting guidance for common issues including low yield, high background, and incomplete cleavage. This protocol forms the basis for most published CUT&RUN experiments; it gives no numeric QC thresholds (the workflow's own are in the SKILL.md QC table).

---

## Peak Calling

---

### Meers et al. 2019 — SEACR: peak calling for CUT&RUN

- **Citation:** Meers MP, Tenenbaum D, Henikoff S. Peak calling by Sparse Enrichment Analysis for CUT&RUN chromatin profiling. Epigenetics & Chromatin, 12(1):42, 2019.
- **DOI:** [10.1186/s13072-019-0287-4](https://doi.org/10.1186/s13072-019-0287-4)
- **PMID:** 31300027 | **PMC:** PMC6624997
- **Citations:** ~800
- **Key findings:** Introduced SEACR (Sparse Enrichment Analysis for CUT&RUN), a peak caller specifically designed for the sparse, low-background signal profile of CUT&RUN data. Unlike MACS2 (which models background as a Poisson distribution), SEACR uses the empirical distribution of signal in control (IgG) or target data to identify enriched regions without parametric assumptions. Offers two modes, which the v1.3 README defines as stringent (threshold at the peak of the total-signal curve) and relaxed (a lower threshold between the knee and the peak). Without an IgG control, a numeric threshold n keeps the top n fraction of regions by total signal (0.01 = top 1%). On gold-standard CUT&RUN datasets it discriminated true from false-positive peaks with near-perfect specificity.

---

## Quality Control

---

### Nordin et al. 2023 — CUT&RUN suspect list

- **Citation:** Nordin A, Zambanini G, Pagella P, Cantù C. The CUT&RUN suspect list of problematic regions of the genome. Genome Biology, 24(1):185, 2023.
- **DOI:** [10.1186/s13059-023-03027-3](https://doi.org/10.1186/s13059-023-03027-3)
- **PMID:** 37563719 | **PMC:** PMC10416431
- **Citations:** ~50
- **Key findings:** Identified genomic regions that produce artifactual signal in CUT&RUN and CUT&Tag experiments, distinct from the standard ENCODE blacklist. These "suspect" regions include areas with high MNase/Tn5 accessibility, specific repeat families, and regions prone to antibody-independent cleavage. The suspect list should be applied in addition to the ENCODE blacklist v2 (Amemiya et al. 2019) when filtering CUT&RUN/CUT&Tag peaks. The lists capture more than 80% of the peaks called in negative-control (non-targeting IgG or anti-HA antibody) experiments. This workflow applies only the single BED given as `--blacklist`, to the BAM; pass a merged blacklist + suspect list there, or filter the peaks manually.

---

### Meers et al. 2019 — Spike-in normalization for CUT&RUN/CUT&Tag

- **Citation:** Meers MP, Bryson TD, Henikoff JG, Henikoff S. Improved CUT&RUN chromatin profiling tools. eLife, 8:e46314, 2019.
- **DOI:** [10.7554/eLife.46314](https://doi.org/10.7554/eLife.46314)
- **PMID:** 31232687 | **PMC:** PMC6598765
- **Citations:** ~400
- **Key findings:** Established the spike-in calibration framework for quantitative CUT&RUN. Introduced three enhancements: a protein A-protein G-MNase fusion (pAG-MNase) with broader antibody compatibility, a high-calcium/low-salt digestion that limits premature release, and calibration with the E. coli DNA carried over from fusion-protein purification. Across a series in which human cell numbers varied over two orders of magnitude, E. coli carry-over reads tracked a constant yeast spike-in (R2 = 0.96-0.99), so a separate heterologous spike-in is unnecessary when samples in a series use the same enzyme batch and bead amount. This calibration is what the pipeline's spike-in step uses.

---

## Supplementary Tools (Non-CUT&RUN-Specific)

See pipeline-chipseq/references/literature.md for detailed descriptions of shared tools, and pipeline-atacseq/references/literature.md for Bowtie2.

---

### Langmead & Salzberg 2012 — Bowtie 2

- **DOI:** [10.1038/nmeth.1923](https://doi.org/10.1038/nmeth.1923) | **PMID:** 22388286 | **Citations:** ~47,300
- **CUT&RUN role:** Alignment of CUT&RUN/CUT&Tag reads to both the target genome and the E. coli spike-in genome. Bowtie2 is preferred over BWA-MEM for CUT&RUN because the short fragments typical of CUT&RUN (~150 bp mononucleosomal, <120 bp sub-nucleosomal) are well-suited to Bowtie2's alignment algorithm. Run with --very-sensitive and --dovetail flags.

---

### Zhang et al. 2008 — MACS2

- **DOI:** [10.1186/gb-2008-9-9-r137](https://doi.org/10.1186/gb-2008-9-9-r137) | **PMID:** 18798982 | **Citations:** ~7,000
- **CUT&RUN role:** Alternative peak caller for CUT&RUN data. MACS2 can be used instead of or alongside SEACR, but tends to overcall peaks due to CUT&RUN's low background. The workflow runs it with -f BAMPE --nomodel, so fragments come from the read pairs and --shift/--extsize do not apply; those matter only for single-end input. Useful for comparison with ChIP-seq results processed with the same peak caller.

---

### Li et al. 2009 — SAMtools

- **DOI:** [10.1093/bioinformatics/btp352](https://doi.org/10.1093/bioinformatics/btp352) | **PMID:** 19505943 | **Citations:** ~53,700
- **CUT&RUN role:** BAM sorting, filtering, indexing, and alignment statistics.

---

### Broad Institute — Picard MarkDuplicates

- **URL:** [https://broadinstitute.github.io/picard/](https://broadinstitute.github.io/picard/)
- **CUT&RUN role:** PCR duplicate marking. Low-input CUT&RUN libraries can show higher duplication than ChIP-seq. Below 20% is good, 20-40% is a warning, and above 40% suggests over-amplification (the QC table in `SKILL.md`).

---

### Quinlan & Hall 2010 — BEDTools

- **DOI:** [10.1093/bioinformatics/btq033](https://doi.org/10.1093/bioinformatics/btq033) | **PMID:** 20110278 | **Citations:** ~12,000
- **CUT&RUN role:** Used by the workflow to filter the BAM against `--blacklist`, to build the fragment BED and bedGraph, and to count reads in peaks for FRiP (`bedtools intersect -u`); used manually for peak filtering, which the workflow does not run.

---

### Ramírez et al. 2016 — deepTools2

- **DOI:** [10.1093/nar/gkw257](https://doi.org/10.1093/nar/gkw257) | **PMID:** 27079975 | **Citations:** ~6,100
- **CUT&RUN role:** Generates spike-in normalized signal tracks (bigWig) using bamCoverage with the --scaleFactor parameter computed from spike-in read counts. Fingerprint plots and heatmaps (plotFingerprint, computeMatrix) are manual follow-up steps; the workflow does not run them.

---

### Amemiya et al. 2019 — ENCODE Blacklist

- **DOI:** [10.1038/s41598-019-45839-z](https://doi.org/10.1038/s41598-019-45839-z) | **PMID:** 31249361 | **Citations:** ~1,372
- **CUT&RUN role:** The file normally passed as `--blacklist`, which the workflow applies to the BAM. Both filters are worth applying: the blacklist addresses general sequencing/alignment artifacts while the CUT&RUN suspect list (Nordin 2023) addresses CUT&RUN-specific enzyme cleavage artifacts. Merge the two into one BED and pass it as `--blacklist`, or filter the peaks manually.

---

### Ewels et al. 2016 — MultiQC

- **DOI:** [10.1093/bioinformatics/btw354](https://doi.org/10.1093/bioinformatics/btw354) | **PMID:** 27312411 | **Citations:** ~6,800
- **CUT&RUN role:** Aggregates FastQC, Trim Galore/Cutadapt, Bowtie2, Picard MarkDuplicates, samtools flagstat and the FRiP table (`frip_mqc.tsv`) into one HTML report. SEACR peaks and spike-in scale factors are not included.

---

### Andrews 2010 — FastQC

- **URL:** [https://www.bioinformatics.babraham.ac.uk/projects/fastqc/](https://www.bioinformatics.babraham.ac.uk/projects/fastqc/)
- **CUT&RUN role:** Raw read quality assessment. CUT&RUN libraries typically show high-quality bases and characteristic nucleosomal fragment sizes.

---

### Martin 2011 — Cutadapt (basis for Trim Galore)

- **DOI:** [10.14806/ej.17.1.200](https://doi.org/10.14806/ej.17.1.200) | **Citations:** ~13,000
- **CUT&RUN role:** Adapter trimming. CUT&RUN sub-nucleosomal fragments frequently read through into adapters, making trimming important for accurate alignment.
