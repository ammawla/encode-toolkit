# JASPAR Motifs -- Finding TF Binding Profiles in ENCODE Peaks

> **Category:** External Databases | **Tools Used:** `encode_search_experiments`, `encode_list_files`, JASPAR REST API

## What This Skill Does

Queries JASPAR for transcription factor binding motifs -- position frequency matrices (PFMs, as counts; position weight matrices are computed from them), sequence logos, and profile metadata -- then guides motif scanning against ENCODE peaks. JASPAR provides about 1,000 curated vertebrate TF profiles through a public REST API at `jaspar.elixir.no/api/v1/`.

## When to Use This

- You have ENCODE TF ChIP-seq peaks and want to confirm the expected motif is enriched.
- You need motif matrices (PFMs, or PWMs computed from them) for specific transcription factors to scan regulatory regions.
- You want to compare multiple JASPAR profiles for the same TF family to select the best one.

## Example Session

A pancreatic islet researcher wants to retrieve binding motifs for three islet-enriched transcription factors -- PDX1, NKX6-1, and FOXA2 -- then scan ENCODE ATAC-seq peaks for motif occurrences.

### Step 1: Retrieve Motif Profiles for Islet TFs

```python
import requests

BASE = "https://jaspar.elixir.no/api/v1/matrix/"

def get_jaspar_profiles(tf_name, collection="CORE"):
    params = {"name": tf_name, "tax_group": "vertebrates", "collection": collection}
    return requests.get(BASE, params=params).json()["results"]

for tf in ["PDX1", "NKX6-1", "FOXA2"]:
    for p in get_jaspar_profiles(tf):
        # list results carry only matrix_id, name, collection, base_id, version, sequence_logo and url;
        # class, species and the pfm are in the detail record
        detail = requests.get(p["url"], params={"format": "json"}).json()
        species = detail["species"][0]["name"] if detail["species"] else "?"
        print(f"{tf}: {p['matrix_id']} ({p['name']}, {species})  class={detail['class'][0]}  "
              f"length={len(detail['pfm']['A'])} bp")
```

| TF | JASPAR ID | Class | Motif Length |
|---|---|---|---|
| PDX1 | MA0132.2 | Homeodomain | 8 bp |
| NKX6-1 | MA0674.1 | Homeodomain | 8 bp |
| FOXA2 | MA0047.3 | Forkhead | 11 bp |

The list also returns shorter newer versions (MA0132.3, 6 bp; MA0674.2, 7 bp) and rodent profiles (MA0132.1 is mouse Pdx1); this example uses the 8 bp human profiles and pins their IDs. PDX1 (MA0132.2, consensus GTAATTAG) and NKX6-1 (MA0674.1, consensus GTAATTAA) are both homeodomain factors that share the TAAT core, so their hits largely overlap; motifs alone cannot tell them apart, and ChIP-seq or expression data are needed for that. FOXA2 is a forkhead factor (MA0047.3, consensus ATGTAAACATA). Export all three in MEME format for FIMO:

```python
motifs = {"PDX1": "MA0132.2", "NKX6-1": "MA0674.1", "FOXA2": "MA0047.3"}
for name, mid in motifs.items():
    meme = requests.get(f"{BASE}{mid}/", params={"format": "meme"}).text
    open(f"{name}_motif.meme", "w").write(meme)
```

### Step 2: Get ENCODE Peaks to Scan

ENCODE has no ATAC-seq of isolated islets, so the closest ENCODE data are the pancreas tissue ATAC-seq experiments (9 released, all single-replicate). Most open chromatin in whole pancreas comes from acinar cells, so islet-factor motifs are diluted; for islet-specific questions scan your own islet ATAC-seq peaks the same way.

```
encode_search_experiments(
    assay_title="ATAC-seq", organ="pancreas",
    biosample_type="tissue", status="released", limit=10
)
```

List the IDR thresholded peaks of one of them, ENCSR152PSA (body of pancreas, male adult 37 years). Leave out `preferred_default=True`: for these single-replicate experiments the preferred default file is the pseudoreplicated peaks, so that filter would return nothing here.

