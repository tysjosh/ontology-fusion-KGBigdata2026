# Ontology-only ranking: TREC-CT 2022 (50 patients)

**POST HOC: ontology-only ranking (score = φ alone, the w = 1 end of the fusion, no text); not preregistered; descriptive, uncorrected**

- Score: φ(patient, trial) alone, under the fusion's validation-file global z (a monotone map of φ, identical to the fused score at w = 1); no text, no fitted weight.
- Test file: 2022/all test; 50 patients.
- Bootstrap: B = 2000, fc.draw_indices(default_rng([31415, 2022]), 19, 50, 2000); Cz = 0 (zero-shot). identical patient draws to the paper's zero-shot rows; φ-only and MPNet share them (paired).
- Metric functions: trials_domain.fusion_confirm.per_patient_metrics + MRR/Recall@10 from the same epf.ranking_metrics rows (rank-average AUC ties; ranking ties in file order); fc.summarize.
- Levels are means over defined queries with 95% bootstrap CIs; "φ − MPNet" is the paired per-query difference φ-only minus zero-shot MPNet text-only (same draws). p is the two-sided bootstrap p of that difference.

## φ = hierarchy (primary: hierarchy-credited MeSH similarity)

| metric | φ only | zero-shot MPNet text only | φ − MPNet | p | n |
|---|---|---|---|---|---|
| pooled AUC (2 vs 0,1) | 0.6959 [0.6518, 0.7397] | 0.7952 [0.7584, 0.8315] | -0.0993 [-0.1469, -0.0530] | 0.0010 | 50 |
| eligibility AUC (2 vs 1) | 0.5288 [0.4931, 0.5642] | 0.5528 [0.5206, 0.5882] | -0.0240 [-0.0652, +0.0175] | 0.2469 | 50 |
| relevance AUC (1 vs 0) | 0.6785 [0.6318, 0.7251] | 0.7994 [0.7689, 0.8288] | -0.1209 [-0.1703, -0.0743] | 0.0010 | 50 |
| AP | 0.2472 [0.1976, 0.3011] | 0.3655 [0.3064, 0.4241] | -0.1183 [-0.1637, -0.0772] | 0.0010 | 50 |
| MRR | 0.4351 [0.3275, 0.5494] | 0.6787 [0.5777, 0.7765] | -0.2436 [-0.3818, -0.0960] | 0.0020 | 50 |
| nDCG@10 | 0.2987 [0.2172, 0.3802] | 0.5507 [0.4741, 0.6231] | -0.2520 [-0.3362, -0.1708] | 0.0010 | 50 |
| P@10 | 0.2420 [0.1720, 0.3140] | 0.4660 [0.3900, 0.5400] | -0.2240 [-0.3040, -0.1420] | 0.0010 | 50 |
| Recall@10 | 0.0449 [0.0255, 0.0677] | 0.1003 [0.0728, 0.1316] | -0.0554 [-0.0812, -0.0320] | 0.0010 | 50 |

## φ = exact (secondary: exact MeSH descriptor overlap)

| metric | φ only | zero-shot MPNet text only | φ − MPNet | p | n |
|---|---|---|---|---|---|
| pooled AUC (2 vs 0,1) | 0.6376 [0.5979, 0.6804] | 0.7952 [0.7584, 0.8315] | -0.1576 [-0.2058, -0.1068] | 0.0010 | 50 |
| eligibility AUC (2 vs 1) | 0.5233 [0.4944, 0.5513] | 0.5528 [0.5206, 0.5882] | -0.0295 [-0.0655, +0.0052] | 0.1079 | 50 |
| relevance AUC (1 vs 0) | 0.6282 [0.5909, 0.6690] | 0.7994 [0.7689, 0.8288] | -0.1712 [-0.2171, -0.1248] | 0.0010 | 50 |
| AP | 0.2181 [0.1704, 0.2671] | 0.3655 [0.3064, 0.4241] | -0.1474 [-0.1959, -0.1036] | 0.0010 | 50 |
| MRR | 0.4299 [0.3291, 0.5382] | 0.6787 [0.5777, 0.7765] | -0.2488 [-0.3831, -0.1065] | 0.0020 | 50 |
| nDCG@10 | 0.2899 [0.2190, 0.3658] | 0.5507 [0.4741, 0.6231] | -0.2607 [-0.3359, -0.1838] | 0.0010 | 50 |
| P@10 | 0.2320 [0.1720, 0.2940] | 0.4660 [0.3900, 0.5400] | -0.2340 [-0.3080, -0.1560] | 0.0010 | 50 |
| Recall@10 | 0.0435 [0.0249, 0.0650] | 0.1003 [0.0728, 0.1316] | -0.0568 [-0.0824, -0.0347] | 0.0010 | 50 |

