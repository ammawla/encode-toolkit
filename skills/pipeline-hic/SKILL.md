---
name: pipeline-hic
description: "Run the ENCODE Toolkit Hi-C pipeline, an independent Nextflow workflow that follows ENCODE standards, from FASTQ to contact matrices and loop calls. Child of pipeline-guide. Provides Nextflow execution with Docker and cloud deployment. Use when processing Hi-C data, generating contact matrices, or calling loops. Trigger on: Hi-C pipeline, chromatin conformation, contact matrix, loop calling, Juicer, HiCCUPS, 3D genome."
---

# ENCODE Toolkit Hi-C Pipeline: FASTQ to Contact Matrices and Loops

## When to Use

- User wants to run a Hi-C processing pipeline from FASTQ to contact matrices and loop calls
- User asks about "Hi-C pipeline", "contact matrix", "loop calling", "Juicer", or "HiCCUPS"
- User needs to process Hi-C data for 3D genome structure analysis
- Example queries: "process my Hi-C FASTQs", "generate contact matrices from Hi-C", "call chromatin loops with HiCCUPS"

Run the ENCODE Toolkit Hi-C pipeline, an independent Nextflow workflow that
follows ENCODE standards, for chromatin conformation capture data,
producing multi-resolution contact matrices and loop calls.

## Pipeline Overview

```
FASTQ -> FastQC (raw reads)
      -> bwa mem -SP5M (both mates in one call) -> {sample}.paired.bam
         -> pairtools parse -> sort -> dedup -> select UU
              |
              +-> Juicer pre -> .hic -> HiCCUPS -> loops (BEDPE)
              |
              +-> cooler cload + zoomify -> .mcool
```

### Not run by this workflow

Adapter trimming, TAD calling, A/B compartment calling, and every cooltools
analysis are outside this workflow. They are documented as manual, optional
steps only: trimming in `references/01-qc-trimming.md`, distance decay and
compartments in `references/04-matrix-generation.md`. cooltools and bedtools
are not installed in the container image, so those manual commands need the
conda environment (`environments/hic-env.yml` in the `bioinformatics-installer`
skill) or a separate install.

### ENCODE Repository

- **GitHub**: `ENCODE-DCC/hic-pipeline`
- **Container**: built from `scripts/Dockerfile` in this skill (`docker build -t encode-toolkit/pipeline-hic:1.0.0 scripts/`); override with `--container`. The image is pinned to `linux/amd64`; on an arm64 host it runs under emulation.
- **WDL**: Available for Cromwell execution
- **This skill**: an independent Nextflow DSL2 workflow, not a port of it; it uses pairtools and cooler, which the ENCODE pipeline does not (see `references/literature.md`)

## Core Tools and Versions

Versions are those installed by `scripts/Dockerfile`, which is what the
workflow runs.

| Tool | Version | Purpose | Citation |
|------|---------|---------|----------|
| BWA-MEM | 0.7.18 | Alignment (both mates, `-SP5M`) | Li & Durbin 2009 |
| pairtools | 1.1.2 | Pair classification, dedup | Open2C |
| Juicer tools | 2.20.00 | .hic generation, HiCCUPS | Durand et al. 2016 |
| cooler | 0.9.3 | .cool/.mcool generation | Abdennur & Mirny 2020 |
| samtools | 1.19 | BAM operations | Li et al. 2009 |
| FastQC | 0.12.1 | Read quality | Andrews (Babraham) |
| MultiQC | 1.21 | FastQC report (1.21 has no pairtools module) | Ewels et al. 2016 |

The conda alternative (`hic-env.yml`) ships no juicer_tools jar, only a JRE, so
`.hic` generation and HiCCUPS are unavailable on that route; conversely it
provides cooltools and bedtools, which the container image does not.

## Key Literature

1. **Rao et al. 2014** - "A 3D Map of the Human Genome at Kilobase Resolution
   Reveals Principles of Chromatin Looping" (Cell, ~5,000 citations)
   DOI: 10.1016/j.cell.2014.11.021

