# UCSC Browser -- Regulatory Context and Sequence at Any Locus

> **Category:** External Databases | **API Used:** UCSC Genome Browser REST API (`api.genome.ucsc.edu`)

## What This Skill Does

Queries the UCSC Genome Browser REST API to retrieve DNA sequences, ENCODE cCRE annotations, TF binding clusters, and track data for any genomic region. No authentication required. Complements the ENCODE Portal by providing aggregated, cross-experiment regulatory annotations at a locus.

## When to Use This

- You need the DNA sequence under an ENCODE peak for motif analysis or CRISPR guide design.
- You want to know what cCREs and TF binding events ENCODE predicts at a specific locus.
- You are setting up UCSC track hubs to visualize ENCODE bigWig signal files.
- You need a shareable browser session URL for a collaborator or manuscript figure.

## Example Session

A scientist is investigating a GWAS hit at chr11:2,150,000-2,200,000 (near the insulin gene cluster) and wants to understand the regulatory landscape using ENCODE data hosted on UCSC.

### Step 1: Retrieve DNA Sequence for the Region

Get the underlying sequence to check for known TF binding motifs:

```bash
curl "https://api.genome.ucsc.edu/getData/sequence?genome=hg38;chrom=chr11;start=2150000;end=2200000"
```

The response contains a `dna` field with 50 kb of nucleotide sequence. Save as FASTA for motif scanning:

```bash
curl -s "https://api.genome.ucsc.edu/getData/sequence?genome=hg38;chrom=chr11;start=2150000;end=2200000" \
  | jq -r '">chr11:2150000-2200000\n" + .dna' > ins_locus.fa
```

### Step 2: Query ENCODE cCREs at the Locus

Check what candidate regulatory elements ENCODE has cataloged in this region:

```bash
curl "https://api.genome.ucsc.edu/getData/track?genome=hg38;track=encodeCcreCombined;chrom=chr11;start=2150000;end=2200000"
```

Each row comes back as an object with named fields (`name`, `encodeLabel`, `zScore`, ...). The response lists 35 V3 cCREs overlapping the window: 28 dELS, 3 DNase-H3K4me3, 2 pELS and 2 CTCF-only, and no PLS. A selection (coordinates are `chromStart`-`chromEnd`, 0-based):

| cCRE Accession | Class | Position | Z-Score |
|---|---|---|---|
| EH38E1515122 | dELS | chr11:2151464-2151786 | 4.66 |
| EH38E1515129 | pELS | chr11:2159052-2159204 | 2.04 |
| EH38E1515133 | DNase-H3K4me3 | chr11:2166208-2166504 | 2.99 |
| EH38E1515140 | pELS | chr11:2172030-2172264 | 2.07 |
| EH38E1515150 | CTCF-only | chr11:2186769-2187044 | 3.68 |

INS is on the minus strand with its TSS at chr11:2,161,209, and no V3 cCRE covers its promoter; the nearest element, the pELS EH38E1515129, lies just past the 3' end of the gene. The pELS EH38E1515140 sits about 200 bp upstream of the TH TSS (chr11:2,171,815). The ENCODE4 registry is a separate track, `cCREregistry`, and it does cover the INS gene:

```bash
curl "https://api.genome.ucsc.edu/getData/track?genome=hg38;track=cCREregistry;chrom=chr11;start=2159000;end=2162000"
```

It returns five V4 cCREs over INS (field `cCRE_class`): four "Proximal enhancer" elements (EH38E2939921, EH38E2939922, EH38E2939923, EH38E2939925) and one "Promoter" element, EH38E2939924 at chr11:2160701-2161027.

### Step 3: Check TF Binding Across ENCODE Biosamples

Which transcription factors bind over the INS gene and promoter?

```bash
curl "https://api.genome.ucsc.edu/getData/track?genome=hg38;track=TFrPeakClusters;chrom=chr11;start=2159000;end=2162000"
```

The window holds six TF rPeak clusters: ZFX (ubiquity `1/6`, C4-2B), ZNF316 (`1/2`, K562), KLF1 (`1/2`, HEK293), and ZNF600, GLIS2 and GLIS1 (`1/1` each, HEK293). `ubiquity` is an `n/m` string: the number of experiments with this rPeak over the number of experiments for that factor. Every cluster here comes from one experiment in a cell line, and no islet transcription factor (for example PDX1) appears in the window, so the track says little about islet-specific binding at INS. The `cCRE` field holds V4 accessions (EH38E2939922, EH38E2939923, ...) that match the `cCREregistry` track from Step 2, and the `exp` field (for example ENCSR200JYP, ZNF316 TF ChIP-seq in K562) links back to the ENCODE experiment, which `encode_get_experiment` retrieves.

### Step 4: Set Up a Track Hub for ENCODE bigWig Files

To visualize ENCODE signal tracks alongside UCSC annotations, create a track hub. First, find relevant signal files:

```
encode_search_files(
    file_format="bigWig", output_type="fold change over control",
    assay_title="Histone ChIP-seq", target="H3K27ac",
    organ="pancreas", assembly="GRCh38"
)
```

Leave out `preferred_default=True` here: for these histone experiments the preferred default bigWig is the "signal p-value" track, so that filter returns no fold-change files. Some experiments also list two fold-change files per replicate from different pipeline runs; use the one in the experiment's default analysis.

Then create `hub.txt`, `genomes.txt`, and `trackDb.txt` on a public server or cloud bucket:

```
# trackDb.txt -- one stanza per ENCODE bigWig track
track pancreas_h3k27ac_1
bigDataUrl https://www.encodeproject.org/files/ENCFF641QSU/@@download/ENCFF641QSU.bigWig
shortLabel H3K27ac Panc D1
longLabel H3K27ac pancreas donor 1 fold change over control (ENCSR612BWE)
type bigWig
visibility full
color 255,165,0

track pancreas_h3k27ac_2
bigDataUrl https://www.encodeproject.org/files/ENCFF907EJV/@@download/ENCFF907EJV.bigWig
shortLabel H3K27ac Panc D2
longLabel H3K27ac pancreas donor 2 fold change over control (ENCSR402HFW)
type bigWig
visibility full
color 255,165,0
```

Load the hub: `My Data > Track Hubs > My Hubs > paste hub URL`.

### Step 5: Create a Shareable Browser Session URL

Build a URL that positions the browser at the locus with the relevant tracks visible:

```
https://genome.ucsc.edu/cgi-bin/hgTracks?db=hg38&position=chr11:2150000-2200000&encodeCcreCombined=pack&TFrPeakClusters=dense&hubUrl=https://your-server.com/hub.txt
```

This URL opens the browser at the INS locus with cCREs in pack mode, TF clusters in dense mode, and the custom hub loaded. Share directly in a manuscript supplement or Slack -- no login required.

**Coordinate note:** UCSC REST API uses 0-based, half-open coordinates (BED format). When converting from VCF (1-based), subtract 1 from the position. A VCF variant at chr11:2,181,103 becomes `start=2181102;end=2181103`.

## Related Skills

- **regulatory-elements** -- Classify cCREs from Step 2 into enhancers, promoters, and insulators using chromatin state models.
- **variant-annotation** -- Annotate the GWAS variant with functional impact using ENCODE data and gnomAD constraint.
- **motif-analysis** -- Scan the sequence from Step 1 for TF binding motifs using JASPAR matrices.
- **ensembl-annotation** -- Run VEP on variants within the cCRE regions for regulatory consequence prediction.
- **visualization-workflow** -- Full-featured visualization setup beyond the track hub basics shown here.

---
*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
