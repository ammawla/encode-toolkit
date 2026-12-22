# Hi-C Loop Caller Comparison

Reference guide covering concordance between Hi-C loop callers, based on Wolff et al. 2022 benchmarking and individual tool characteristics.

## The Concordance Problem

Wolff et al. (2022, GigaScience) compared seven loop callers (HiCExplorer, HiCCUPS, HOMER, chromosight, cooltools, Fit-Hi-C 2 and Peakachu) on the Rao et al. 2014 in situ Hi-C maps of GM12878, K562, IMR90, HUVEC, KBM7, NHEK and HMEC at 10 kb resolution. The critical finding:

> Loop callers **intersect by approximately 50% at most**. Different algorithms applied to the same Hi-C data produce substantially different loop sets. The authors attribute much of the disagreement to noise in the Hi-C data.

This discordance is the primary motivation for the union approach in Hi-C aggregation. Any single caller misses loops that another caller recovers.

## Major Loop Callers

### HiCCUPS (Rao et al. 2014)

- **Developer**: Aiden Lab (Baylor College of Medicine)
- **Method**: Identifies enriched pixels in the contact matrix relative to local background using a donut-shaped kernel
- **Resolution**: Works best at 5kb and 10kb
- **Strengths**: Gold standard for point-source loop detection; GPU-accelerated
- **Weaknesses**: Conservative (high specificity, lower sensitivity); requires deep sequencing (>1B contacts for 5kb resolution); misses weaker loops
- **ENCODE usage**: Primary loop caller in ENCODE Hi-C pipeline

### Mustache (Roayaei Ardakany et al. 2020, 165 citations)

- **Developer**: Ay Lab (La Jolla Institute)
- **Method**: Scale-space theory with blob detection across multiple resolutions
- **Resolution**: Multi-scale (5kb to 100kb simultaneously)
- **Strengths**: Recovers more validated loops than HiCCUPS; works at multiple resolutions simultaneously; no GPU required; works with both Hi-C and Micro-C
- **Weaknesses**: More liberal calling (higher sensitivity, more potential false positives)
- **Key advantage**: Multi-scale approach avoids resolution-specific artifacts

### Fit-Hi-C / FitHiC2 (Ay et al. 2014; Kaul et al. 2020)

- **Developer**: Ay Lab
- **Method**: Statistical model of contact frequency as function of genomic distance; identifies outlier contacts
- **Resolution**: Flexible (1kb to 1Mb)
- **Strengths**: Principled statistical framework; handles distance decay properly; provides p-values and q-values
- **Weaknesses**: Calls many short-range interactions that may not be structural loops; less specific for point interactions

### HiCExplorer (Wolff et al. 2022)

- **Developer**: Freiburg Bioinformatics Group (Backofen and Grüning); HiCExplorer began in the Manke Lab (Max Planck Institute)
- **Method**: Fits observed/expected contacts per genomic distance to a continuous negative binomial distribution to pick candidates, then tests each against its donut neighbourhood (as in HiCCUPS) with a Wilcoxon rank-sum test
- **Resolution**: Configurable; benchmarked at 10 kb
- **Strengths**: Fastest CPU implementation on most datasets in the benchmark (CPU HiCCUPS was faster on GM12878); full Hi-C analysis suite; integrates with other HiCExplorer tools
- **Weaknesses**: In sparse (low-coverage) matrices, more candidates fail the rank-sum test

### Chromosight (Matthey-Doret et al. 2020)

- **Developer**: Koszul Lab (Institut Pasteur)
- **Method**: Template matching using convolution with loop kernel
- **Resolution**: Flexible
- **Strengths**: Fast; pattern-based approach detects loops, borders, and stripes
- **Weaknesses**: Less commonly used in ENCODE context

## Wolff et al. 2022 Benchmark Results

### Overlap Between Callers

- HiCExplorer and HiCCUPS share 46% of all their detected loops.
- HiCExplorer, HiCCUPS and cooltools return similar loops and have the highest relative intersection.
- Chromosight has the most intersecting loops in absolute terms, but it predicts about 6 times more interactions, many of them in noisy regions.
- HOMER, Fit-Hi-C 2 and Peakachu intersect only slightly with the others.
- Mustache was not part of this comparison.

The consistent finding is that **no two callers agree on more than about half their loops**.

### Factors Affecting Concordance

1. **Read coverage**: The higher the read coverage of a matrix, the more loops are detected; sparse matrices lose candidates.
2. **Noise**: Some callers, chromosight in particular, place many calls in noisy regions of the matrix. The authors conclude that better agreement between callers needs cleaner Hi-C data.
3. **Normalization**: Peakachu's published models were trained on ICE-corrected matrices and performed poorly on the KR-corrected matrices used for the comparison.

## Implications for Union Aggregation

### Why Union Is Appropriate

1. **Different callers have different strengths**: HiCCUPS excels at strong point interactions; Mustache finds weaker but validated loops; FitHiC2 provides robust statistics
2. **False negatives are the bigger problem**: For a catalog of "what loops exist," missing real loops is worse than including a few false positives
3. **Loop Catalog precedent**: Reyna et al. (2025) pooled loop calls from 1,334 HiChIP samples and 44 Hi-C samples into one catalog of more than 4.19M unique loops

### Handling Mixed Caller Output

When merging loops from different experiments that may have used different callers:

```bash
# All loops go into the same union, regardless of which caller produced them
# The sample/experiment ID tracks provenance, not the caller
# Resolution harmonization is the critical step, not caller harmonization
```

### Confidence Annotation Accounts for Caller Variation

The confidence system (HIGH / SUPPORTED / SINGLETON) naturally handles caller discordance:
- A loop detected by multiple callers in the same experiment counts once per experiment
- A loop detected across multiple experiments (regardless of caller) gets higher confidence
- Caller-specific loops that do not replicate across experiments remain singletons

## Resolution Effects on Loop Detection

| Resolution | Loops Detected | Concordance | Best For |
|-----------|---------------|-------------|---------|
| 1 kb | Most (finest scale) | Lowest | Micro-C data, promoter-enhancer |
| 5 kb | Many | Moderate | Standard analysis, ENCODE |
| 10 kb | Moderate | Highest | Cross-study comparison |
| 25 kb | Fewest | High | Large-scale domain contacts |

**Recommendation**: When merging loops across studies, harmonize to 10kb resolution for maximum concordance, unless all datasets support 5kb resolution.

## Practical Recommendations

1. **Accept that callers disagree** -- this is a feature of loop detection, not a bug
2. **Use union approach** for catalogs ("where are loops?")
3. **Use intersection** only for high-confidence subsets needed for specific analyses
4. **Record the caller** in provenance metadata for each experiment
5. **Prefer Mustache** if re-calling loops from contact matrices (more validated loops)
6. **Prefer HiCCUPS** if using ENCODE pre-called loops (already the pipeline standard)

## References

- Wolff et al. 2022, GigaScience -- HiCExplorer loop detection compared with six other callers (~50% concordance finding)
- Roayaei Ardakany et al. 2020, Genome Biology -- Mustache multi-scale loop caller (165 citations)
- Rao et al. 2014, Cell -- HiCCUPS algorithm and original loop catalog (4,900+ citations)
- Kaul et al. 2020, Nature Methods -- FitHiC2 with improved statistical model
- Reyna et al. 2025, Genome Biology -- Loop Catalog, a HiChIP loop database with more than 4.19M unique loops
- Matthey-Doret et al. 2020, Nature Communications -- Chromosight pattern-based detection