2. **Lieberman-Aiden et al. 2009** - "Comprehensive Mapping of Long-Range
   Interactions Reveals Folding Principles of the Human Genome" (Science, ~6,000 citations)
   DOI: 10.1126/science.1181369

3. **Durand et al. 2016** - "Juicer Provides a One-Click System for Analyzing
   Loop-Resolution Hi-C Experiments" (Cell Systems, ~2,000 citations)
   DOI: 10.1016/j.cels.2016.07.002

4. **Abdennur & Mirny 2020** - "Cooler: scalable storage for Hi-C data and
   other genomically labeled arrays" (Bioinformatics)
   DOI: 10.1093/bioinformatics/btz540

5. **Amemiya et al. 2019** - "The ENCODE Blacklist" (Scientific Reports, ~1,372 citations;
   not applied by this workflow)
   DOI: 10.1038/s41598-019-45839-z

## Execution

### Quick Start (Local)

```bash
nextflow run scripts/main.nf \
    -profile local \
    --reads '/data/fastq/*_R{1,2}.fastq.gz' \
    --bwa_index '/ref/bwa_index/GRCh38.fa' \
    --chrom_sizes '/ref/hg38.chrom.sizes' \
    --outdir results/ \
    -resume
```

### SLURM HPC

```bash
nextflow run scripts/main.nf \
    -profile slurm \
    --container /path/to/pipeline-hic.sif \
    --reads '/data/fastq/*_R{1,2}.fastq.gz' \
    --bwa_index '/ref/bwa_index/GRCh38.fa' \
    --chrom_sizes '/ref/hg38.chrom.sizes' \
    --outdir results/ \
    -resume
```

### Cloud (GCP / AWS)

```bash
# Google Cloud Batch
nextflow run scripts/main.nf -profile gcp \
    --container us-docker.pkg.dev/<project>/<repo>/pipeline-hic:1.0.0 \
    --gcp_project <project> \
    --gcp_workdir gs://<bucket>/work \
    --reads 'gs://<bucket>/fastq/*_R{1,2}.fastq.gz' \
    --bwa_index gs://<bucket>/ref/GRCh38.fa \
    --chrom_sizes gs://<bucket>/ref/hg38.chrom.sizes \
    --outdir gs://<bucket>/results

# AWS Batch
nextflow run scripts/main.nf -profile aws \
    --container <account>.dkr.ecr.<region>.amazonaws.com/pipeline-hic:1.0.0 \
    --aws_queue <job-queue> \
    --aws_workdir s3://<bucket>/work \
    --reads 's3://<bucket>/fastq/*_R{1,2}.fastq.gz' \
    --bwa_index s3://<bucket>/ref/GRCh38.fa \
    --chrom_sizes s3://<bucket>/ref/hg38.chrom.sizes \
    --outdir s3://<bucket>/results
```

`--outdir` only sets where results are published; Google Batch and AWS Batch
stage every task through the work directory, and the workflow stops with an
error if it or the project/queue is missing.

## Resource Requirements

| Step | CPUs | RAM | Time (2B contacts) |
|------|------|-----|---------------------|
| BWA alignment | 8 | 16 GB | 4-6 hours |
| pairtools parse + sort | 4 | 16 GB | 2-3 hours |
| pairtools dedup | 4 | 16 GB | 1-2 hours |
| Juicer pre + hic | 4 | 64 GB | 2-4 hours |
| HiCCUPS | 4 | 16 GB | 1-2 hours |
| **Total** | **8** | **64 GB** | **8-16 hours** |

The RAM column is each step's first-attempt request. Every process asks for that
much memory per attempt, so a task killed for exceeding it is retried with more
(at most two retries, capped by `--max_memory`). The two Java steps (Juicer pre
and HiCCUPS) give the heap 85% of the request and kill the JVM when the heap
runs out, so they are retried the same way with a larger heap. Failures with
any other exit status stop the run.