## φ = shuffled (control: hierarchy φ with patient MeSH sets shuffled across patients (stored C2 φ))

| metric | φ only | zero-shot MPNet text only | φ − MPNet | p | n |
|---|---|---|---|---|---|
| pooled AUC (2 vs 0,1) | 0.5382 [0.5043, 0.5717] | 0.7952 [0.7584, 0.8315] | -0.2570 [-0.3043, -0.2086] | 0.0010 | 50 |
| eligibility AUC (2 vs 1) | 0.5121 [0.4798, 0.5413] | 0.5528 [0.5206, 0.5882] | -0.0407 [-0.0853, +0.0034] | 0.0710 | 50 |
| relevance AUC (1 vs 0) | 0.5211 [0.4826, 0.5616] | 0.7994 [0.7689, 0.8288] | -0.2783 [-0.3236, -0.2312] | 0.0010 | 50 |
| AP | 0.1281 [0.0985, 0.1622] | 0.3655 [0.3064, 0.4241] | -0.2373 [-0.2860, -0.1888] | 0.0010 | 50 |
| MRR | 0.1455 [0.0788, 0.2239] | 0.6787 [0.5777, 0.7765] | -0.5332 [-0.6460, -0.4240] | 0.0010 | 50 |
| nDCG@10 | 0.0677 [0.0364, 0.1065] | 0.5507 [0.4741, 0.6231] | -0.4830 [-0.5619, -0.4051] | 0.0010 | 50 |
| P@10 | 0.0560 [0.0280, 0.0880] | 0.4660 [0.3900, 0.5400] | -0.4100 [-0.4860, -0.3320] | 0.0010 | 50 |
| Recall@10 | 0.0066 [0.0030, 0.0110] | 0.1003 [0.0728, 0.1316] | -0.0937 [-0.1236, -0.0673] | 0.0010 | 50 |

## Ties at φ = 0

φ is 0 when either side has no annotation or the annotation sets do not overlap. AUCs give tied pairs half credit (rank average); AP, MRR, nDCG@10, P@10, Recall@10 order tied candidates by their position in the scored file (the paper's stable-sort rule).

| φ | mean share of a query's candidates with φ = 0 | median | min–max | pooled share of pairs | queries with all φ = 0 | mean share of a query's grade-2 candidates with φ = 0 | pooled share by grade (0/1/2) | mean share of candidates in any tie |
|---|---|---|---|---|---|---|---|---|
| hierarchy | 0.181 | 0.107 | 0.042–1.000 | 0.180 | 1 / 50 | 0.141 | 0.187/0.175/0.137 | 0.714 |
| exact | 0.808 | 0.843 | 0.383–1.000 | 0.814 | 4 / 50 | 0.573 | 0.866/0.656/0.554 | 0.996 |

## Tie-order sensitivity of the ranking metrics (primary φ, point levels only)

The same metric function is re-run on the file rows reordered: pessimistic = lower grades first within ties, optimistic = higher grades first, random = mean of five random file orders. AUCs must not move.

**whole test file** (max |ΔAUC| under reordering = 0.0e+00)

| order | AP | MRR | nDCG@10 | P@10 | Recall@10 |
|---|---|---|---|---|---|
| file_order_official | 0.2472 | 0.4351 | 0.2987 | 0.2420 | 0.0449 |
| pessimistic_low_grade_first | 0.2240 | 0.2506 | 0.1953 | 0.1520 | 0.0297 |
| random_file_order_mean_5 | 0.2480 | 0.4090 | 0.2834 | 0.2216 | 0.0444 |
| optimistic_high_grade_first | 0.3236 | 0.6070 | 0.4322 | 0.3380 | 0.0766 |

## Checks

- fused_w1_minus_phi_only_max_abs_per_patient: 0.0
- raw_phi_minus_phi_only_max_abs_per_patient: 0.0005924890617403644
- raw_phi_minus_phi_only_max_abs_level: 1.4044479483610317e-05

## Exploratory reference (not for the paper)

Earlier exploratory φ-alone macro pooled AUC on TREC-CT 2022: hierarchy 0.696, exact 0.638, shuffled 0.503; within-patient hard AUC 0.511 (<internal-notes>/findings_trials_where_ontology_helps.md L96-122). See summary.md for the comparison.
