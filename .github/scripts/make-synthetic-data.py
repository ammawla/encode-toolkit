#!/usr/bin/env python3
"""Synthetic sequencing data for end-to-end runs of the pipeline skills.

A small random genome (two autosomes, chrM, and a separate spike-in genome) with planted
enriched regions, and paired-end reads drawn from it for each assay. Nothing here resembles a
real genome; the point is that every step of a workflow runs on inputs of the right shape and
writes the outputs it declares. Standard library only.

    make-synthetic-data.py --out DIR --assay chipseq|atacseq|cutandrun|dnaseseq|wgbs|rnaseq|hic
"""

from __future__ import annotations

import argparse
import gzip
import random
from pathlib import Path

READ_LENGTH = 50
CHROMS = {"chr1": 300_000, "chr2": 200_000, "chrM": 16_000}
SPIKEIN = {"ecoli_synthetic": 60_000}
PEAK_WIDTH = 400
PEAKS_PER_CHROM = 12
COMPLEMENT = str.maketrans("ACGT", "TGCA")


def revcomp(seq: str) -> str:
    return seq.translate(COMPLEMENT)[::-1]


def random_genome(sizes: dict[str, int], rng: random.Random) -> dict[str, str]:
    return {name: "".join(rng.choices("ACGT", k=size)) for name, size in sizes.items()}


def write_fasta(path: Path, genome: dict[str, str]) -> None:
    with open(path, "w") as handle:
        for name, seq in genome.items():
            handle.write(f">{name}\n")
            for i in range(0, len(seq), 80):
                handle.write(seq[i : i + 80] + "\n")


def plant_peaks(genome: dict[str, str], rng: random.Random) -> list[tuple[str, int, int]]:
    """Regions the enriched samples draw extra fragments from."""
    peaks = []
    for name, seq in genome.items():
        if name == "chrM":
            continue
        for i in range(PEAKS_PER_CHROM):
            start = 5_000 + i * (len(seq) - 10_000) // PEAKS_PER_CHROM + rng.randint(0, 500)
            peaks.append((name, start, start + PEAK_WIDTH))
    return peaks


def fragment(genome: dict[str, str], chrom: str, start: int, length: int) -> str | None:
    seq = genome[chrom]
    if start < 0 or start + length > len(seq):
        return None
    return seq[start : start + length]


def read_pair(frag: str, rng: random.Random) -> tuple[str, str]:
    """Read 1 from the fragment's left end, read 2 from the right end (reverse strand)."""
    if rng.random() < 0.5:
        frag = revcomp(frag)
    return frag[:READ_LENGTH], revcomp(frag)[:READ_LENGTH]


def fastq_record(name: str, seq: str) -> str:
    return f"@{name}\n{seq}\n+\n{'I' * len(seq)}\n"


def write_pairs(prefix: Path, pairs: list[tuple[str, str]]) -> None:
    with gzip.open(f"{prefix}_R1.fastq.gz", "wt") as r1, gzip.open(f"{prefix}_R2.fastq.gz", "wt") as r2:
        for i, (a, b) in enumerate(pairs):
            r1.write(fastq_record(f"read{i}/1", a))
            r2.write(fastq_record(f"read{i}/2", b))


