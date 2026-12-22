# Hi-C Pipeline -- FASTQ to Contact Matrices and Loop Calls

> **Category:** Pipeline Execution | **Tools Used:** `encode_search_experiments`, `encode_search_files`, `encode_download_files`, `encode_track_experiment`, `encode_log_derived_file`

## What This Skill Does

Runs the ENCODE Toolkit Hi-C pipeline, an independent Nextflow workflow that follows ENCODE standards, end-to-end: BWA alignment of both mates in one `bwa mem -SP5M` call, pairtools pair classification and deduplication, Juicer .hic matrix generation, cooler .mcool output, and HiCCUPS loop calling at multiple resolutions. Executes via Nextflow DSL2 with Docker, SLURM, GCP, and AWS profiles.

## Example Session

### Scientist's Request

> "Find ENCODE Hi-C data for human pancreas and run the full pipeline with loop calling."

### Step 1: Locate and Download ENCODE Hi-C Data

Most current ENCODE Hi-C is filed as "intact Hi-C"; older experiments are "in situ Hi-C", and a few are "dilution Hi-C", "Hi-C" or "capture Hi-C". Search both main titles:

```
encode_search_experiments(
    assay_title="intact Hi-C", organ="pancreas",
    organism="Homo sapiens", status="released", limit=25)
encode_search_experiments(
    assay_title="in situ Hi-C", organ="pancreas",
    organism="Homo sapiens", status="released", limit=25)
```

The first search finds five intact Hi-C experiments (four pancreas tissues and the Panc1 cell line). Their FASTQs are single-ended reads, so they do not fit this workflow's paired-end `{1,2}` glob. The second finds ENCSR440CTR, in situ Hi-C on Panc1 (HindIII, two biological replicates, 100 bp paired-end reads), which does. Download its FASTQs (FASTQs carry no assembly, so do not filter them by one):
```
encode_search_files(
    assay_title="in situ Hi-C", organ="pancreas",
    file_format="fastq", limit=50)
encode_download_files(
    file_accessions=["ENCFF817XOP", "ENCFF876LKL", "ENCFF896AJW", "ENCFF012YJD"],
    download_dir="/data/hic_pancreas", organize_by="experiment")
encode_track_experiment(accession="ENCSR440CTR")
```

### Step 2: Run the Pipeline

The workflow itself is enzyme-agnostic: it takes no restriction-site file and does not assign fragments, so the enzyme limits the resolution you can interpret rather than changing how pairs are classified. ENCODE's in situ Hi-C is mostly MboI (GATC, 4-cutter, ~256 bp fragments) with some HindIII (AAGCTT, 6-cutter, lower resolution); intact Hi-C uses micrococcal nuclease or DNase I instead of a restriction enzyme. The method is listed on each library's encodeproject.org page. This Panc1 library is HindIII, so the finest resolution is left out and HiCCUPS runs at 10 kb and 25 kb only.

ENCODE FASTQs are named by accession, so link each pair to `<sample>_R1` / `<sample>_R2` names first; the mate numbers (`paired_end` 1 or 2) are on each file's portal page. Every pair becomes its own sample:

```bash
cd /data/hic_pancreas && mkdir -p fastq
ln -s "$PWD/ENCSR440CTR/ENCFF817XOP.fastq.gz" fastq/Panc1_rep1_R1.fastq.gz
ln -s "$PWD/ENCSR440CTR/ENCFF876LKL.fastq.gz" fastq/Panc1_rep1_R2.fastq.gz
ln -s "$PWD/ENCSR440CTR/ENCFF896AJW.fastq.gz" fastq/Panc1_rep2_R1.fastq.gz
ln -s "$PWD/ENCSR440CTR/ENCFF012YJD.fastq.gz" fastq/Panc1_rep2_R2.fastq.gz

nextflow run skills/pipeline-hic/scripts/main.nf \
    -profile local \
    --reads '/data/hic_pancreas/fastq/*_R{1,2}.fastq.gz' \
    --bwa_index '/ref/bwa_index/GRCh38.fa' \
    --chrom_sizes '/ref/hg38.chrom.sizes' \
    --resolutions '5000,10000,25000,50000,100000,250000,500000,1000000' \
    --hiccups_resolutions '10000,25000' \
    --min_mapq 30 \
    --assembly 'hg38' \
    --outdir /results/hic_pancreas/ \
    -resume
```

### Step 3: Evaluate QC -- Pair Types, Cis/Trans Ratio and Complexity

Pair-type counts come from `pairs/<sample>.parse_stats.txt`, duplication and complexity from `pairs/<sample>.dedup_stats.txt`, and cis/trans figures from `qc/<sample>.contact_stats.txt`. The last is computed after UU selection, so its pair-type breakdown is 100% UU by construction; read pair types from the parse statistics instead. The skill's thresholds:

