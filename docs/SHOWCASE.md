# ENCODE Toolkit -- Showcase

> 47 skills. 20 live MCP tools. 7 executable Nextflow pipelines. About 240 literature references. Not a documentation wrapper -- a working genomics laboratory inside Claude Code.

---

## What This Is

ENCODE Toolkit is an independent, open-source client of the ENCODE portal (it is not made or endorsed by the ENCODE Consortium). It gives Claude direct, live access to the ENCODE REST API and, through its skills and companion MCP servers, cross-references 13 more databases. It ships with 47 expert skills that encode deep knowledge about assay-specific QC, data aggregation, pipeline execution, and publication workflow. Downloads are checked against ENCODE's MD5 checksums, and every derived file you log is recorded with its source accessions, tool and parameters. When you say "write me a methods section," the `data-provenance` skill reads the tracked experiments and that log and drafts the text with the accessions, file choices and citations.

Other genomics tools give you documentation. This one gives you a working laboratory.

---

## Quick Capability Highlights

### Real-Time Faceted Data Discovery

```
encode_get_facets(organ="pancreas")
```

```json
{
  "assay_title": [
    { "term": "Histone ChIP-seq", "count": 73 },
    { "term": "DNase-seq", "count": 31 },
    { "term": "Control ChIP-seq", "count": 28 },
    { "term": "TF ChIP-seq", "count": 25 }
  ],
  "target.label": [
    { "term": "CTCF", "count": 16 },
    { "term": "H3K4me3", "count": 16 },
    { "term": "H3K27ac", "count": 15 }
  ],
  "biosample_ontology.classification": [
    { "term": "tissue", "count": 200 },
    { "term": "cell line", "count": 51 },
    { "term": "in vitro differentiated cells", "count": 32 },
    { "term": "organoid", "count": 5 }
  ]
}
```

(An excerpt: each facet lists its most frequent terms first.) 288 experiments of every status, 278 of them released. 30 assay titles. 10 biosample terms. The landscape of available data before you commit to a search -- queried live from the ENCODE REST API, not a cached snapshot.

---

### Cross-Database Intelligence

One variant, rs7903146 in *TCF7L2*. Six databases. One conversation.

| Database | Query | What it returns |
|----------|-------|-----------------|
| **ENCODE** | Pancreas H3K27ac, CTCF and ATAC-seq at chr10:112,998,590 (GRCh38) | Whether the variant sits in a marked or accessible region, per donor |
| **GWAS Catalog** | Associations of rs7903146 | 64 type 2 diabetes associations (MONDO_0005148); OR 1.37 per T allele in Mahajan et al. 2018 |
| **ClinVar** | Clinical significance | "Risk factor" for type 2 diabetes susceptibility (no assertion criteria provided) |
| **GTEx** | TCF7L2 expression and eQTLs | Bulk tissue context; GTEx has pancreas but no islet samples |
| **gnomAD** | Population frequencies (v4 genomes) | T allele at 0.27 overall, 0.29 in non-Finnish Europeans, 0.03 in East Asians |
| **JASPAR** | Motif scan of both alleles | Which transcription factor profiles the T allele gains or loses |

Evidence from orthogonal data sources, with provenance logged at each step.

---

### Publication-Ready Citations with Trust Assessment

```
encode_get_citations(export_format="bibtex")
```

BibTeX and RIS export from tracked experiments. But first, the `publication-trust` skill evaluates every citation on a 5-level scale -- checking PubMed for retractions, expressions of concern, and informal replication failures that journals have not formally flagged. Level 5 (well-replicated) through Level 1 (retracted). A compromised citation can undermine an entire analysis built on it.

---

### Quality-Aware Analysis

Assay-specific, literature-backed QC thresholds -- not generic "check quality" advice:

