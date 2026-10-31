# Ontology-only ranking: TREC-CT 2021, 5-fold cross-validation (75 patients)

**POST HOC: ontology-only ranking (score = φ alone, the w = 1 end of the fusion, no text); not preregistered; descriptive, uncorrected**

- Score: φ(patient, trial) alone, under the fusion's validation-file global z (a monotone map of φ, identical to the fused score at w = 1); no text, no fitted weight.
- Test file: 2021/fold_0..4 test, each patient from its own fold; 75 patients.
- Bootstrap: B = 2000, fc.draw_indices(default_rng([31415, 2021]), 3, 75, 2000); Cz = 0 (zero-shot). identical patient draws to the paper's zero-shot rows; φ-only and MPNet share them (paired).
- Metric functions: trials_domain.fusion_confirm.per_patient_metrics + MRR/Recall@10 from the same epf.ranking_metrics rows (rank-average AUC ties; ranking ties in file order); fc.summarize.
- Levels are means over defined queries with 95% bootstrap CIs; "φ − MPNet" is the paired per-query difference φ-only minus zero-shot MPNet text-only (same draws). p is the two-sided bootstrap p of that difference.

## φ = hierarchy (primary: hierarchy-credited MeSH similarity)

| metric | φ only | zero-shot MPNet text only | φ − MPNet | p | n |
|---|---|---|---|---|---|
| pooled AUC (2 vs 0,1) | 0.7122 [0.6796, 0.7443] | 0.7723 [0.7463, 0.7986] | -0.0601 [-0.0911, -0.0295] | 0.0010 | 75 |
| eligibility AUC (2 vs 1) | 0.5415 [0.5186, 0.5653] | 0.5079 [0.4833, 0.5329] | +0.0335 [+0.0060, +0.0612] | 0.0130 | 75 |
| relevance AUC (1 vs 0) | 0.7220 [0.6854, 0.7560] | 0.8399 [0.8152, 0.8617] | -0.1179 [-0.1495, -0.0864] | 0.0010 | 75 |
| AP | 0.3078 [0.2699, 0.3452] | 0.3823 [0.3401, 0.4255] | -0.0745 [-0.1052, -0.0473] | 0.0010 | 75 |
| MRR | 0.4555 [0.3704, 0.5411] | 0.6802 [0.5980, 0.7677] | -0.2246 [-0.3469, -0.1092] | 0.0010 | 75 |
| nDCG@10 | 0.3737 [0.3216, 0.4258] | 0.5828 [0.5371, 0.6289] | -0.2091 [-0.2685, -0.1558] | 0.0010 | 75 |
| P@10 | 0.2813 [0.2293, 0.3333] | 0.4413 [0.3840, 0.4973] | -0.1600 [-0.2160, -0.1053] | 0.0010 | 75 |
| Recall@10 | 0.0610 [0.0406, 0.0882] | 0.0935 [0.0685, 0.1254] | -0.0324 [-0.0479, -0.0198] | 0.0010 | 75 |

## φ = exact (secondary: exact MeSH descriptor overlap)

| metric | φ only | zero-shot MPNet text only | φ − MPNet | p | n |
|---|---|---|---|---|---|
| pooled AUC (2 vs 0,1) | 0.6817 [0.6504, 0.7138] | 0.7723 [0.7463, 0.7986] | -0.0906 [-0.1235, -0.0566] | 0.0010 | 75 |
| eligibility AUC (2 vs 1) | 0.5348 [0.5107, 0.5580] | 0.5079 [0.4833, 0.5329] | +0.0268 [-0.0012, +0.0546] | 0.0610 | 75 |
| relevance AUC (1 vs 0) | 0.6911 [0.6578, 0.7251] | 0.8399 [0.8152, 0.8617] | -0.1488 [-0.1808, -0.1167] | 0.0010 | 75 |
| AP | 0.2921 [0.2560, 0.3299] | 0.3823 [0.3401, 0.4255] | -0.0902 [-0.1213, -0.0611] | 0.0010 | 75 |
| MRR | 0.4520 [0.3723, 0.5393] | 0.6802 [0.5980, 0.7677] | -0.2281 [-0.3413, -0.1209] | 0.0010 | 75 |
| nDCG@10 | 0.3849 [0.3347, 0.4355] | 0.5828 [0.5371, 0.6289] | -0.1979 [-0.2545, -0.1470] | 0.0010 | 75 |
| P@10 | 0.2960 [0.2467, 0.3467] | 0.4413 [0.3840, 0.4973] | -0.1453 [-0.2000, -0.0920] | 0.0010 | 75 |
| Recall@10 | 0.0547 [0.0409, 0.0707] | 0.0935 [0.0685, 0.1254] | -0.0388 [-0.0590, -0.0214] | 0.0010 | 75 |

