# Histone Aggregation — Literature References

**Last updated:** 2026-09-22
**Purpose:** Reference catalog for the histone-aggregation skill — papers supporting the union-based approach for aggregating histone ChIP-seq peaks across experiments, donors, and labs, plus per-sample noise filtering and confidence annotation.

---

## ChIP-seq Data Integration

---

### Oki et al. 2018 — ChIP-Atlas: large-scale ChIP-seq data integration

- **Citation:** Oki S, Ohta T, Shioi G, Hatanaka H, Ogasawara O, Okuda Y, Kawaji H, Nakaki R, Sese J, Meno C. ChIP-Atlas: a data-mining suite powered by full integration of public ChIP-seq data. EMBO Reports, 19(12):e46255, 2018.
- **DOI:** [10.15252/embr.201846255](https://doi.org/10.15252/embr.201846255)
- **PMID:** 30413482 | **PMC:** PMC6280645
- **Citations:** ~597
- **Key findings:** Integrated >70,000 public ChIP-seq datasets from SRA/ENCODE/Roadmap using a union approach — all peak calls are included without consensus filtering. Demonstrated that the union of peaks across experiments, labs, and antibody lots provides the most comprehensive catalog of binding sites for any given target. ChIP-Atlas provides evidence that presence in any one dataset is sufficient to catalog a binding site, supporting this skill's union-based aggregation approach.

---

### Gorkin et al. 2020 — ENCODE Phase 3 chromatin state integration

- **Citation:** Gorkin DU, Barozzi I, Zhao Y, et al. An atlas of dynamic chromatin landscapes in mouse fetal development. Nature, 583(7818):744-751, 2020.
- **DOI:** [10.1038/s41586-020-2093-3](https://doi.org/10.1038/s41586-020-2093-3)
- **PMID:** 32728240 | **PMC:** PMC7398618
- **Citations:** ~301
- **Key findings:** As part of ENCODE, performed 1,128 histone ChIP-seq and 132 ATAC-seq assays across 72 mouse fetal tissue-stages (8 stages from E10.5 to birth) and integrated them into a unified set of chromatin state annotations, then used those states to identify dynamic enhancers and key transcriptional regulators. Supports integrating every sample's peaks per mark and tissue, as in the aggregation workflow in this skill.

---

## Peak Quality Filtering

---

### "Perna et al. 2024" — unverified source for the 25th-percentile signalValue filter

- **Citation (as previously given):** Perna A, et al. Evaluating peak consistency across ChIP-seq processing pipelines. BMC Genomics, 2024.
- **Status:** Unverified. No paper with this author, title and journal is in PubMed or Crossref, and there is no DOI or PMID for it. The closest record is Gunasekaran M, Perna S, Lee B. An Evaluation of NarrowPeak Quality Metrics in ChIP-Seq Datasets: SignalValue, Q-Value, and Their Relationship with Chromatin Markers. Proceedings of the 13th International Conference on Bioinformatics and Biomedical Science (ICBBS 2024). DOI: [10.1145/3704198.3704206](https://doi.org/10.1145/3704198.3704206). Its abstract reports that signalValue and q-value are highly correlated (~80%) and how both relate to DNase and H3K4me3/H3K27me3 signal; it does not report that the top 75% of peaks by signalValue are the most consistent across pipelines.
- **How this skill uses it:** The per-sample filter that drops peaks below the 25th percentile of signalValue (narrowPeak column 7) is a heuristic of this skill, not a published threshold. Peak sets with fewer than 1,000 peaks are not filtered.

---

### Amemiya et al. 2019 — ENCODE Blacklist

- **Citation:** Amemiya HM, Kundaje A, Boyle AP. The ENCODE Blacklist: Identification of Problematic Regions of the Genome. Scientific Reports, 9:9354, 2019.
- **DOI:** [10.1038/s41598-019-45839-z](https://doi.org/10.1038/s41598-019-45839-z)
- **PMID:** 31249361
- **Citations:** ~1,372
- **Key findings:** Defined the comprehensive set of problematic genomic regions (blacklist v2) for filtering functional genomics data, including centromeres, telomeres, rDNA repeats, and satellite DNA. These regions produce artifact peaks in ChIP-seq due to multi-mapping, collapsed repeats, and reference assembly errors. Blacklist filtering is the essential first step before any peak aggregation — artifact peaks in blacklisted regions would otherwise appear as high-confidence binding sites supported by multiple experiments, when they are actually universal artifacts.

---

## Alternative Aggregation Methods

---

### Newell et al. 2021 — ChIP-R: rank-product peak combination

- **Citation:** Newell R, Pienaar R, Balderson B, Piper M, Essebier A, Bodén M. ChIP-R: Assembling reproducible sets of ChIP-seq and ATAC-seq peaks from multiple replicates. Genomics, 113(4):1855-1866, 2021.
- **DOI:** [10.1016/j.ygeno.2021.04.026](https://doi.org/10.1016/j.ygeno.2021.04.026)
- **PMID:** 33878366
- **Citations:** ~26
- **Key findings:** Introduced ChIP-R, a rank-product method for combining peaks from multiple replicates that works directly on narrowPeak files without requiring raw BAM files. ChIP-R ranks peaks by signal intensity within each replicate and uses the rank-product statistic to identify consistently enriched regions. Suitable as an alternative to the simple union merge when the user wants a more statistically principled combination method. However, for comprehensive cataloging ("is this mark ever bound here?"), the union approach is more appropriate than rank-product filtering.

---

### Jalili et al. 2015 — MSPC: multiple sample peak calling

- **Citation:** Jalili V, Matteucci M, Masseroli M, Morelli MJ. Using combined evidence from replicates to evaluate ChIP-seq peaks. Bioinformatics, 31(17):2761-2769, 2015.
- **DOI:** [10.1093/bioinformatics/btv293](https://doi.org/10.1093/bioinformatics/btv293)
- **PMID:** 25957351
- **Citations:** ~50
- **Key findings:** MSPC (Multiple Sample Peak Calling) rescues weak-but-real binding sites that stringent single-sample callers (including IDR) would discard, by exploiting the principle that a weak peak present across multiple replicates is more likely to be real than a weak peak in only one. Uses Fisher's combined probability test on p-values from individual peak callers. More sensitive than IDR-based approaches for union-based peak catalogs, particularly useful for detecting binding sites with variable enrichment across experiments.

---

### Hecht et al. 2023 — PBS: probability of being signal

- **Citation:** Hecht V, Dong K, Rajesh S, Shpilker P, Wekhande S, Shoresh N. Analyzing histone ChIP-seq data with a bin-based probability of being signal. PLoS Computational Biology, 19(10):e1011568, 2023.
- **DOI:** [10.1371/journal.pcbi.1011568](https://doi.org/10.1371/journal.pcbi.1011568)
- **PMID:** 37862349
- **Key findings:** Introduced the Probability-of-Being-Signal (PBS) approach for comparing histone ChIP-seq datasets that differ in read depth, ChIP efficiency and target size. PBS fits a gamma distribution to read counts in non-overlapping 5 kb genomic bins to model the background and assigns each bin a probability (0-1) of being signal, which puts datasets on a common scale. It works from reads in bins, not from narrowPeak files, and handles broad repressive marks that peak callers often miss. Relevant for aggregation scenarios where ENCODE experiments from different labs have widely varying sequencing depths — PBS puts them on a common scale instead of treating all peak sets as equivalent.

---

## Histone Mark Biology

See `histone-marks-reference.md` (co-located in this directory) for the comprehensive chromatin biology catalog (1,442 lines, 74 references).

---

### Landt et al. 2012 — ChIP-seq quality standards

- **Citation:** Landt SG, Marinov GK, Kundaje A, Kheradpour P, Pauli F, Batzoglou S, Bernstein BE, Bickel P, Brown JB, Cayting P, Chen Y, DeSalvo G, Epstein C, Fisher-Aylor KI, Euskirchen G, Gerstein M, Gertz J, Hartemink AJ, Hoffman MM, Iyer VR, Jung YL, Karmakar S, Kellis M, Kharchenko PV, Li Q, Liu T, Liu XS, Ma L, Milosavljevic A, Myers RM, Park PJ, Pazin MJ, Perry MD, Raha D, Reddy TE, Rozowsky J, Shoresh N, Sidow A, Slattery M, Stamatoyannopoulos JA, Tolstorukov MY, White KP, Xi S, Farnham PJ, Lieb JD, Wold BJ, Snyder M. ChIP-seq guidelines and practices of the ENCODE and modENCODE consortia. Genome Research, 22(9):1813-1831, 2012.
- **DOI:** [10.1101/gr.136184.111](https://doi.org/10.1101/gr.136184.111)
- **PMID:** 22955991 | **PMC:** PMC3431496
- **Citations:** ~2,000
- **Key findings:** Set out the 2012 ENCODE/modENCODE ChIP-seq guidelines: FRiP >= 1%, NSC > 1.05, RSC > 0.8, NRF >= 0.8, and IDR replicate concordance (IDR applies to TF ChIP-seq; ENCODE does not run it on histone data). Current ENCODE standards differ (NRF > 0.9, PBC1 > 0.9, PBC2 > 10, 20M usable fragments for narrow marks and 45M for broad marks, no FRiP threshold); Step 2 of this skill gates on the audit counts and on the 20M/45M usable-fragment depth. Also defined the distinction between narrow marks (point-source) and broad marks (domain) that determines the merge strategy (-d parameter) used in this skill.

---

### Quinlan & Hall 2010 — BEDTools

- **Citation:** Quinlan AR, Hall IM. BEDTools: a flexible suite of utilities for comparing genomic features. Bioinformatics, 26(6):841-842, 2010.
- **DOI:** [10.1093/bioinformatics/btq033](https://doi.org/10.1093/bioinformatics/btq033)
- **PMID:** 20110278
- **Citations:** ~12,000
- **Key findings:** The primary computational tool for peak aggregation in this skill. `bedtools merge` with `-c 4 -o count_distinct` performs the union merge while counting unique supporting samples. `bedtools intersect` with `-v` flag performs blacklist filtering. `bedtools multiinter` provides an alternative that tracks which specific samples support each region. BEDTools' efficient interval arithmetic enables processing of millions of peaks across dozens of experiments.