```
encode_list_files(
    experiment_accession="ENCSR152PSA", file_format="bed",
    output_type="IDR thresholded peaks", assembly="GRCh38", status="released"
)
```

Expected output (file fields abridged):
```json
{
  "files": [
    {"accession": "ENCFF804EIN", "output_type": "IDR thresholded peaks", "file_format": "bed", "file_type": "bed narrowPeak", "assembly": "GRCh38", "file_size": 1785631, "file_size_human": "1.7 MB", "status": "released", "preferred_default": false}
  ],
  "total": 1,
  "has_more": false,
  "next_offset": null
}
```

Extract summit-centered sequences (summit +/- 100 bp) for tighter motif enrichment:

```bash
gunzip -c ENCFF804EIN.bed.gz | awk 'BEGIN{OFS="\t"} {summit=$2+$10; print $1,summit-100,summit+100,$4}' \
    > summit_regions.bed
bedtools getfasta -fi hg38.fa -bed summit_regions.bed -fo peak_sequences.fa
```

### Step 3: Scan Peaks with FIMO

```bash
for tf in PDX1 NKX6-1 FOXA2; do
    fimo --thresh 1e-4 --oc fimo_${tf}/ ${tf}_motif.meme peak_sequences.fa
done
```

Summarize the hits per TF (the numbers below are illustrative, not from a real run):

| TF | Motif Hits (p < 1e-4) | % Peaks with Hit | Median Score |
|---|---|---|---|
| FOXA2 | 8,412 | 31.2% | 14.8 |
| PDX1 | 5,871 | 22.4% | 11.3 |
| NKX6-1 | 3,204 | 12.8% | 10.7 |

A high FOXA2 count would fit its role as a pioneer factor at endoderm-derived enhancers. Count PDX1 and NKX6-1 together rather than as independent evidence: their matrices share the TAATTA core, so most sites that pass for one pass for the other.

### Step 4: Compare Motif Quality Across JASPAR Profiles

Some TFs have multiple profiles from different experimental sources. Query all collections to select the best-supported matrix. The detail record has no site-count field; the number of sites behind a profile is the column sum of its `pfm`, and `type` names the experiment (ChIP-seq, HT-SELEX, SELEX, ...).

```python
foxa2_all = get_jaspar_profiles("FOXA2", collection="")  # all collections
for p in foxa2_all:
    data = requests.get(f"{BASE}{p['matrix_id']}/", params={"format": "json"}).json()
    sites = round(sum(data["pfm"][base][0] for base in "ACGT"))
    print(f"{data['matrix_id']} v{data['version']}  sites={sites}  type={data['type']}")
```

More sites give a better-supported matrix. Profiles from ChIP-seq or HT-SELEX are preferred over single-SELEX experiments.

## Key Principles

- **Always report the matrix ID and version.** JASPAR profiles are versioned (MA0047.2 vs MA0047.3). Different versions may represent updated data or distinct binding modes. Pin the exact ID in your methods.
- **Summit-centered sequences improve enrichment.** Scanning full peak regions dilutes signal. Center on peak summits (+/- 100-150 bp) for strongest motif enrichment.
- **Motif presence does not equal binding.** A JASPAR match in open chromatin is necessary but not sufficient for TF occupancy. Validate with ENCODE TF ChIP-seq when available.
- **Use a matched background model.** Default uniform frequencies (25% each) inflate hits in GC-rich regions. Generate a background from your sequences with `fasta-get-markov`.

## Related Skills

- **motif-analysis** -- De novo motif discovery with HOMER and MEME in ENCODE peaks.
- **regulatory-elements** -- Characterize the cis-regulatory elements containing motif hits.
- **peak-annotation** -- Annotate ENCODE peaks with genomic features and nearby genes.
- **variant-annotation** -- Assess whether disease variants disrupt TF binding motifs.
- **quality-assessment** -- Use motif enrichment as a QC metric for TF ChIP-seq experiments.

---

*Part of the [ENCODE Toolkit](https://github.com/ammawla/encode-toolkit) -- 47 skills for genomics research*