## Pipeline Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--reads` | required | Glob pattern to paired FASTQ files |
| `--bwa_index` | required | BWA index prefix: the genome FASTA path whose `.amb .ann .bwt .pac .sa` files sit beside it (every file starting with this prefix is staged) |
| `--chrom_sizes` | required | Chromosome sizes file |
| `--outdir` | `./results` | Output directory |
| `--resolutions` | `1000,5000,10000,25000,50000,100000,250000,500000,1000000` | Matrix resolutions for `juicer_tools pre` and `cooler zoomify`: a comma-separated list of positive integers. The smallest value is the cooler base bin, and every other value must be a multiple of it; the workflow stops with an error otherwise |
| `--hiccups_resolutions` | `5000,10000,25000` | Resolutions HiCCUPS calls loops at. Only 5000, 10000 and 25000 are accepted, and each must also be listed in `--resolutions`; the workflow stops with an error otherwise. Peak width (`-p`), window width (`-i`), merge radius (`-d`) and FDR (`-f`) follow Juicer's published per-resolution defaults, one value per resolution |
| `--min_mapq` | `30` | Minimum MAPQ passed to `pairtools parse` |
| `--hiccups_gpu` | `false` | Run HiCCUPS without `--cpu`, in its GPU mode. The shipped image has no CUDA runtime, so this needs a CUDA-enabled image you build and pass with `--container`, plus GPU passthrough you add to the config (`--gpus all` in `docker.runOptions`, or `singularity.runOptions = '--nv'`); with the shipped image HiCCUPS stops with exit code 26 ("GPU/CUDA Installation Not Detected"). By default the CPU mode is used, which only searches within 8 Mb of the diagonal |
| `--assembly` | `hg38` | Assembly name recorded in the `.mcool` metadata (`cooler cload --assembly`). The `.hic` file is built from the chrom.sizes file only |

### Infrastructure parameters (`nextflow.config`)

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--container` | `encode-toolkit/pipeline-hic:1.0.0` | Image built from `scripts/Dockerfile`. Pass a registry image for `gcp`/`aws`, or a `.sif` file for `slurm` |
| `--max_cpus`, `--max_memory`, `--max_time` | `16`, `128.GB`, `48.h` | Upper bounds applied to every process |
| `--slurm_queue`, `--slurm_account` | `normal`, none | SLURM partition and account |
| `--gcp_project`, `--gcp_workdir` | none (both required for `-profile gcp`) | Google Cloud project and `gs://` work directory |
| `--gcp_location`, `--gcp_disk` | `us-central1`, `200.GB` | Google Batch region and per-task disk |
| `--aws_queue`, `--aws_workdir` | none (both required for `-profile aws`) | AWS Batch job queue and `s3://` work directory |
| `--aws_region`, `--aws_cli_path` | `us-east-1`, `/home/ec2-user/miniconda/bin/aws` | AWS region, and the AWS CLI path inside the Batch AMI |

## Output Files

```
results/
  fastqc/
    *_fastqc.html                 # Raw read quality
    *_fastqc.zip
  alignment/
    {sample}.paired.bam           # Both mates from one bwa mem -SP5M call
  pairs/
    {sample}.parse_stats.txt      # pairtools parse stats (pair-type breakdown)
    {sample}.dedup.pairs.gz       # Classified, sorted, deduplicated pairs
    {sample}.dedup_stats.txt      # pairtools dedup stats (duplication, complexity)
  matrices/
    {sample}.hic                  # Juicer .hic file (primary output)
    {sample}.mcool                # Cooler multi-resolution matrix
  loops/
    {sample}.hiccups_loops.bedpe  # HiCCUPS merged_loops.bedpe, renamed (empty if no loops)
  qc/
    {sample}.contact_stats.txt    # pairtools stats on the selected UU pairs
  multiqc/
    multiqc_report.html           # FastQC only: MultiQC 1.21 has no pairtools module
  pipeline_info/
    timeline.html
    report.html
    trace.txt
```

