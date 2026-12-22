#!/usr/bin/env bash
# End-to-end run of one pipeline skill on synthetic data, inside its own image.
#
#   e2e-pipelines.sh <pipeline> [image]
#
# 1. make-synthetic-data.py writes a small random genome, planted enriched regions and
#    paired-end reads for the assay.
# 2. The references the workflow needs (aligner index, STAR/RSEM/kallisto indexes, Bismark
#    genome, Hotspot2 center sites, ...) are built with the tools inside the image.
# 3. `nextflow run` executes the skill's main.nf with `-profile local` and that image.
# 4. Every file the skill's SKILL.md output tree promises is checked to exist and be non-empty
#    (a few callers can rightly find nothing in synthetic data: their files must exist).
#
# Lint, `-preview` and stub-tool renders check wiring; this is the check that the tools
# themselves accept the workflow's commands and write the files the workflow declares.
set -euo pipefail

pipeline=${1:?usage: e2e-pipelines.sh <pipeline> [image]}
image=${2:-encode-toolkit/pipeline-${pipeline}:ci}
repo=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
scripts="$repo/skills/pipeline-$pipeline/scripts"
work=${E2E_WORK:-$(mktemp -d "${TMPDIR:-/tmp}/e2e-${pipeline}.XXXXXX")}
reads=${E2E_READS:-20000}
echo "== $pipeline: image $image, work directory $work"

python3 "$repo/.github/scripts/make-synthetic-data.py" --out "$work" --assay "$pipeline" --reads "$reads"

# Run a command inside the image with the work directory mounted at the same path, as the
# current user so that the files it writes are owned by the caller.
in_image() {
    docker run --rm -u "$(id -u):$(id -g)" -v "$work:$work" -w "$work" "$image" bash -euo pipefail -c "$*"
}

# Resource caps for a laptop or a CI runner; the profiles request far more for real data.
cat > "$work/e2e.config" <<EOF
process.resourceLimits = [cpus: ${E2E_CPUS:-4}, memory: '${E2E_MEMORY:-6.GB}', time: '2.h']
EOF

run_nextflow() {
    (cd "$work" && nextflow -q run "$scripts/main.nf" -c "$scripts/nextflow.config" -c "$work/e2e.config" \
        -profile local --container "$image" --outdir "$work/results" "$@")
}

# expect <pattern>...: every glob must match at least one non-empty file under results/
expect() {
    local missing=0
    for pattern in "$@"; do
        local found=0
        for f in $work/results/$pattern; do
            if [ -s "$f" ]; then found=1; break; fi
        done
        if [ "$found" = 1 ]; then echo "ok      results/$pattern"
        else echo "MISSING results/$pattern"; missing=1; fi
    done
    return $missing
}

# expect_present <path>...: the file must exist under results/ but may be empty, for a caller
# that can rightly find nothing in synthetic data
expect_present() {
    local missing=0
    for path in "$@"; do
        if [ -e "$work/results/$path" ]; then echo "ok      results/$path (present)"
        else echo "MISSING results/$path"; missing=1; fi
    done
    return $missing
}

