# Ontology-only ranking: proteins, protein-disjoint replication (Bclean, 5 folds)

**POST HOC: ontology-only ranking (score = φ alone, the w = 1 end of the fusion, no text); not preregistered; descriptive, uncorrected**

- Score: φ(anchor, partner) alone, under the AZ fusion's per-anchor z (a monotone map of φ within each anchor, identical to the fused score at w = 1); no text, no fitted weight.
- Test file: B/fold_0..4 test, restricted to the 4,942 Bclean anchors; 4942 anchors.
- Bootstrap: B = 2000, fc.Draws([31415, 2], 3, 4942, 2000).zero_shot(). identical anchor draws to the paper's zero-shot rows; φ-only and MPNet share them (paired).
- Metric functions: go_ppi_domain.fusion_confirm.anchor_metrics (epf.rank_auc, rank-average ties; epf.ranking_metrics, ties in file order); fc.summarize.
- Levels are means over defined queries with 95% bootstrap CIs; "φ − MPNet" is the paired per-query difference φ-only minus zero-shot MPNet text-only (same draws). p is the two-sided bootstrap p of that difference.

## φ = X (primary: exact GO-BP term Jaccard, pruned annotations (AZ-X φ))

| metric | φ only | zero-shot MPNet text only | φ − MPNet | p | n |
|---|---|---|---|---|---|
| pooled AUC (2 vs 0,1) | 0.7602 [0.7515, 0.7693] | 0.8490 [0.8404, 0.8572] | -0.0888 [-0.0982, -0.0788] | 0.0010 | 2691 |
| hard AUC (2 vs 1) | 0.7395 [0.7302, 0.7492] | 0.8000 [0.7898, 0.8099] | -0.0605 [-0.0708, -0.0495] | 0.0010 | 2669 |
| easy AUC (2 vs 0) | 0.7795 [0.7712, 0.7885] | 0.8956 [0.8876, 0.9035] | -0.1161 [-0.1256, -0.1063] | 0.0010 | 2691 |
| weak-vs-none AUC (1 vs 0) | 0.5577 [0.5551, 0.5602] | 0.7084 [0.7036, 0.7134] | -0.1507 [-0.1557, -0.1456] | 0.0010 | 4887 |
| AP | 0.5969 [0.5832, 0.6110] | 0.6724 [0.6587, 0.6853] | -0.0755 [-0.0900, -0.0605] | 0.0010 | 2691 |
| MRR | 0.6510 [0.6365, 0.6662] | 0.7146 [0.7004, 0.7284] | -0.0635 [-0.0782, -0.0477] | 0.0010 | 2691 |
| nDCG@10 | 0.6742 [0.6691, 0.6799] | 0.7777 [0.7731, 0.7820] | -0.1035 [-0.1089, -0.0977] | 0.0010 | 4909 |
| P@10 | 0.0730 [0.0704, 0.0757] | 0.0816 [0.0788, 0.0845] | -0.0086 [-0.0098, -0.0074] | 0.0010 | 4942 |

## φ = P (secondary: simGIC (information-content-weighted hierarchy overlap), pruned annotations)

| metric | φ only | zero-shot MPNet text only | φ − MPNet | p | n |
|---|---|---|---|---|---|
| pooled AUC (2 vs 0,1) | 0.8188 [0.8098, 0.8275] | 0.8490 [0.8404, 0.8572] | -0.0302 [-0.0391, -0.0204] | 0.0010 | 2691 |
| hard AUC (2 vs 1) | 0.7700 [0.7595, 0.7805] | 0.8000 [0.7898, 0.8099] | -0.0300 [-0.0412, -0.0180] | 0.0010 | 2669 |
| easy AUC (2 vs 0) | 0.8649 [0.8565, 0.8735] | 0.8956 [0.8876, 0.9035] | -0.0307 [-0.0393, -0.0205] | 0.0010 | 2691 |
| weak-vs-none AUC (1 vs 0) | 0.6726 [0.6678, 0.6776] | 0.7084 [0.7036, 0.7134] | -0.0358 [-0.0411, -0.0303] | 0.0010 | 4887 |
| AP | 0.6193 [0.6058, 0.6328] | 0.6724 [0.6587, 0.6853] | -0.0531 [-0.0669, -0.0388] | 0.0010 | 2691 |
| MRR | 0.6614 [0.6477, 0.6759] | 0.7146 [0.7004, 0.7284] | -0.0531 [-0.0672, -0.0374] | 0.0010 | 2691 |
| nDCG@10 | 0.7480 [0.7434, 0.7527] | 0.7777 [0.7731, 0.7820] | -0.0297 [-0.0341, -0.0248] | 0.0010 | 4909 |
| P@10 | 0.0801 [0.0773, 0.0830] | 0.0816 [0.0788, 0.0845] | -0.0015 [-0.0025, -0.0004] | 0.0050 | 4942 |

## φ = S (control: X with anchor annotations shuffled across anchors (stored C2 φ))