| Assay | Metric | Threshold | Citation |
|-------|--------|-----------|----------|
| ChIP-seq | FRiP | >= 1% | Landt et al. 2012 (ENCODE's current standards set no FRiP threshold) |
| ChIP-seq | NSC | > 1.05 | Landt et al. 2012 |
| ChIP-seq | NRF / PBC1 / PBC2 | > 0.9 / > 0.9 / > 10 | ENCODE data standards |
| ATAC-seq | TSS enrichment | acceptable from 5 (GRCh38), 6 (hg19), 10 (mm10); ideal above 7, 10, 15 | ENCODE data standards |
| RNA-seq | Mapping rate | 70-90% | Conesa et al. 2016; ENCODE |
| WGBS | Bisulfite conversion | >= 98% | ENCODE data standards |
| Hi-C | Cis/trans ratio | > 60% | Yardimci et al. 2019 |
| CUT&RUN | Suspect list | Required | Nordin et al. 2023 |

The `quality-assessment` skill interprets these collectively. No single metric is sufficient.

---

### Union-Based Data Aggregation

Four aggregation skills implement a principled approach to combining data across experiments. Core insight: if a histone mark is detected at a genomic position in any individual, that position CAN be bound -- detection is binary once noise is filtered.

- **Histone/Accessibility**: Union merge of peaks across donors, with confidence tiers (HIGH/SUPPORTED/SINGLETON)
- **Hi-C**: Resolution-aware anchor matching for chromatin loops, accounting for ~50% inter-caller concordance (Wolff et al. 2022)
- **Methylation**: The exception -- continuous signal (0-100%), so per-CpG coverage-weighted averaging instead of union (Schultz et al. 2015)

---

### Executable Nextflow Pipelines

Seven complete pipelines with Docker containers and four deployment profiles (local, SLURM, GCP, AWS):

| Pipeline | Aligner | Caller | Special handling |
|----------|---------|--------|-----------------|
| **ChIP-seq** | BWA-MEM | MACS2 + IDR | Narrow/broad modes, input control |
| **ATAC-seq** | Bowtie2 | MACS2 | Tn5 offset, mitochondrial filtering |
| **RNA-seq** | STAR 2-pass | RSEM + Kallisto | Stranded or unstranded libraries (`--strandedness`) |
| **WGBS** | Bismark | MethylDackel | M-bias trimming |
| **Hi-C** | BWA | pairtools, Juicer + HiCCUPS | Multi-resolution contact maps |
| **DNase-seq** | BWA | Hotspot2 | Optional mappable-regions input, footprinting |
| **CUT&RUN** | Bowtie2 | SEACR | Spike-in calibration |

Real Nextflow DSL2 configs with process-level resource tuning. These are the toolkit's own pipelines, not the ENCODE Consortium's WDL pipelines: each builds its own image on `ubuntu:22.04` with pinned tool versions.

---

---

## Complete Research Workflow: Pancreas H3K27ac, CTCF and ATAC-seq at TCF7L2

What follows is one continuous research session, from the first query to a methods section. The
ENCODE tool calls and their replies are real: every accession, size and count was checked against
the live ENCODE portal in December 2026 (replies are trimmed where marked). The shell and R steps
are shown as commands only. Their output depends on your run, so no numbers are invented for them.

---

### Phase 1: Data Acquisition

**User:** Find H3K27ac histone ChIP-seq data from human pancreas tissue in ENCODE.

```
encode_search_experiments(
    assay_title="Histone ChIP-seq",
    organ="pancreas",
    target="H3K27ac",
    biosample_type="tissue",
    limit=5
)
```

```json
{
  "results": [
    {
      "accession": "ENCSR868ZOR",
      "assay_title": "Histone ChIP-seq",
      "target": "H3K27ac",
      "biosample_summary": "Homo sapiens pancreas tissue female adult (59 years)",
      "lab": "Bradley Bernstein, Broad",
      "date_released": "2020-09-10",
      "replication_type": "unreplicated",
      "file_count": 14,
      "assembly": ["GRCh38"],
      "audit_error_count": 0,
      "audit_not_compliant_count": 0,
      "audit_warning_count": 8,
      "dbxrefs": ["GEO:GSE167729"]
    },
    {
      "accession": "ENCSR029SIG",
      "assay_title": "Histone ChIP-seq",
      "target": "H3K27ac",
      "biosample_summary": "Homo sapiens pancreas tissue female child (16 years)",
      "lab": "Bradley Bernstein, Broad",
      "date_released": "2020-09-10",
      "replication_type": "isogenic",
      "file_count": 40,
      "audit_error_count": 0,
      "audit_not_compliant_count": 0,
      "audit_warning_count": 24
    },
    {
      "accession": "ENCSR245GEV",
      "assay_title": "Histone ChIP-seq",
      "target": "H3K27ac",
      "biosample_summary": "Homo sapiens pancreas tissue female adult (61 years)",
      "lab": "Bradley Bernstein, Broad",
      "date_released": "2020-09-10",
      "replication_type": "unreplicated",
      "audit_error_count": 0,
      "audit_not_compliant_count": 0,
      "audit_warning_count": 8
    },
    {
      "accession": "ENCSR137ZID",
      "assay_title": "Histone ChIP-seq",
      "target": "H3K27ac",
      "biosample_summary": "Homo sapiens pancreas tissue female adult (41 years)",
      "lab": "Bradley Bernstein, Broad",
      "date_released": "2020-09-10",
      "replication_type": "unreplicated",
      "audit_error_count": 0,
      "audit_not_compliant_count": 0,
      "audit_warning_count": 8
    },
    {
      "accession": "ENCSR432DPY",
      "assay_title": "Histone ChIP-seq",
      "target": "H3K27ac",
      "biosample_summary": "Homo sapiens body of pancreas tissue female adult (51 years)",
      "lab": "Bradley Bernstein, Broad",
      "date_released": "2019-02-11",
      "replication_type": "unreplicated",
      "assembly": ["GRCh38", "hg19"],
      "audit_error_count": 0,
      "audit_not_compliant_count": 0,
      "audit_warning_count": 4
    }
  ],
  "total": 12,
  "limit": 5,
  "offset": 0,
  "has_more": true,
  "next_offset": 5
}
```

(Each result carries the full 21-field `ExperimentSummary`; the entries above are
trimmed to the fields relevant here.)

**Claude:** 12 released H3K27ac ChIP-seq experiments on human pancreas tissue. The first five
come from the Bernstein lab and five female donors aged 16 to 61. None has an ERROR or
NOT_COMPLIANT audit flag. Four are unreplicated, so their peaks are "pseudoreplicated peaks";
ENCSR029SIG has two isogenic replicates, and its preferred peak file pools them. These five donors were also profiled for CTCF and
ATAC-seq (Phases 3 and 4), which is why I keep them together.

```
encode_track_experiment(accession="ENCSR868ZOR", notes="H3K27ac pancreas, F/59y, Bernstein lab")
encode_track_experiment(accession="ENCSR029SIG", notes="H3K27ac pancreas, F/16y, Bernstein lab")
encode_track_experiment(accession="ENCSR245GEV", notes="H3K27ac pancreas, F/61y, Bernstein lab")
encode_track_experiment(accession="ENCSR137ZID", notes="H3K27ac pancreas, F/41y, Bernstein lab")
encode_track_experiment(accession="ENCSR432DPY", notes="H3K27ac body of pancreas, F/51y, Bernstein lab")
```

Each call returns its own tracking record; the first one (its 9 `software` entries shortened to two):

```json
{
  "tracking": {
    "accession": "ENCSR868ZOR",
    "action": "tracked"
  },
  "auto_linked_references": [
    { "type": "geo_accession", "id": "GSE167729" }
  ],
  "publications_found": 0,
  "publications": [],
  "pipelines_found": 1,
  "pipelines": [
    {
      "title": "ENCODE4 v1.5.0 GRCh38",
      "version": "1.5.0",
      "software": [
        "...",
        { "name": "Bowtie 2", "version": "2.3.4.3" },
        { "name": "Samtools", "version": "1.9" },
        "..."
      ],
      "status": "released"
    }
  ]
}
```

The `notes` text is written to the tracker but is not echoed here -- read it back
with `encode_list_tracked`. The ENCODE record of ENCSR868ZOR cites no paper, so the methods
section in Phase 6 cites ENCODE the way the portal asks.

Now let me preview the peak files:

```
encode_batch_download(
    assay_title="Histone ChIP-seq",
    organ="pancreas",
    target="H3K27ac",
    biosample_type="tissue",
    preferred_default=True,
    assembly="GRCh38",
    file_format="bed",
    download_dir="/data/encode/pancreas_h3k27ac",
    organize_by="experiment",
    dry_run=True
)
```

```json
{
  "file_count": 20,
  "total_size": 26117928,
  "total_size_human": "24.9 MB",
  "files": [
    { "accession": "ENCFF610VHP", "file_format": "bed", "output_type": "pseudoreplicated peaks", "file_size": 684561, "file_size_human": "668.5 KB", "target_path": "/data/encode/pancreas_h3k27ac/ENCSR868ZOR/ENCFF610VHP.bed.gz", "already_exists": false },
    { "accession": "ENCFF770HCQ", "file_format": "bed", "output_type": "pseudoreplicated peaks", "file_size": 1394235, "file_size_human": "1.3 MB", "target_path": "/data/encode/pancreas_h3k27ac/ENCSR029SIG/ENCFF770HCQ.bed.gz", "already_exists": false },
    { "accession": "ENCFF335ROB", "file_format": "bed", "output_type": "pseudoreplicated peaks", "file_size": 1347671, "file_size_human": "1.3 MB", "target_path": "/data/encode/pancreas_h3k27ac/ENCSR029SIG/ENCFF335ROB.bed.gz", "already_exists": false },
    "... 17 more entries ..."
  ],
  "message": "Found 20 files (24.9 MB). Set dry_run=False to download.",
  "search_total": 20,
  "has_more": false,
  "next_offset": null
}
```

**Claude:** 20 preferred-default BED files for the 12 experiments, because several experiments
have two: one from each of two ENCODE analyses. ENCSR029SIG, for instance, has ENCFF770HCQ
(pooled over both replicates, from the newer analysis) and ENCFF335ROB (replicate 1 only).
For a union across donors I want one peak set per donor, so I download the newer-analysis file
of each of the five experiments instead of the whole batch:

```
encode_download_files(
    file_accessions=["ENCFF610VHP", "ENCFF770HCQ", "ENCFF714JDQ", "ENCFF498SSN", "ENCFF654QRM"],
    download_dir="/data/encode/pancreas_h3k27ac",
    organize_by="experiment",
    verify_md5=True
)
```

```json
{
  "downloaded": [
    { "accession": "ENCFF610VHP", "file_path": "/data/encode/pancreas_h3k27ac/ENCSR868ZOR/ENCFF610VHP.bed.gz", "file_size": 684561, "file_size_human": "668.5 KB", "success": true, "error": "", "md5_verified": true },
    { "accession": "ENCFF770HCQ", "file_path": "/data/encode/pancreas_h3k27ac/ENCSR029SIG/ENCFF770HCQ.bed.gz", "file_size": 1394235, "file_size_human": "1.3 MB", "success": true, "error": "", "md5_verified": true },
    { "accession": "ENCFF714JDQ", "file_path": "/data/encode/pancreas_h3k27ac/ENCSR245GEV/ENCFF714JDQ.bed.gz", "file_size": 782437, "file_size_human": "764.1 KB", "success": true, "error": "", "md5_verified": true },
    { "accession": "ENCFF498SSN", "file_path": "/data/encode/pancreas_h3k27ac/ENCSR137ZID/ENCFF498SSN.bed.gz", "file_size": 1348892, "file_size_human": "1.3 MB", "success": true, "error": "", "md5_verified": true },
    { "accession": "ENCFF654QRM", "file_path": "/data/encode/pancreas_h3k27ac/ENCSR432DPY/ENCFF654QRM.bed.gz", "file_size": 1251152, "file_size_human": "1.2 MB", "success": true, "error": "", "md5_verified": true }
  ],
  "errors": [],
  "summary": {
    "total_requested": 5,
    "successful": 5,
    "failed": 0,
    "total_size": 5461277,
    "total_size_human": "5.2 MB"
  }
}
```

The ENCODE DAC exclusion list ("blacklist") for GRCh38 is an ENCODE file too (annotation
ENCSR636HFF, 910 regions):

```
encode_download_files(
    file_accessions=["ENCFF356LFX"],
    download_dir="/data/encode/reference",
    verify_md5=True
)
```

Logging the source files:

```
encode_log_derived_file(
    file_path="/data/encode/pancreas_h3k27ac",
    source_accessions=["ENCSR868ZOR", "ENCSR029SIG", "ENCSR245GEV", "ENCSR137ZID", "ENCSR432DPY",
                       "ENCFF610VHP", "ENCFF770HCQ", "ENCFF714JDQ", "ENCFF498SSN", "ENCFF654QRM"],
    description="H3K27ac preferred-default peak files, one per donor (5 pancreas donors), GRCh38, bed narrowPeak",
    file_type="source_peaks",
    tool_used="ENCODE Toolkit 0.3.4, encode_download_files",
    parameters="organize_by=experiment, verify_md5=True"
)
```

---

### Phase 2: Union Peak Catalog

**User:** Create a union of the H3K27ac peaks across these donors.

**Claude:** Following the histone-aggregation approach: detection is binary once noise is
filtered, so a region marked in any donor stays in the catalog, annotated with how many donors
support it. The exclusion-list regions go first:

```bash
cd /data/encode/pancreas_h3k27ac
BLACKLIST=/data/encode/reference/ENCFF356LFX.bed.gz

# Remove exclusion-list regions, tag each peak with its donor's experiment, keep signalValue (column 7)
for exp in ENCSR868ZOR ENCSR029SIG ENCSR245GEV ENCSR137ZID ENCSR432DPY; do
    zcat ${exp}/*.bed.gz \
      | bedtools intersect -v -a stdin -b "$BLACKLIST" \
      | awk -v id="$exp" 'BEGIN{OFS="\t"} {print $1, $2, $3, id, $7}'
done \
  | sort -k1,1 -k2,2n \
  | bedtools merge -i stdin -c 4,5 -o count_distinct,max \
  > H3K27ac_union_5donors.bed

# Regions per number of supporting donors (column 4)
cut -f4 H3K27ac_union_5donors.bed | sort -n | uniq -c
```

Columns of the union file: chr, start, end, donor count, maximum signalValue. Regions seen in all
five donors are the constitutive pancreas set; regions seen in one donor are kept and flagged,
not dropped.

```
encode_log_derived_file(
    file_path="/data/encode/pancreas_h3k27ac/H3K27ac_union_5donors.bed",
    source_accessions=["ENCFF610VHP", "ENCFF770HCQ", "ENCFF714JDQ", "ENCFF498SSN", "ENCFF654QRM", "ENCFF356LFX"],
    description="Union of H3K27ac peaks across 5 pancreas donors after exclusion-list filtering. Columns: chr, start, end, donor_count, max_signalValue",
    file_type="union_peaks",
    tool_used="bedtools 2.31.0",
    parameters="bedtools intersect -v -b ENCFF356LFX; sort -k1,1 -k2,2n; bedtools merge -c 4,5 -o count_distinct,max"
)
```

---

### Phase 3: Transcription Factor Context

**User:** Which transcription factors has ENCODE profiled in pancreas tissue? I want to see where
they bind relative to these enhancers.

```
encode_search_experiments(
    assay_title="TF ChIP-seq",
    organ="pancreas",
    biosample_type="tissue",
    limit=10
)
```

```json
{
  "results": [
    { "accession": "ENCSR852BLA", "assay_title": "TF ChIP-seq", "target": "CTCF", "biosample_summary": "Homo sapiens pancreas tissue female child (16 years)", "lab": "Bradley Bernstein, Broad" },
    { "accession": "ENCSR113COJ", "assay_title": "TF ChIP-seq", "target": "CTCF", "biosample_summary": "Homo sapiens pancreas tissue female adult (59 years)", "lab": "Bradley Bernstein, Broad" },
    { "accession": "ENCSR253ALG", "assay_title": "TF ChIP-seq", "target": "CTCF", "biosample_summary": "Homo sapiens pancreas tissue female adult (61 years)", "lab": "Bradley Bernstein, Broad" },
    { "accession": "ENCSR774PGN", "assay_title": "TF ChIP-seq", "target": "CTCF", "biosample_summary": "Homo sapiens pancreas tissue female adult (41 years)", "lab": "Bradley Bernstein, Broad" },
    { "accession": "ENCSR585KBH", "assay_title": "TF ChIP-seq", "target": "CTCF", "biosample_summary": "Homo sapiens body of pancreas tissue female adult (51 years)", "lab": "Bradley Bernstein, Broad" },
    { "accession": "ENCSR687APM", "assay_title": "TF ChIP-seq", "target": "CTCF", "biosample_summary": "Homo sapiens body of pancreas tissue male adult (54 years)", "lab": "Bradley Bernstein, Broad" },
    { "accession": "ENCSR572DUJ", "assay_title": "TF ChIP-seq", "target": "CTCF", "biosample_summary": "Homo sapiens body of pancreas tissue male adult (37 years)", "lab": "Bradley Bernstein, Broad" },
    { "accession": "ENCSR979DMN", "assay_title": "TF ChIP-seq", "target": "POLR2A", "biosample_summary": "Homo sapiens body of pancreas tissue female adult (53 years)", "lab": "Michael Snyder, Stanford" },
    { "accession": "ENCSR265PFQ", "assay_title": "TF ChIP-seq", "target": "CTCF", "biosample_summary": "Homo sapiens body of pancreas tissue male adult (54 years)", "lab": "Michael Snyder, Stanford" },
    { "accession": "ENCSR517FVL", "assay_title": "TF ChIP-seq", "target": "POLR2A", "biosample_summary": "Homo sapiens body of pancreas tissue male adult (54 years)", "lab": "Michael Snyder, Stanford" }
  ],
  "total": 16,
  "limit": 10,
  "offset": 0,
  "has_more": true,
  "next_offset": 10
}
```

**Claude:** ENCODE's TF ChIP-seq on pancreas tissue covers two factors only: CTCF and POLR2A.
The islet lineage factors (PDX1, NKX6-1, FOXA2, MAFB, NKX2-2) have no ENCODE pancreas ChIP-seq,
and TCF7L2, REST and SIN3A are profiled only in the Panc1 cancer cell line. For islet factors,
the geo-connector skill finds published islet ChIP-seq in GEO. What ENCODE does offer is CTCF
from the same five donors as the H3K27ac data (ENCSR852BLA, ENCSR113COJ, ENCSR253ALG,
ENCSR774PGN and ENCSR585KBH share donors with ENCSR029SIG, ENCSR868ZOR, ENCSR245GEV, ENCSR137ZID
and ENCSR432DPY), so insulator sites and enhancers can be compared within each person.

TF ChIP-seq has "IDR thresholded peaks". I take the preferred file of each experiment's newest
analysis (ENCSR585KBH also has a preferred file from an older ENCODE3 analysis):

```
encode_download_files(
    file_accessions=["ENCFF263JRA", "ENCFF092IAE", "ENCFF797NOY", "ENCFF682RNL", "ENCFF511EXS"],
    download_dir="/data/encode/pancreas_ctcf",
    organize_by="experiment",
    verify_md5=True
)
```

The five files come to 1.9 MB. Then, per donor:

```bash
# H3K27ac regions with and without a CTCF peak, for the donor-matched pairs
cd /data/encode
while read h3 ctcf; do
    zcat pancreas_h3k27ac/${h3}/*.bed.gz | cut -f1-3 | sort -k1,1 -k2,2n > ${h3}.bed
    zcat pancreas_ctcf/${ctcf}/*.bed.gz  | cut -f1-3 | sort -k1,1 -k2,2n > ${ctcf}.bed
    echo -e "${h3}\t${ctcf}\t$(bedtools intersect -u -a ${h3}.bed -b ${ctcf}.bed | wc -l)\t$(wc -l < ${h3}.bed)"
done <<'PAIRS'
ENCSR868ZOR ENCSR113COJ
ENCSR029SIG ENCSR852BLA
ENCSR245GEV ENCSR253ALG
ENCSR137ZID ENCSR774PGN
ENCSR432DPY ENCSR585KBH
PAIRS
```

Each line reports the H3K27ac experiment, its CTCF partner, the H3K27ac peaks that overlap a
CTCF peak, and all H3K27ac peaks of that donor.

---

### Phase 4: Accessibility Signal

**User:** Get a pancreas ATAC-seq signal track for the same donors.

```
encode_search_files(
    file_format="bigWig",
    assay_title="ATAC-seq",
    organ="pancreas",
    biosample_type="tissue",
    assembly="GRCh38",
    preferred_default=True,
    limit=5
)
```

```json
{
  "results": [
    {
      "accession": "ENCFF034MTS",
      "file_format": "bigWig",
      "file_type": "bigWig",
      "output_type": "signal p-value",
      "output_category": "signal",
      "file_size": 1411919715,
      "file_size_human": "1.3 GB",
      "assembly": "GRCh38",
      "biological_replicates": [1],
      "technical_replicates": ["1_1", "1_2"],
      "status": "released",
      "download_url": "https://www.encodeproject.org/files/ENCFF034MTS/@@download/ENCFF034MTS.bigWig",
      "s3_uri": "s3://encode-public/2021/03/16/e95f4271-ec33-4c66-a38b-0ad682a04ea3/ENCFF034MTS.bigWig",
      "md5sum": "63b264a4981c4d1d881bec9318fbe905",
      "experiment_accession": "ENCSR251POP",
      "experiment_assay": "ATAC-seq",
      "biosample_summary": "",
      "preferred_default": true,
      "date_created": "2021-03-16T22:20:38.202888+00:00"
    },
    "... 4 more file records ..."
  ],
  "total": 9,
  "limit": 5,
  "offset": 0,
  "has_more": true,
  "next_offset": 5
}
```

**Claude:** ENCSR251POP is ATAC-seq from the 61-year-old donor of ENCSR245GEV (H3K27ac) and
ENCSR253ALG (CTCF). Its preferred signal track is ENCFF034MTS (signal p-value, 1.3 GB):

```
encode_download_files(
    file_accessions=["ENCFF034MTS"],
    download_dir="/data/encode/pancreas_atac",
    verify_md5=True
)
```

Before using other ATAC-seq experiments from this set, check their audits: ENCSR773USD (the
51-year-old donor) carries two NOT_COMPLIANT flags.

---

### Phase 5: Visualization at TCF7L2

**User:** Show the H3K27ac union, the CTCF peaks and the ATAC signal around rs7903146.

**Claude:** rs7903146, the strongest type 2 diabetes GWAS signal, lies in an intron of *TCF7L2*
at chr10:112,998,590 (GRCh38). A 20 kb window around it, with the visualization-workflow skill's
Gviz template:

```r
# plot_TCF7L2_rs7903146.R
library(Gviz)
library(rtracklayer)
library(GenomicRanges)

chr <- "chr10"; from <- 112988590; to <- 113008590
region <- GRanges(chr, IRanges(from, to))

atac <- DataTrack(
  range = "/data/encode/pancreas_atac/ENCFF034MTS.bigWig",
  genome = "hg38", chromosome = chr, from = from, to = to,
  name = "ATAC (ENCFF034MTS)", type = "histogram"
)
union <- import("/data/encode/pancreas_h3k27ac/H3K27ac_union_5donors.bed", which = region)
ctcf  <- import("/data/encode/pancreas_ctcf/ENCSR253ALG/ENCFF797NOY.bed.gz",
                format = "narrowPeak", which = region)
snp   <- GRanges(chr, IRanges(112998590, width = 1), name = "rs7903146")

tracks <- list(
  GenomeAxisTrack(name = "chr10 (GRCh38)"),
  atac,
  AnnotationTrack(union, name = "H3K27ac union (5 donors)", fill = "#FF8C00"),
  AnnotationTrack(ctcf,  name = "CTCF (ENCSR253ALG)",       fill = "#E41A1C"),
  AnnotationTrack(snp,   name = "rs7903146",                fill = "#000000")
)

pdf("/data/encode/figures/TCF7L2_rs7903146.pdf", width = 10, height = 6)
plotTracks(tracks, chromosome = chr, from = from, to = to)
dev.off()
```

```
encode_log_derived_file(
    file_path="/data/encode/figures/TCF7L2_rs7903146.pdf",
    source_accessions=["ENCFF034MTS", "ENCFF797NOY", "ENCSR868ZOR", "ENCSR029SIG", "ENCSR245GEV",
                       "ENCSR137ZID", "ENCSR432DPY"],
    description="Gviz plot of chr10:112,988,590-113,008,590 (GRCh38): ATAC signal, H3K27ac union, CTCF peaks, rs7903146",
    file_type="figure",
    tool_used="R, Gviz, rtracklayer, GenomicRanges",
    parameters="plot_TCF7L2_rs7903146.R"
)
```

---

### Phase 6: Methods Section

**User:** Write me a methods section of everything we just did.

**Claude:** The `data-provenance` skill reads the tracked experiments and the provenance log and
drafts the following (tool versions come from your environment; fill in the ones it lists as
missing):

---

#### Methods

##### Data acquisition

Histone ChIP-seq (H3K27ac), TF ChIP-seq (CTCF) and ATAC-seq data from human pancreas tissue
were obtained from the ENCODE portal (https://www.encodeproject.org; Luo et al., 2020; Kagda et
al., 2025) with the ENCODE Toolkit MCP server. Five H3K27ac experiments from five female donors
(16 to 61 years; ENCSR868ZOR, ENCSR029SIG, ENCSR245GEV, ENCSR137ZID, ENCSR432DPY) and the CTCF
experiments from the same donors (ENCSR113COJ, ENCSR852BLA, ENCSR253ALG, ENCSR774PGN,
ENCSR585KBH) were used, together with ATAC-seq from the 61-year-old donor (ENCSR251POP). We used
the processed GRCh38 files of the ENCODE uniform pipelines (Hitz et al., 2023): one
preferred-default peak file per experiment (pseudoreplicated peaks for H3K27ac, IDR thresholded
peaks for CTCF; file accessions in Table 1) and the ATAC-seq signal p-value track ENCFF034MTS.
File integrity was verified against the MD5 checksums in the ENCODE records.

**Table 1. ENCODE experiments used in this study.**

| Accession | Assay | Target | Biosample | Donor (sex/age) | Lab | Released | File used |
|-----------|-------|--------|-----------|-----------------|-----|----------|-----------|
| ENCSR868ZOR | Histone ChIP-seq | H3K27ac | pancreas | F / 59y | Bernstein | 2020-09-10 | ENCFF610VHP (pseudoreplicated peaks) |
| ENCSR029SIG | Histone ChIP-seq | H3K27ac | pancreas | F / 16y | Bernstein | 2020-09-10 | ENCFF770HCQ (pseudoreplicated peaks) |
| ENCSR245GEV | Histone ChIP-seq | H3K27ac | pancreas | F / 61y | Bernstein | 2020-09-10 | ENCFF714JDQ (pseudoreplicated peaks) |
| ENCSR137ZID | Histone ChIP-seq | H3K27ac | pancreas | F / 41y | Bernstein | 2020-09-10 | ENCFF498SSN (pseudoreplicated peaks) |
| ENCSR432DPY | Histone ChIP-seq | H3K27ac | body of pancreas | F / 51y | Bernstein | 2019-02-11 | ENCFF654QRM (pseudoreplicated peaks) |
| ENCSR113COJ | TF ChIP-seq | CTCF | pancreas | F / 59y | Bernstein | 2021-04-13 | ENCFF092IAE (IDR thresholded peaks) |
| ENCSR852BLA | TF ChIP-seq | CTCF | pancreas | F / 16y | Bernstein | 2021-07-23 | ENCFF263JRA (IDR thresholded peaks) |
| ENCSR253ALG | TF ChIP-seq | CTCF | pancreas | F / 61y | Bernstein | 2021-04-13 | ENCFF797NOY (IDR thresholded peaks) |
| ENCSR774PGN | TF ChIP-seq | CTCF | pancreas | F / 41y | Bernstein | 2021-04-13 | ENCFF682RNL (IDR thresholded peaks) |
| ENCSR585KBH | TF ChIP-seq | CTCF | body of pancreas | F / 51y | Bernstein | 2019-09-11 | ENCFF511EXS (IDR thresholded peaks) |
| ENCSR251POP | ATAC-seq | -- | pancreas | F / 61y | Snyder | 2020-08-17 | ENCFF034MTS (signal p-value) |

##### Peak processing

Peaks overlapping the ENCODE DAC exclusion list for GRCh38 (ENCFF356LFX, annotation ENCSR636HFF)
were removed with bedtools intersect -v (Quinlan and Hall, 2010). The filtered H3K27ac peaks of the
five donors were concatenated, sorted and merged with bedtools merge into a union catalog that
records the number of supporting donors and the maximum signalValue of each region. For each
donor, H3K27ac peaks overlapping a CTCF peak of the same donor were counted with bedtools
intersect -u.

##### Visualization

The region chr10:112,988,590-113,008,590 (GRCh38) around rs7903146 was plotted with Gviz
(Hahne and Ivanek, 2016), rtracklayer and GenomicRanges (Lawrence et al., 2013), showing the
ATAC-seq signal, the H3K27ac union, the CTCF peaks of the 61-year-old donor and the variant.

##### Data availability and acknowledgments

All data are available from the ENCODE portal under the accessions in Table 1. We cite the
ENCODE integrative analysis (ENCODE Project Consortium, 2012), the ENCODE portal (Luo et al.,
2020; Kagda et al., 2025) and the ENCODE uniform analysis pipelines (Hitz et al., 2023), and we
thank the ENCODE Consortium and the Bernstein (Broad Institute) and Snyder (Stanford University)
laboratories, which produced these data. Derived files, scripts and the provenance log are
available at [repository URL].

---

And the BibTeX for the citations:

```bibtex
@article{encode2012,
  title   = {An integrated encyclopedia of {DNA} elements in the human genome},
  author  = {{ENCODE Project Consortium}},
  journal = {Nature},
  volume  = {489},
  number  = {7414},
  pages   = {57--74},
  year    = {2012},
  doi     = {10.1038/nature11247}
}

@article{luo2020,
  title   = {New developments on the Encyclopedia of {DNA} Elements ({ENCODE}) data portal},
  author  = {Luo, Yunhai and Hitz, Benjamin C. and Gabdank, Idan and others},
  journal = {Nucleic Acids Research},
  volume  = {48},
  number  = {D1},
  pages   = {D882--D889},
  year    = {2020},
  doi     = {10.1093/nar/gkz1062}
}

@article{kagda2025,
  title   = {Data navigation on the {ENCODE} portal},
  author  = {Kagda, Meenakshi S. and Lam, Bonita and Litton, Casey and others},
  journal = {Nature Communications},
  volume  = {16},
  pages   = {9592},
  year    = {2025},
  doi     = {10.1038/s41467-025-64343-9}
}

@article{hitz2023,
  title   = {The {ENCODE} Uniform Analysis Pipelines},
  author  = {Hitz, Benjamin C. and others},
  journal = {bioRxiv},
  year    = {2023},
  doi     = {10.1101/2023.04.04.535623}
}

@article{quinlan2010,
  title   = {{BEDTools}: a flexible suite of utilities for comparing genomic features},
  author  = {Quinlan, Aaron R. and Hall, Ira M.},
  journal = {Bioinformatics},
  volume  = {26},
  number  = {6},
  pages   = {841--842},
  year    = {2010},
  doi     = {10.1093/bioinformatics/btq033}
}

@article{hahne2016,
  title   = {Visualizing genomic data using {Gviz} and {Bioconductor}},
  author  = {Hahne, Florian and Ivanek, Robert},
  journal = {Methods in Molecular Biology},
  volume  = {1418},
  pages   = {335--351},
  year    = {2016},
  doi     = {10.1007/978-1-4939-3578-9_16}
}

@article{lawrence2013,
  title   = {Software for computing and annotating genomic ranges},
  author  = {Lawrence, Michael and Huber, Wolfgang and Pag\`{e}s, Herv\'{e} and others},
  journal = {PLoS Computational Biology},
  volume  = {9},
  number  = {8},
  pages   = {e1003118},
  year    = {2013},
  doi     = {10.1371/journal.pcbi.1003118}
}
```

---

## By the Numbers

| Metric | Count |
|--------|-------|
| MCP Tools | 20 (live ENCODE REST API + local tracker) |
| Skills | 47 |
| Nextflow Pipelines | 7 (Docker + SLURM + GCP + AWS) |
| External Database Integrations | 13 beyond ENCODE (GTEx, ClinVar, CellxGene, GWAS Catalog, JASPAR, Ensembl, GEO, gnomAD, UCSC, PubMed, bioRxiv, ClinicalTrials.gov, Open Targets) |
| Literature References | About 240 papers with DOIs (and PMIDs where indexed) |
| Validation Scripts | 4 (histone and accessibility peaks, Hi-C loops, methylation) |
| Reference Documents | 88 (including the 1,442-line chromatin biology catalog) |
| Skill Content | 40,000+ lines of expert genomics knowledge |
| QC Thresholds | Per-assay, literature-backed (7 assay types) |
| Citation Formats | 3 (BibTeX, RIS, JSON) |

---

## Architecture

```
ENCODE Toolkit
  |
  +-- 20 MCP Tools (live ENCODE REST API + local tracker)
  |     |-- Search: search_experiments, search_files, get_facets, get_metadata
  |     |-- Download: download_files, batch_download, list_files, get_file_info
  |     |-- Track: track_experiment, list_tracked, compare_experiments
  |     |-- Cite: get_citations, link_reference, get_references
  |     |-- Provenance: log_derived_file, get_provenance
  |     +-- Admin: get_experiment, manage_credentials, export_data,
  |               summarize_collection
  |
  +-- 47 Skills (expert genomics workflows)
  |     |-- Core (5): setup, search, download, track, cross-reference
  |     |-- Analysis (9): QC, integration, regulatory, epigenome, comparison,
  |     |                  visualization, motif, peak annotation, batch
  |     |-- Functional genomics (1): functional screen analysis
  |     |-- Aggregation (4): histone, accessibility, Hi-C, methylation
  |     |-- External DB (9): GTEx, ClinVar, CellxGene, GWAS, JASPAR,
  |     |                     Ensembl, GEO, gnomAD, UCSC
  |     |-- Workflows (10): provenance, citation, variant, pipeline guide,
  |     |                    single-cell, disease research, publication trust,
  |     |                    installer, scientific writing, liftover
  |     |-- Pipelines (7): ChIP-seq, ATAC-seq, RNA-seq, WGBS, Hi-C,
  |     |                   DNase-seq, CUT&RUN
  |     +-- Meta-Analysis (2): scRNA-seq, multi-omics integration
  |
  +-- Cross-MCP Integration
  |     PubMed, bioRxiv, ClinicalTrials.gov, Open Targets
  |     (Consensus optional, not counted among the 13)
  |
  +-- Provenance System
        Local SQLite tracking, experiment_log.json, numbered scripts,
        auto-generated methods, MD5-verified downloads
```

---

## Who This Is For

**Genomics researchers** who need ENCODE data without navigating the web portal. Search, filter, and download in natural language.

**Bioinformaticians** running analysis pipelines who need reproducible, documented workflows, with the tool and parameters of each derived file recorded in the provenance log.

**Graduate students** learning epigenomics who benefit from 47 skills encoding expert knowledge about assay-specific QC, file selection, and analysis.

**Clinical researchers** connecting regulatory variants to disease mechanisms across ENCODE, GWAS Catalog, ClinVar, and Open Targets.

**Principal investigators** writing grants and papers who need publication-ready methods sections, BibTeX citations, and data availability statements generated from tracked provenance.

---

## What Static Documentation Wrappers Cannot Do

| Capability | ENCODE Toolkit | Documentation wrappers |
|-----------|---------------------|----------------------|
| Live API queries | Real-time results from ENCODE REST API | Static text about how to query |
| File download with MD5 | Verified downloads in one command | Instructions to use curl |
| Data provenance | Every derived file you log is recorded with its sources, tool and parameters | User must track manually |
| Methods generation | Auto-generated from provenance log | User must write by hand |
| Pipeline execution | Nextflow DSL2 with Docker + cloud | Pipeline descriptions only |
| Cross-database | 20 ENCODE tools; 13 more databases via skills and companion MCP servers | Lists database names |
| Quality assessment | Per-assay thresholds with citations | Generic "check quality" |
| Citation management | BibTeX/RIS export from tracked data | Lists papers to cite |
| Experiment comparison | Structured compatibility analysis | No comparison capability |
| Publication trust | Retraction and contradiction checks | No trust assessment |

---

*Built by [Dr. Alex M. Mawla, PhD](https://github.com/ammawla)*

*47 skills for genomics research. 20 live tools. 7 pipelines. About 240 literature references.*
*The research infrastructure that ENCODE data deserves.*
