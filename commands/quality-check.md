---
name: quality-check
description: Assess ENCODE experiment quality using audit counts and replicate counts
---

Evaluate data quality for ENCODE experiments.

Use `encode_get_experiment` to retrieve per-level audit counts (`audit_error_count`, `audit_not_compliant_count`, `audit_warning_count`, `audit_internal_action_count`) and `bio_replicate_count`. Check for non-zero ERROR and NOT_COMPLIANT counts, and expect 2+ biological replicates.

The tool returns audit counts, not the individual audit messages, and it returns no QC metric values. Read the metric values — NRF, PBC1, PBC2, FRiP, NSC, RSC for ChIP-seq (FRiP >= 1% and the NSC/RSC cutoffs are the Landt et al. 2012 guidelines, not current ENCODE thresholds); TSS enrichment, FRiP, NRF, PBC for ATAC-seq; mapping rate and replicate correlation for RNA-seq — from the experiment page on encodeproject.org, and compare them with the thresholds in the quality-assessment skill.

Refer to the quality-assessment skill for detailed guidance.