def sample_fragments(
    genome: dict[str, str],
    peaks: list[tuple[str, int, int]],
    rng: random.Random,
    n: int,
    enriched: float,
    sizes: tuple[int, int] = (150, 300),
    chroms: list[str] | None = None,
) -> list[str]:
    """Fragments: a share from the planted peaks, the rest uniform over the chromosomes."""
    chroms = chroms or [c for c in genome if c != "chrM"]
    weights = [len(genome[c]) for c in chroms]
    frags: list[str] = []
    while len(frags) < n:
        length = rng.randint(*sizes)
        if peaks and rng.random() < enriched:
            chrom, start, end = rng.choice(peaks)
            pos = rng.randint(start - length // 2, end - length // 2)
        else:
            chrom = rng.choices(chroms, weights=weights)[0]
            pos = rng.randint(0, len(genome[chrom]) - length)
        frag = fragment(genome, chrom, pos, length)
        if frag:
            frags.append(frag)
    return frags


def pairs_from(frags: list[str], rng: random.Random) -> list[tuple[str, str]]:
    return [read_pair(f, rng) for f in frags]


def write_bed(path: Path, regions: list[tuple[str, int, int]]) -> None:
    with open(path, "w") as handle:
        for chrom, start, end in regions:
            handle.write(f"{chrom}\t{start}\t{end}\n")


def bisulfite(frag: str, methylated: set[int], offset: int, rng: random.Random) -> str:
    """Convert unmethylated C to T on the top strand; CpGs in ``methylated`` stay C."""
    out = []
    for i, base in enumerate(frag):
        if base == "C" and (offset + i) not in methylated:
            out.append("T")
        else:
            out.append(base)
    return "".join(out)


def make_genes(genome: dict[str, str], rng: random.Random) -> list[dict]:
    """Ten genes with three exons each, five per strand, on chr1 and chr2."""
    genes = []
    for g in range(10):
        chrom = "chr1" if g < 5 else "chr2"
        start = 10_000 + (g % 5) * 40_000
        exons = [(start, start + 800), (start + 3_000, start + 3_600), (start + 7_000, start + 7_900)]
        genes.append({"id": f"GENE{g + 1}", "chrom": chrom, "strand": "+" if g % 2 == 0 else "-", "exons": exons})
    return genes


def write_gtf(path: Path, genes: list[dict]) -> None:
    with open(path, "w") as handle:
        for g in genes:
            gid, tid = g["id"], g["id"] + ".1"
            attrs = f'gene_id "{gid}"; transcript_id "{tid}"; gene_name "{gid}"; gene_type "protein_coding";'
            first, last = g["exons"][0][0] + 1, g["exons"][-1][1]
            handle.write(f"{g['chrom']}\tsynthetic\tgene\t{first}\t{last}\t.\t{g['strand']}\t.\t{attrs}\n")
            handle.write(f"{g['chrom']}\tsynthetic\ttranscript\t{first}\t{last}\t.\t{g['strand']}\t.\t{attrs}\n")
            for i, (s, e) in enumerate(g["exons"], 1):
                handle.write(
                    f"{g['chrom']}\tsynthetic\texon\t{s + 1}\t{e}\t.\t{g['strand']}\t.\t{attrs} exon_number {i};\n"
                )


def write_bed12(path: Path, genes: list[dict]) -> None:
    with open(path, "w") as handle:
        for g in genes:
            start, end = g["exons"][0][0], g["exons"][-1][1]
            sizes = ",".join(str(e - s) for s, e in g["exons"]) + ","
            starts = ",".join(str(s - start) for s, e in g["exons"]) + ","
            handle.write(
                f"{g['chrom']}\t{start}\t{end}\t{g['id']}.1\t0\t{g['strand']}\t{start}\t{end}\t0\t{len(g['exons'])}\t{sizes}\t{starts}\n"
            )


def transcript_seq(genome: dict[str, str], g: dict) -> str:
    seq = "".join(genome[g["chrom"]][s:e] for s, e in g["exons"])
    return seq if g["strand"] == "+" else revcomp(seq)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument(
        "--assay", required=True, choices=["chipseq", "atacseq", "cutandrun", "dnaseseq", "wgbs", "rnaseq", "hic"]
    )
    parser.add_argument("--reads", type=int, default=30_000, help="read pairs per sample")
    parser.add_argument("--seed", type=int, default=1)
    args = parser.parse_args()
    rng = random.Random(args.seed)
    out = args.out
    (out / "ref").mkdir(parents=True, exist_ok=True)
    (out / "fastq").mkdir(exist_ok=True)

    genome = random_genome(CHROMS, rng)
    write_fasta(out / "ref" / "genome.fa", genome)
    with open(out / "ref" / "chrom.sizes", "w") as handle:
        for name, size in CHROMS.items():
            handle.write(f"{name}\t{size}\n")
    peaks = plant_peaks(genome, rng)
    write_bed(out / "ref" / "planted_peaks.bed", peaks)
    # a blacklist far from every planted peak
    write_bed(out / "ref" / "blacklist.bed", [("chr1", 1_000, 2_000), ("chr2", 1_000, 2_000)])

    if args.assay in ("chipseq", "cutandrun"):
        for rep in (1, 2):
            write_pairs(
                out / "fastq" / f"chip_rep{rep}", pairs_from(sample_fragments(genome, peaks, rng, args.reads, 0.4), rng)
            )
        write_pairs(
            out / "fastq" / "input_rep1", pairs_from(sample_fragments(genome, peaks, rng, args.reads, 0.0), rng)
        )
        if args.assay == "cutandrun":
            spike = random_genome(SPIKEIN, rng)
            write_fasta(out / "ref" / "spikein.fa", spike)
            spike_frags = sample_fragments(spike, [], rng, args.reads // 20, 0.0, chroms=list(spike))
            for rep in (1, 2):
                frags = sample_fragments(genome, peaks, rng, args.reads, 0.4) + spike_frags
                rng.shuffle(frags)
                write_pairs(out / "fastq" / f"chip_rep{rep}", pairs_from(frags, rng))
    elif args.assay in ("atacseq", "dnaseseq"):
        for rep in (1, 2):
            nfr = sample_fragments(genome, peaks, rng, args.reads * 3 // 4, 0.5, sizes=(60, 140))
            nucleosomal = sample_fragments(genome, peaks, rng, args.reads // 5, 0.1, sizes=(180, 260))
            mito = sample_fragments(genome, [], rng, args.reads // 20, 0.0, sizes=(60, 200), chroms=["chrM"])
            frags = nfr + nucleosomal + mito
            rng.shuffle(frags)
            write_pairs(out / "fastq" / f"sample_rep{rep}", pairs_from(frags, rng))
        # every base is "mappable"; Hotspot2 wants a BED of mappable regions and chromosome sizes as BED
        write_bed(out / "ref" / "mappable.bed", [(c, 0, s) for c, s in CHROMS.items() if c != "chrM"])
    elif args.assay == "wgbs":
        # methylation pattern: 70% of CpGs methylated genome-wide (they stay C), the planted
        # regions unmethylated (they convert), like enhancers in a methylated background
        methylated = {c: set() for c in genome}
        for chrom in ("chr1", "chr2"):
            seq = genome[chrom]
            methylated[chrom] = {i for i in range(len(seq) - 1) if seq[i : i + 2] == "CG" and rng.random() < 0.7}
        for chrom, start, end in peaks:
            methylated[chrom] -= set(range(start, end))
        for rep in (1, 2):
            pairs = []
            for _ in range(args.reads):
                chrom = rng.choices(["chr1", "chr2"], weights=[3, 2])[0]
                length = rng.randint(150, 250)
                pos = rng.randint(0, len(genome[chrom]) - length)
                frag = genome[chrom][pos : pos + length]
                top = bisulfite(frag, methylated[chrom], pos, rng)
                pairs.append((top[:READ_LENGTH], revcomp(top)[:READ_LENGTH]))
            write_pairs(out / "fastq" / f"sample_rep{rep}", pairs)
    elif args.assay == "rnaseq":
        genes = make_genes(genome, rng)
        write_gtf(out / "ref" / "genes.gtf", genes)
        write_bed12(out / "ref" / "genes.bed12", genes)
        transcripts = {g["id"] + ".1": transcript_seq(genome, g) for g in genes}
        write_fasta(out / "ref" / "transcripts.fa", transcripts)
        with open(out / "ref" / "gene_map.txt", "w") as handle:  # RSEM --transcript-to-gene-map
            for g in genes:
                handle.write(f"{g['id']}\t{g['id']}.1\n")
        for rep in (1, 2):
            pairs = []
            ids = list(transcripts)
            weights = [10 * (i + 1) for i in range(len(ids))]
            for _ in range(args.reads):
                tid = rng.choices(ids, weights=weights)[0]
                seq = transcripts[tid]
                length = rng.randint(150, 250)
                pos = rng.randint(0, max(0, len(seq) - length))
                frag = seq[pos : pos + length]
                # dUTP (reverse-stranded): read 2 is sense, read 1 antisense
                pairs.append((revcomp(frag)[:READ_LENGTH], frag[:READ_LENGTH]))
            write_pairs(out / "fastq" / f"sample_rep{rep}", pairs)
    elif args.assay == "hic":
        # ligation products: two genomic ends, mostly cis and near each other, some far and trans
        for rep in (1, 2):
            pairs = []
            chroms = ["chr1", "chr2"]
            for _ in range(args.reads):
                c1 = rng.choice(chroms)
                p1 = rng.randint(0, len(genome[c1]) - READ_LENGTH)
                draw = rng.random()
                if draw < 0.7:
                    c2, p2 = c1, min(len(genome[c1]) - READ_LENGTH, max(0, p1 + rng.randint(-20_000, 20_000)))
                elif draw < 0.9:
                    c2, p2 = c1, rng.randint(0, len(genome[c1]) - READ_LENGTH)
                else:
                    c2 = "chr2" if c1 == "chr1" else "chr1"
                    p2 = rng.randint(0, len(genome[c2]) - READ_LENGTH)
                a = genome[c1][p1 : p1 + READ_LENGTH]
                b = revcomp(genome[c2][p2 : p2 + READ_LENGTH])
                pairs.append((a, b))
            write_pairs(out / "fastq" / f"sample_rep{rep}", pairs)
    print(
        f"{args.assay}: genome {sum(CHROMS.values()):,} bp, {len(peaks)} planted peaks, {args.reads:,} read pairs per sample -> {out}"
    )


if __name__ == "__main__":
    main()