## φ = shuffled (control: hierarchy φ with patient MeSH sets shuffled across patients (stored C2 φ))

| metric | φ only | zero-shot MPNet text only | φ − MPNet | p | n |
|---|---|---|---|---|---|
| pooled AUC (2 vs 0,1) | 0.5226 [0.4976, 0.5478] | 0.7723 [0.7463, 0.7986] | -0.2498 [-0.2796, -0.2199] | 0.0010 | 75 |
| eligibility AUC (2 vs 1) | 0.4984 [0.4757, 0.5207] | 0.5079 [0.4833, 0.5329] | -0.0096 [-0.0456, +0.0261] | 0.6047 | 75 |
| relevance AUC (1 vs 0) | 0.5273 [0.4963, 0.5570] | 0.8399 [0.8152, 0.8617] | -0.3126 [-0.3481, -0.2782] | 0.0010 | 75 |
| AP | 0.1641 [0.1411, 0.1872] | 0.3823 [0.3401, 0.4255] | -0.2182 [-0.2598, -0.1810] | 0.0010 | 75 |
| MRR | 0.1679 [0.1168, 0.2275] | 0.6802 [0.5980, 0.7677] | -0.5123 [-0.6083, -0.4200] | 0.0010 | 75 |
| nDCG@10 | 0.1149 [0.0817, 0.1519] | 0.5828 [0.5371, 0.6289] | -0.4679 [-0.5240, -0.4125] | 0.0010 | 75 |
| P@10 | 0.0947 [0.0653, 0.1280] | 0.4413 [0.3840, 0.4973] | -0.3467 [-0.4080, -0.2880] | 0.0010 | 75 |
| Recall@10 | 0.0146 [0.0092, 0.0205] | 0.0935 [0.0685, 0.1254] | -0.0789 [-0.1106, -0.0542] | 0.0010 | 75 |

## Ties at φ = 0