| metric | φ only | zero-shot MPNet text only | φ − MPNet | p | n |
|---|---|---|---|---|---|
| pooled AUC (2 vs 0,1) | 0.5140 [0.5100, 0.5185] | 0.8490 [0.8404, 0.8572] | -0.3350 [-0.3438, -0.3255] | 0.0010 | 2691 |
| hard AUC (2 vs 1) | 0.5065 [0.5024, 0.5112] | 0.8000 [0.7898, 0.8099] | -0.2935 [-0.3041, -0.2821] | 0.0010 | 2669 |
| easy AUC (2 vs 0) | 0.5213 [0.5171, 0.5261] | 0.8956 [0.8876, 0.9035] | -0.3743 [-0.3832, -0.3650] | 0.0010 | 2691 |
| weak-vs-none AUC (1 vs 0) | 0.5134 [0.5116, 0.5152] | 0.7084 [0.7036, 0.7134] | -0.1950 [-0.2002, -0.1898] | 0.0010 | 4887 |
| AP | 0.2547 [0.2465, 0.2637] | 0.6724 [0.6587, 0.6853] | -0.4176 [-0.4323, -0.4023] | 0.0010 | 2691 |
| MRR | 0.2816 [0.2716, 0.2924] | 0.7146 [0.7004, 0.7284] | -0.4329 [-0.4496, -0.4158] | 0.0010 | 2691 |
| nDCG@10 | 0.5510 [0.5458, 0.5562] | 0.7777 [0.7731, 0.7820] | -0.2267 [-0.2328, -0.2201] | 0.0010 | 4909 |
| P@10 | 0.0546 [0.0525, 0.0568] | 0.0816 [0.0788, 0.0845] | -0.0270 [-0.0286, -0.0253] | 0.0010 | 4942 |

## Ties at φ = 0

φ is 0 when either side has no annotation or the annotation sets do not overlap. AUCs give tied pairs half credit (rank average); AP, MRR, nDCG@10, P@10 order tied candidates by their position in the scored file (the paper's stable-sort rule).

| φ | mean share of a query's candidates with φ = 0 | median | min–max | pooled share of pairs | queries with all φ = 0 | mean share of a query's grade-2 candidates with φ = 0 | pooled share by grade (0/1/2) | mean share of candidates in any tie |
|---|---|---|---|---|---|---|---|---|
| X | 0.892 | 0.923 | 0.333–1.000 | 0.890 | 1594 / 4942 | 0.423 | 0.974/0.858/0.408 | 0.901 |
| P | 0.149 | 0.100 | 0.000–1.000 | 0.148 | 143 / 4942 | 0.054 | 0.186/0.120/0.051 | 0.136 |

## Tie-order sensitivity of the ranking metrics (primary φ, point levels only)

The same metric function is re-run on the file rows reordered: pessimistic = lower grades first within ties, optimistic = higher grades first, random = mean of five random file orders. AUCs must not move.

**fold_0** (max |ΔAUC| under reordering = 0.0e+00)

| order | AP | MRR | nDCG@10 | P@10 |
|---|---|---|---|---|
| file_order_official | 0.5905 | 0.6361 | 0.6711 | 0.0739 |
| pessimistic_low_grade_first | 0.5344 | 0.5847 | 0.4280 | 0.0535 |
| random_file_order_mean_5 | 0.5945 | 0.6434 | 0.6740 | 0.0745 |
| optimistic_high_grade_first | 0.8216 | 0.8284 | 0.9533 | 0.0912 |

**fold_1** (max |ΔAUC| under reordering = 0.0e+00)

| order | AP | MRR | nDCG@10 | P@10 |
|---|---|---|---|---|
| file_order_official | 0.5805 | 0.6428 | 0.6668 | 0.0694 |
| pessimistic_low_grade_first | 0.5155 | 0.5795 | 0.4082 | 0.0500 |
| random_file_order_mean_5 | 0.5734 | 0.6338 | 0.6647 | 0.0696 |
| optimistic_high_grade_first | 0.8222 | 0.8373 | 0.9546 | 0.0875 |

**fold_2** (max |ΔAUC| under reordering = 0.0e+00)

| order | AP | MRR | nDCG@10 | P@10 |
|---|---|---|---|---|
| file_order_official | 0.5685 | 0.6193 | 0.6705 | 0.0760 |
| pessimistic_low_grade_first | 0.5096 | 0.5631 | 0.4195 | 0.0552 |
| random_file_order_mean_5 | 0.5668 | 0.6199 | 0.6703 | 0.0758 |
| optimistic_high_grade_first | 0.7964 | 0.8127 | 0.9494 | 0.0939 |

**fold_3** (max |ΔAUC| under reordering = 0.0e+00)

| order | AP | MRR | nDCG@10 | P@10 |
|---|---|---|---|---|
| file_order_official | 0.6551 | 0.7099 | 0.6878 | 0.0704 |
| pessimistic_low_grade_first | 0.6013 | 0.6646 | 0.4373 | 0.0559 |
| random_file_order_mean_5 | 0.6524 | 0.7078 | 0.6828 | 0.0698 |
| optimistic_high_grade_first | 0.8500 | 0.8688 | 0.9604 | 0.0817 |

**fold_4** (max |ΔAUC| under reordering = 0.0e+00)

| order | AP | MRR | nDCG@10 | P@10 |
|---|---|---|---|---|
| file_order_official | 0.5941 | 0.6518 | 0.6730 | 0.0775 |
| pessimistic_low_grade_first | 0.5419 | 0.6063 | 0.4363 | 0.0577 |
| random_file_order_mean_5 | 0.5957 | 0.6534 | 0.6759 | 0.0780 |
| optimistic_high_grade_first | 0.8096 | 0.8241 | 0.9497 | 0.0948 |

_per fold over all test anchors of the fold (Bclean is a subset); point levels only_

## Checks

- fused_w1_minus_phi_only_max_abs_per_anchor: 0.0
- raw_phi_minus_phi_only_max_abs_per_anchor: 0.0
- raw_phi_minus_phi_only_max_abs_level: 0.0