The UU-selected pairs file is intermediate and is not published;
`qc/{sample}.contact_stats.txt` holds the `pairtools stats` output for it.

### .hic File Format

The .hic format (Juicer) stores multi-resolution contact matrices with
normalization vectors. Can be visualized in Juicebox and loaded by
`hic-straw` in Python/R.

### .mcool File Format

The .mcool format (cooler) is an HDF5-based multi-resolution contact matrix.
Widely supported by `cooler`, `cooltools`, `HiGlass`, and `FAN-C`.

## QC Thresholds

This is the only QC threshold table for this skill; the reference files point
back to it.

| Metric | Pass | Warning | Fail | Computed from |
|--------|------|---------|------|---------------|
| Valid (UU) pair fraction | >40% | 25-40% | <25% | `pairs/{sample}.parse_stats.txt` |
| Cis contacts (>20kb) | >40% | 25-40% | <25% | `qc/{sample}.contact_stats.txt` |
| Cis/trans ratio | >1.5 | 1.0-1.5 | <1.0 | `qc/{sample}.contact_stats.txt` |
| Library complexity (unique/total) | >0.7 | 0.5-0.7 | <0.5 | `pairs/{sample}.dedup_stats.txt` |

`qc/{sample}.contact_stats.txt` is computed after UU selection, so its pair-type
breakdown is 100% UU by construction. Read pair types from
`pairs/{sample}.parse_stats.txt` instead.

### Resolution vs Depth Requirements

| Resolution | Minimum Contacts Needed | Typical Depth |
|------------|------------------------|---------------|
| 1 kb | >2 billion | Very deep |
| 5 kb | >500 million | Deep |
| 10 kb | >200 million | Standard |
| 25 kb | >50 million | Moderate |
| 100 kb | >10 million | Low |

## Pair Classification

pairtools assigns each read pair a two-letter code (one letter per side:
U unique, R rescued, M multi, N null/unmapped, W walk, D duplicate, X corrupt):

| Category | Description | Use |
|----------|-------------|-----|
| UU | Both sides uniquely mapped | Valid contact -- the only type this workflow keeps |
| UR / RU | One unique, one rescued | Valid but not selected here |
| NU | One unique, one unmapped | Not used |
| NM | One unmapped, one multi-mapped | Not used |
| MM | Both multi-mapped | Not used |
| WW | Complex walk (multiple ligation events), masked by `--walks-policy mask` | Not used |
| DD | Duplicate | Removed by `pairtools dedup` |
| XX | Corrupt record | Not used |

This workflow selects UU only
(`pairtools select '(pair_type == "UU")'`) before matrix generation.

## Critical Pitfalls

### Restriction Enzyme Choice
The restriction enzyme determines fragment size and resolution:
- **MboI/DpnII** (GATC): 4-cutter, ~256 bp average fragment -- higher resolution
- **HindIII** (AAGCTT): 6-cutter, ~4 kb average fragment -- lower resolution
- **Arima** (proprietary): Two enzymes, ~160 bp average -- highest resolution
- **intact Hi-C** (most current ENCODE Hi-C) cuts with micrococcal nuclease or DNase I
  rather than a restriction enzyme; ENCODE's in situ Hi-C is mostly MboI, some HindIII
- Always verify which enzyme was used before interpreting resolution (the library's
  fragmentation method on its encodeproject.org page)
- The workflow itself is enzyme-agnostic: pairtools works at read-pair level and the `.hic`
  file is built without a restriction-site file, so there is no enzyme parameter to set

### Normalization Method
Different normalization methods yield different results:
- **KR** (Knight-Ruiz): built by `juicer_tools pre -k KR,VC,VC_SQRT` and used by HiCCUPS (`-k KR`)
- **ICE** (Imakaev et al.): applied to the .mcool by `cooler zoomify --balance`
- **VC** (Vanilla Coverage): simple coverage normalization, also built into the .hic
- Always document which normalization a downstream analysis read.