| Metric | Pass | Warning | Fail |
|--------|------|---------|------|
| Valid (UU) pair fraction | >40% | 25--40% | <25% |
| Cis contacts (>20kb) | >40% | 25--40% | <25% |
| Cis/trans ratio | >1.5 | 1.0--1.5 | <1.0 |
| Library complexity (unique/total) | >0.7 | 0.5--0.7 | <0.5 |

A large unmapped or multi-mapped fraction in the parse statistics points at a poor library or the wrong genome. WW pairs (walks, more than one ligation in a read) are masked by `--walks-policy mask` and never reach the matrix.

### Step 4: Contact Matrices and Multi-Resolution Output

The pipeline produces two complementary matrix formats:

- **.hic** (Juicer) -- Multi-resolution contact matrix with KR, VC, and VC_SQRT normalization vectors. Visualize in Juicebox.
- **.mcool** (cooler) -- HDF5-based multi-resolution matrix with ICE balancing. Compatible with cooltools, HiGlass, and FAN-C.

Resolution depends on sequencing depth. Do not call features at resolutions unsupported by contact count:

| Resolution | Minimum Contacts |
|------------|-----------------|
| 5 kb | ~500 million |
| 10 kb | ~200 million |
| 25 kb | ~50 million |
| 100 kb | ~10 million |

### Step 5: Loop Calling with HiCCUPS

HiCCUPS (Rao et al. 2014) detects loops as enriched pixels relative to local background at multiple resolutions. The pipeline calls loops at 5 kb, 10 kb and 25 kb by default (`--hiccups_resolutions`; only these three values are accepted, and each must also be in `--resolutions`) and merges the results into a single BEDPE per sample (this run uses 10 kb and 25 kb):

```
results/loops/Panc1_rep1.hiccups_loops.bedpe
```

HiCCUPS runs in CPU mode, which searches within 8 Mb of the diagonal. `--hiccups_gpu true` drops `--cpu`, which needs a CUDA-enabled image you build and pass with `--container` plus GPU passthrough; with the shipped image HiCCUPS stops with exit code 26.

The file starts with two `#` lines, the `#chr1 x1 x2 ...` column header and `# juicer_tools version 2.20.00`; each following row is a loop anchor pair, so count loops with `grep -vc '^#'`. The file is empty when no loop passes the FDR. A human cell line with more than a billion contacts typically gives 3,000--10,000 loops at 10 kb (see `references/05-loop-calling.md`).

### Step 6: Log Provenance
```
encode_log_derived_file(
    file_path="/results/hic_pancreas/matrices/Panc1_rep1.hic",
    source_accessions=["ENCSR440CTR", "ENCFF817XOP", "ENCFF876LKL"],
    description="Hi-C contact matrix from the ENCODE Toolkit Hi-C pipeline (HindIII library), with KR, VC and VC_SQRT normalization vectors",
    file_type="hic",
    tool_used="BWA 0.7.18 + pairtools 1.1.2 + Juicer tools 2.20.00 + cooler 0.9.3",
    parameters="MAPQ>=30, resolutions 5kb-1Mb, HiCCUPS at 10kb and 25kb, KR/VC/VC_SQRT normalization")
```

## Key Pitfalls

- **Over-reading a 6-cutter library.** The enzyme sets the fragment size and therefore the finest resolution worth interpreting; a HindIII library does not support 5 kb loop calls. Check the fragmentation method on the library's encodeproject.org page.
- **Calling loops beyond depth.** HiCCUPS at 5 kb from 100M contacts produces noise. Drop 5000 from `--hiccups_resolutions` for shallow libraries; the workflow accepts 5000, 10000 and 25000 only.
- **Mixing normalization methods.** KR (Juicer default) and ICE (cooler default) yield different values. Pick one and document it.
- **Ignoring a poor library.** A large unmapped or multi-mapped fraction in `pairs/<sample>.parse_stats.txt` points at a poor library or the wrong genome. Reprocessing will not fix a bad library.
- **Never mix assemblies.** Hi-C bin coordinates are resolution-dependent. LiftOver introduces anchor drift.

## Related Skills

- **hic-aggregation** -- Merge loop calls across donors into a union catalog.
- **pipeline-guide** -- Parent skill for compute resource assessment and cloud setup.
- **quality-assessment** -- Systematic evaluation of pipeline QC metrics.
- **regulatory-elements** -- Connect distal enhancers to promoters via loop anchors.
- **data-provenance** -- Audit trail for pipeline inputs, outputs, and parameters.

---

*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