case "$pipeline" in
    chipseq)
        in_image "mkdir -p GRCh38_index && cp ref/genome.fa GRCh38_index/GRCh38.fa && bwa index GRCh38_index/GRCh38.fa 2> bwa_index.log"
        run_nextflow --reads "$work/fastq/chip_*_R{1,2}.fastq.gz" --control "$work/fastq/input_*_R{1,2}.fastq.gz" \
            --bwa_index "$work/GRCh38_index" --chrom_sizes "$work/ref/chrom.sizes" --blacklist "$work/ref/blacklist.bed" \
            --peak_type narrow
        expect "fastqc/chip_rep1_R1_fastqc.html" "trimmed/chip_rep1_R1_val_1.fq.gz" "aligned/chip_rep1.bam" "aligned/chip_rep1.flagstat.txt" \
            "filtered/chip_rep1.final.bam" "filtered/chip_rep1.final.bam.bai" "filtered/chip_rep1.dup_metrics.txt" "filtered/chip_rep1.final.flagstat.txt" \
            "peaks/narrow/chip_rep1_peaks.narrowPeak" "peaks/narrow/chip_rep1_summits.bed" "peaks/narrow/chip_rep2_peaks.narrowPeak" \
            "peaks/idr/chip_rep1_vs_chip_rep2.idr_peaks.txt" "signal/chip_rep1.fc.bw" "signal/chip_rep1.pval.bw" \
            "qc/chip_rep1.frip_mqc.tsv" "qc/multiqc/multiqc_report.html" "pipeline_info/trace.txt"
        ;;
    atacseq)
        in_image "mkdir -p GRCh38_bowtie2_index && bowtie2-build --quiet ref/genome.fa GRCh38_bowtie2_index/GRCh38"
        run_nextflow --reads "$work/fastq/sample_*_R{1,2}.fastq.gz" --bowtie2_index "$work/GRCh38_bowtie2_index" \
            --blacklist "$work/ref/blacklist.bed"
        expect "fastqc/sample_rep1_R1_fastqc.html" "trimmed/sample_rep1_R1_val_1.fq.gz" "aligned/sample_rep1.bam" "aligned/sample_rep1.bowtie2.log" \
            "filtered/sample_rep1.final.bam" "filtered/shifted/sample_rep1.shifted.bam" "filtered/nfr/sample_rep1.nfr.bam" \
            "peaks/narrow/sample_rep1_peaks.narrowPeak" "peaks/narrow/sample_rep1.relaxed.narrowPeak" \
            "peaks/idr/sample_rep1_vs_sample_rep2.idr_peaks.txt" "signal/sample_rep1.signal.bw" \
            "qc/sample_rep1.idxstats.txt" "qc/sample_rep1.frip_mqc.tsv" "qc/multiqc/multiqc_report.html" "pipeline_info/trace.txt"
        ;;
    cutandrun)
        in_image "mkdir -p idx spike && bowtie2-build --quiet ref/genome.fa idx/genome && bowtie2-build --quiet ref/spikein.fa spike/spike && \
            bowtie2 --quiet --very-sensitive -X 700 -p 2 -x idx/genome -1 fastq/input_rep1_R1.fastq.gz -2 fastq/input_rep1_R2.fastq.gz \
            | samtools sort -o ref/control.bam - && samtools index ref/control.bam"
        run_nextflow --reads "$work/fastq/chip_*_R{1,2}.fastq.gz" --bowtie2_index "$work/idx/genome" --spikein_index "$work/spike/spike" \
            --chrom_sizes "$work/ref/chrom.sizes" --blacklist "$work/ref/blacklist.bed" --control "$work/ref/control.bam" \
            --peak_caller both --seacr_mode both --macs2_gsize 500000
        expect "fastqc/chip_rep1_R1_fastqc.html" "trim_galore/chip_rep1_R1_val_1.fq.gz" "alignment/chip_rep1.filtered.bam" \
            "alignment/chip_rep1.dup_metrics.txt" "alignment/chip_rep1.flagstat.txt" "spikein/chip_rep1.spikein_counts.txt" "spikein/scale_factors.txt" \
            "peaks/chip_rep1.macs2_peaks.narrowPeak" \
            "signal/chip_rep1.normalized.bw" "signal/chip_rep1.fragments.bed" "qc/chip_rep1.fragment_sizes.txt" "qc/chip_rep1.frip_mqc.tsv" \
            "multiqc/multiqc_report.html" "pipeline_info/trace.txt"
        # SEACR sets its threshold from the control; on a 500 kb genome with a flat control it
        # can reject every region of a replicate and write an empty file, which is a valid result
        expect_present "peaks/chip_rep1.seacr.stringent.bed" "peaks/chip_rep1.seacr.relaxed.bed" \
            "peaks/chip_rep2.seacr.stringent.bed" "peaks/chip_rep2.seacr.relaxed.bed"
        ;;
    dnaseseq)
        # Hotspot2 wants chromosome sizes as a BED with column 2 = 0, and center sites built once per genome
        in_image "bwa index ref/genome.fa 2> bwa_index.log && awk 'BEGIN{OFS=\"\\t\"}{print \$1,0,\$2}' ref/chrom.sizes | sort-bed - > ref/chrom_sizes.bed && \
            extractCenterSites.sh -c ref/chrom_sizes.bed -M ref/mappable.bed -o ref/center_sites.starch"
        run_nextflow --reads "$work/fastq/sample_*_R{1,2}.fastq.gz" --bwa_index "$work/ref/genome.fa" --chrom_sizes "$work/ref/chrom.sizes" \
            --hotspot_center_sites "$work/ref/center_sites.starch" --hotspot_mappable "$work/ref/mappable.bed" \
            --blacklist "$work/ref/blacklist.bed" --skip_footprint
        expect "fastqc/sample_rep1_R1_fastqc.html" "trim_galore/sample_rep1_R1_val_1.fq.gz" "alignment/sample_rep1.raw.flagstat.txt" \
            "alignment/sample_rep1.filtered.bam" "alignment/sample_rep1.filtered.bam.bai" "alignment/sample_rep1.flagstat.txt" "alignment/sample_rep1.dup_metrics.txt" \
            "hotspots/sample_rep1.hotspots.fdr0.05.bed" "hotspots/sample_rep1.peaks.narrowPeak" "hotspots/sample_rep1.allcalls.bed" \
            "hotspots/sample_rep1.SPOT.txt" "hotspots/sample_rep1.density.bw" "qc/sample_rep1.insert_sizes.txt" \
            "multiqc/multiqc_report.html" "pipeline_info/trace.txt"
        ;;
    wgbs)
        in_image "mkdir -p bismark_genome && cp ref/genome.fa bismark_genome/ && bismark_genome_preparation --bowtie2 bismark_genome > bismark_prep.log 2>&1"
        run_nextflow --reads "$work/fastq/sample_*_R{1,2}.fastq.gz" --genome_dir "$work/bismark_genome"
        expect "fastqc/sample_rep1_R1_fastqc.html" "trim_galore/sample_rep1_R1_val_1.fq.gz" "bismark/alignments/sample_rep1.sorted.bam" \
            "bismark/alignments/sample_rep1.sorted.bam.bai" "bismark/alignments/*_PE_report.txt" "bismark/dedup_reports/*.deduplication_report.txt" \
            "bismark/mbias/sample_rep1_mbias_report.txt" "bismark/methylation/sample_rep1_CpG.bedGraph" "bismark/methylation/sample_rep1.CpG.bedMethyl.gz" \
            "bismark/methylation/sample_rep1.CpG.bedMethyl.gz.tbi" "bismark/methylation/sample_rep1.CHH.bedMethyl.gz" \
            "coverage/sample_rep1.coverage_stats.txt" "multiqc/multiqc_report.html" "pipeline_info/trace.txt"
        ;;
    rnaseq)
        in_image "mkdir -p star_idx rsem_idx && \
            STAR --runMode genomeGenerate --runThreadN 2 --genomeDir star_idx --genomeFastaFiles ref/genome.fa --sjdbGTFfile ref/genes.gtf \
                 --sjdbOverhang 49 --genomeSAindexNbases 8 > star_index.log 2>&1 && \
            rsem-prepare-reference --gtf ref/genes.gtf ref/genome.fa rsem_idx/GRCh38 > rsem_prep.log 2>&1 && \
            kallisto index -i ref/kallisto.idx ref/transcripts.fa > kallisto_index.log 2>&1"
        run_nextflow --reads "$work/fastq/sample_*_R{1,2}.fastq.gz" --star_index "$work/star_idx" --rsem_index "$work/rsem_idx/GRCh38" \
            --kallisto_index "$work/ref/kallisto.idx" --rseqc_bed "$work/ref/genes.bed12" --chrom_sizes "$work/ref/chrom.sizes" \
            --strandedness reverse
        expect "fastqc/sample_rep1_R1_fastqc.html" "trimmed/sample_rep1_R1_val_1.fq.gz" "star/sample_rep1.Aligned.sortedByCoord.out.bam" \
            "star/sample_rep1.Aligned.toTranscriptome.out.bam" "star/sample_rep1.Log.final.out" "star/sample_rep1.SJ.out.tab" \
            "star/sample_rep1.ReadsPerGene.out.tab" "star/sample_rep1.Signal.UniqueMultiple.str1.out.bg" "star/sample_rep1.Signal.Unique.str1.out.bg" \
            "rsem/sample_rep1.genes.results" "rsem/sample_rep1.isoforms.results" "kallisto/sample_rep1/abundance.tsv" "kallisto/sample_rep1/run_info.json" \
            "signal/sample_rep1_plus.bw" "signal/sample_rep1_minus.bw" "qc/rseqc/sample_rep1.infer_experiment.txt" \
            "qc/rseqc/sample_rep1.read_distribution.txt" "qc/multiqc/multiqc_report.html" "pipeline_info/trace.txt"
        ;;
    hic)
        in_image "bwa index ref/genome.fa 2> bwa_index.log"
        run_nextflow --reads "$work/fastq/sample_*_R{1,2}.fastq.gz" --bwa_index "$work/ref/genome.fa" --chrom_sizes "$work/ref/chrom.sizes" \
            --resolutions 5000,10000,25000,50000 --hiccups_resolutions 5000,10000,25000
        expect "fastqc/sample_rep1_R1_fastqc.html" "alignment/sample_rep1.paired.bam" "pairs/sample_rep1.parse_stats.txt" \
            "pairs/sample_rep1.dedup.pairs.gz" "pairs/sample_rep1.dedup_stats.txt" "matrices/sample_rep1.hic" "matrices/sample_rep1.mcool" \
            "qc/sample_rep1.contact_stats.txt" "multiqc/multiqc_report.html" "pipeline_info/trace.txt"
        # HiCCUPS finds no loops in random data; the file must still exist (it may be empty)
        expect_present "loops/sample_rep1.hiccups_loops.bedpe"
        ;;
    *)
        echo "unknown pipeline: $pipeline" >&2; exit 2
        ;;
esac
echo "== $pipeline: end-to-end run complete"