### Resolution Depends on Depth
Do not call features at resolutions unsupported by sequencing depth:
- Calling 1 kb loops from 100M contacts will produce noise
- Estimate the achievable resolution from the valid (UU) pair count with the table above;
  the workflow computes no map-resolution metric (Juicer's `calculate_map_resolution.sh`
  is not run)
- HiCCUPS runs at the resolutions in `--hiccups_resolutions` (default 5 kb, 10 kb
  and 25 kb); each of them must also be listed in `--resolutions`, because HiCCUPS
  reads them out of the `.hic` file

### Ligation Artifacts
Monitor the pair-type breakdown in `pairs/{sample}.parse_stats.txt`:
- WW pairs are complex walks (more than one ligation in a read); `--walks-policy mask`
  masks them so they never reach the contact matrix
- A large unmapped/multi-mapped fraction points at poor library or the wrong genome
- The workflow produces no re-ligation distance plot; derive one manually from the
  published pairs file if needed

## Provenance Integration

After pipeline completion, log all outputs:

```python
encode_log_derived_file(
    file_path="/results/matrices/ENCSR742SAT.hic",
    source_accessions=["ENCSR742SAT", "ENCFF931LZN", "ENCFF377VFH"],
    description="Hi-C contact matrix from the ENCODE Toolkit Hi-C pipeline",
    file_type="hic",
    tool_used="BWA 0.7.18 + pairtools 1.1.2 + Juicer 2.20.00",
    parameters="--min_mapq 30, UU pairs only, KR/VC/VC_SQRT normalization, resolutions 1kb-1Mb"
)
```

## Reference Files

Detailed step-by-step documentation is provided in the `references/` directory:

1. `01-qc-trimming.md` -- Read QC (trimming is a manual option, not run here)
2. `02-alignment.md` -- BWA `-SP5M` alignment of both mates in one call
3. `03-pair-processing.md` -- pairtools parse, sort, dedup, and select
4. `04-matrix-generation.md` -- Juicer .hic and cooler .mcool generation; manual cooltools analyses
5. `05-loop-calling.md` -- HiCCUPS loop detection and QC

## Walkthrough: Processing ENCODE Hi-C from FASTQ to Contact Maps and Loops

**Goal**: Process raw Hi-C FASTQ files through this workflow to generate contact matrices and chromatin loop calls.
**Context**: Hi-C captures 3D chromatin organization. The pipeline uses BWA for chimeric read alignment, pairtools for pair processing, and Juicer/HiCCUPS for loop calling.

### Step 1: Find Hi-C experiment

ENCODE files Hi-C under several assay titles: "intact Hi-C" (366 released
experiments, the bulk of the current data), "in situ Hi-C" (129), "dilution Hi-C",
"Hi-C" and "capture Hi-C" (a handful each). This workflow needs paired-end reads,
and most "intact Hi-C" experiments, every tissue one among them, have single-ended
FASTQs, so check `run_type` on the file's portal page first. This walkthrough uses
an in situ Hi-C experiment with one read pair:

```
encode_get_experiment(accession="ENCSR742SAT")
```

Expected output (fields abridged):
```json
{
  "accession": "ENCSR742SAT",
  "assay_title": "in situ Hi-C",
  "biosample_summary": "Homo sapiens GM12878",
  "bio_replicate_count": 1,
  "assembly": ["GRCh38", "hg19"],
  "status": "released"
}
```

### Step 2: List FASTQ files

```
encode_list_files(experiment_accession="ENCSR742SAT", file_format="fastq")
```

Expected output (file fields abridged):
```json
{
  "files": [
    {"accession": "ENCFF377VFH", "file_format": "fastq", "output_type": "reads", "biological_replicates": [1], "file_size_human": "5.9 GB", "status": "released"},
    {"accession": "ENCFF931LZN", "file_format": "fastq", "output_type": "reads", "biological_replicates": [1], "file_size_human": "5.8 GB", "status": "released"}
  ],
  "total": 2,
  "has_more": false,
  "next_offset": null
}
```