φ is 0 when either side has no annotation or the annotation sets do not overlap. AUCs give tied pairs half credit (rank average); AP, MRR, nDCG@10, P@10, Recall@10 order tied candidates by their position in the scored file (the paper's stable-sort rule).

| φ | mean share of a query's candidates with φ = 0 | median | min–max | pooled share of pairs | queries with all φ = 0 | mean share of a query's grade-2 candidates with φ = 0 | pooled share by grade (0/1/2) | mean share of candidates in any tie |
|---|---|---|---|---|---|---|---|---|
| hierarchy | 0.098 | 0.067 | 0.008–0.995 | 0.099 | 0 / 75 | 0.072 | 0.112/0.068/0.075 | 0.592 |
| exact | 0.679 | 0.697 | 0.202–1.000 | 0.679 | 2 / 75 | 0.389 | 0.815/0.397/0.391 | 0.990 |

## Tie-order sensitivity of the ranking metrics (primary φ, point levels only)

The same metric function is re-run on the file rows reordered: pessimistic = lower grades first within ties, optimistic = higher grades first, random = mean of five random file orders. AUCs must not move.

**fold_0** (max |ΔAUC| under reordering = 0.0e+00)

| order | AP | MRR | nDCG@10 | P@10 | Recall@10 |
|---|---|---|---|---|---|
| file_order_official | 0.3048 | 0.4019 | 0.2640 | 0.2200 | 0.0228 |
| pessimistic_low_grade_first | 0.2820 | 0.2510 | 0.1680 | 0.1267 | 0.0124 |
| random_file_order_mean_5 | 0.3061 | 0.3524 | 0.2512 | 0.2147 | 0.0212 |
| optimistic_high_grade_first | 0.3372 | 0.5041 | 0.3272 | 0.2733 | 0.0297 |

**fold_1** (max |ΔAUC| under reordering = 0.0e+00)

| order | AP | MRR | nDCG@10 | P@10 | Recall@10 |
|---|---|---|---|---|---|
| file_order_official | 0.2797 | 0.4177 | 0.3828 | 0.2800 | 0.0451 |
| pessimistic_low_grade_first | 0.2525 | 0.2722 | 0.2547 | 0.1533 | 0.0242 |
| random_file_order_mean_5 | 0.2831 | 0.4452 | 0.4051 | 0.2973 | 0.0477 |
| optimistic_high_grade_first | 0.3881 | 0.5900 | 0.5700 | 0.4867 | 0.0870 |

**fold_2** (max |ΔAUC| under reordering = 0.0e+00)

| order | AP | MRR | nDCG@10 | P@10 | Recall@10 |
|---|---|---|---|---|---|
| file_order_official | 0.3112 | 0.4565 | 0.3391 | 0.2400 | 0.0501 |
| pessimistic_low_grade_first | 0.2849 | 0.3550 | 0.2480 | 0.1333 | 0.0266 |
| random_file_order_mean_5 | 0.3179 | 0.4406 | 0.3767 | 0.3000 | 0.0596 |
| optimistic_high_grade_first | 0.3692 | 0.5773 | 0.4845 | 0.4067 | 0.0799 |

**fold_3** (max |ΔAUC| under reordering = 0.0e+00)

| order | AP | MRR | nDCG@10 | P@10 | Recall@10 |
|---|---|---|---|---|---|
| file_order_official | 0.3223 | 0.5730 | 0.4767 | 0.3733 | 0.0576 |
| pessimistic_low_grade_first | 0.2851 | 0.2831 | 0.3322 | 0.2667 | 0.0451 |
| random_file_order_mean_5 | 0.3245 | 0.5380 | 0.4570 | 0.3560 | 0.0548 |
| optimistic_high_grade_first | 0.4215 | 0.7761 | 0.6408 | 0.5333 | 0.0806 |

**fold_4** (max |ΔAUC| under reordering = 0.0e+00)

| order | AP | MRR | nDCG@10 | P@10 | Recall@10 |
|---|---|---|---|---|---|
| file_order_official | 0.3211 | 0.4285 | 0.4057 | 0.2933 | 0.1296 |
| pessimistic_low_grade_first | 0.3034 | 0.3412 | 0.3283 | 0.2133 | 0.1083 |
| random_file_order_mean_5 | 0.3289 | 0.4684 | 0.4303 | 0.3293 | 0.1465 |
| optimistic_high_grade_first | 0.3843 | 0.5935 | 0.5269 | 0.4400 | 0.2026 |

_per fold (each fold's own 15 patients); point levels only_

## Checks

- fused_w1_minus_phi_only_max_abs_per_patient: 0.0
- raw_phi_minus_phi_only_max_abs_per_patient: 2.667520273147428e-05
- raw_phi_minus_phi_only_max_abs_level: 1.7783468486687326e-06

## Exploratory reference (not for the paper)

Earlier exploratory φ-alone macro pooled AUC on TREC-CT 2022: hierarchy 0.696, exact 0.638, shuffled 0.503; within-patient hard AUC 0.511 (<internal-notes>/findings_trials_where_ontology_helps.md L96-122). See summary.md for the comparison.