**Interpretation**: Hi-C paired-end reads represent chimeric ligation junctions. Each read pair captures a 3D contact.
This library was cut with MboI and sequenced 101 bp paired-end.

### Step 3: Name the files so a read-pair glob can find them

ENCODE FASTQs are named by accession, so the two mates of a pair share no
prefix, and the workflow matches file pairs with a `{1,2}` glob. Which mate a
file is comes from its page on encodeproject.org (`paired_end` 1 or 2, and
`paired_with` naming the other accession), not from any tool here. Link the
files into the shape the glob expects:

```bash
mkdir -p fastq
ln -s "$PWD/ENCFF931LZN.fastq.gz" fastq/ENCSR742SAT_R1.fastq.gz   # paired_end 1
ln -s "$PWD/ENCFF377VFH.fastq.gz" fastq/ENCSR742SAT_R2.fastq.gz   # paired_end 2
```

Every file pair the glob matches is processed as its own sample. When a replicate
was sequenced on several lanes (several R1/R2 pairs), concatenate the R1 files and
the R2 files in the same order (`cat` works on gzip files) before linking, or they
are processed as separate samples.

### Step 4: Run the Hi-C pipeline

```bash
nextflow run scripts/main.nf \
  -profile local \
  --reads 'fastq/*_R{1,2}.fastq.gz' \
  --bwa_index '/ref/bwa_index/GRCh38.fa' \
  --chrom_sizes '/ref/hg38.chrom.sizes' \
  --outdir results/ \
  -resume
```

The sample name is the part of the file name before `_R1`/`_R2` (here
`ENCSR742SAT`), and every output is named after it, for example
`matrices/ENCSR742SAT.hic`.

Key pipeline steps:
1. FastQC on the raw reads
2. BWA-MEM `-SP5M` alignment of both mates in one call (chimeric read handling)
3. pairtools parse + sort (classify pairs, MAPQ 30, mask walks)
4. pairtools dedup (remove PCR duplicates), then select UU pairs
5. Contact matrix generation (`.hic` via Juicer, `.mcool` via cooler)
6. Loop calling (HiCCUPS at the `--hiccups_resolutions`, by default 5 kb, 10 kb
   and 25 kb, merged into one BEDPE)

### Step 5: Validate output quality

Use the QC threshold table above with `pairs/{sample}.parse_stats.txt`,
`pairs/{sample}.dedup_stats.txt` and `qc/{sample}.contact_stats.txt`.

### Step 6: Identify significant loops

The workflow's calls are in `loops/{sample}.hiccups_loops.bedpe`. To compare them
with ENCODE's own loop calls for the same experiment:
```
encode_list_files(experiment_accession="ENCSR742SAT", file_format="bedpe", output_type="loops", assembly="GRCh38")
```

This returns two GRCh38 loop files, ENCFF560LOS (the preferred default) and
ENCFF573WFI.

### Integration with downstream skills
- Loop calls (BEDPE) feed into -> **hic-aggregation** for cross-tissue loop catalog
- Loop anchors feed into -> **peak-annotation** for enhancer-promoter assignment
- Contact data integrates with -> **visualization-workflow** for 3D genome display
- Pipeline provenance logged by -> **data-provenance**

## Code Examples

### 1. Find Hi-C data for 3D genome analysis

```
encode_search_experiments(
  assay_title="intact Hi-C",
  organ="heart"
)
```

ENCODE's heart Hi-C is all "intact Hi-C"; the plain assay title "Hi-C" matches only
the six experiments filed under that exact title, none of them heart.

Expected output (one result shown, fields abridged):
```json
{
  "results": [
    {
      "accession": "ENCSR967VFA",
      "assay_title": "intact Hi-C",
      "biosample_summary": "Homo sapiens heart left ventricle tissue male adult (43 years)",
      "status": "released"
    }
  ],
  "total": 32,
  "limit": 25,
  "offset": 0,
  "has_more": true,
  "next_offset": 25
}
```

### 2. Get experiment details for pipeline configuration

```
encode_get_experiment(accession="ENCSR967VFA")
```

Expected output (fields abridged):
```json
{
  "accession": "ENCSR967VFA",
  "assay_title": "intact Hi-C",
  "bio_replicate_count": 1,
  "biosample_summary": "Homo sapiens heart left ventricle tissue male adult (43 years)",
  "assembly": ["GRCh38"],
  "audit_error_count": 0,
  "audit_warning_count": 0
}
```

Its two FASTQs (one per technical replicate) are single-ended reads, so they do not
fit this workflow's `{1,2}` read-pair glob; ENCODE's processed `.hic`, loop and
contact-domain files for it can be used directly instead.

## Integration

| This skill produces... | Feed into... | Purpose |
|---|---|---|
| Chromatin loops (BEDPE) | **hic-aggregation** | Cross-tissue loop catalog |
| Loop anchors (BED) | **peak-annotation** | Assign genes to loop-connected enhancers |
| Contact matrices (.hic / .mcool) | **visualization-workflow** | 3D genome visualization |
| Loop-disrupting coordinates | **variant-annotation** | Identify variants breaking chromatin contacts |
| QC metrics | **quality-assessment** | Validate Hi-C library quality |
| Pipeline parameters | **data-provenance** | Record BWA/pairtools/Juicer versions |
| Loop anchor regions | **motif-analysis** | Discover CTCF motifs at loop anchors |

## Related Skills

- `pipeline-guide` -- Parent skill with compute resource assessment and cloud setup
- `hic-aggregation` -- Aggregate Hi-C loops across samples/tissues
- `quality-assessment` -- Evaluate pipeline output quality metrics
- `data-provenance` -- Track all pipeline inputs, outputs, and parameters
- `download-encode` -- Download ENCODE Hi-C FASTQ files for pipeline input
- `publication-trust` -- Verify literature claims backing analytical decisions

## Presenting Results

When reporting Hi-C pipeline results:

- **Valid pair count**: Report the UU pair count and its fraction of all parsed pairs from `pairs/{sample}.parse_stats.txt`. UU is the only pair type this workflow carries forward
- **Cis/trans ratio**: Report the cis/trans contact ratio (>1.5 pass) and long-range cis fraction (>20kb, >40% expected) from `qc/{sample}.contact_stats.txt`. These are the primary Hi-C quality indicators
- **Contact matrix resolution**: Report the achievable resolution based on sequencing depth (e.g., "500M valid pairs supports 5kb resolution") and list the `--resolutions` actually generated
- **Loop counts**: Report the number of loops in `loops/{sample}.hiccups_loops.bedpe` (the file starts with two `#` lines, the `#chr1 ...` column header and `# juicer_tools version 2.20.00`, so count the other lines: `grep -vc '^#'`; an empty file means no loop passed the FDR). HiCCUPS searches the resolutions in `--hiccups_resolutions` (default 5 kb, 10 kb and 25 kb) and merges them into that single file; per-resolution files stay in the Nextflow work directory
- **Matrix paths**: Provide paths to the .hic file (Juicebox-compatible) and .mcool file (cooler/HiGlass-compatible)
- **Key QC metrics**: Present library complexity (unique/total >0.7, from `pairs/{sample}.dedup_stats.txt`) and the pair-type breakdown from `pairs/{sample}.parse_stats.txt` in a summary table
- **Normalization**: Note that `.hic` carries KR, VC and VC_SQRT vectors (HiCCUPS uses KR) and the `.mcool` is ICE-balanced by `cooler zoomify --balance`
- **Not produced here**: TAD calls, A/B compartments and cooltools outputs are not generated by this workflow; say so rather than implying they are missing
- **Next steps**: Suggest `hic-aggregation` for cross-sample loop catalogs, or `visualization-workflow` for Juicebox/HiGlass session setup

## For the request: "$ARGUMENTS"
