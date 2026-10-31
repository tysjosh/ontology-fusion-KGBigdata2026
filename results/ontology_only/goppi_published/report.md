# Ontology-only ranking: proteins, published split (cohort A)

**POST HOC: ontology-only ranking (score = φ alone, the w = 1 end of the fusion, no text); not preregistered; descriptive, uncorrected**

- Score: φ(anchor, partner) alone, under the AZ fusion's per-anchor z (a monotone map of φ within each anchor, identical to the fused score at w = 1); no text, no fitted weight.
- Test file: A/all test; 1396 anchors.
- Bootstrap: B = 2000, fc.Draws([31415, 1], 19, 1396, 2000, strata=fractions, extra_models=15).zero_shot(). identical anchor draws to the paper's zero-shot rows; φ-only and MPNet share them (paired).
- Metric functions: go_ppi_domain.fusion_confirm.anchor_metrics (epf.rank_auc, rank-average ties; epf.ranking_metrics, ties in file order); fc.summarize.
- Levels are means over defined queries with 95% bootstrap CIs; "φ − MPNet" is the paired per-query difference φ-only minus zero-shot MPNet text-only (same draws). p is the two-sided bootstrap p of that difference.

## φ = X (primary: exact GO-BP term Jaccard, pruned annotations (AZ-X φ))

| metric | φ only | zero-shot MPNet text only | φ − MPNet | p | n |
|---|---|---|---|---|---|
| pooled AUC (2 vs 0,1) | 0.7514 [0.7340, 0.7666] | 0.8297 [0.8125, 0.8466] | -0.0784 [-0.0977, -0.0589] | 0.0010 | 735 |
| hard AUC (2 vs 1) | 0.7314 [0.7128, 0.7484] | 0.7753 [0.7544, 0.7950] | -0.0439 [-0.0659, -0.0225] | 0.0010 | 729 |
| easy AUC (2 vs 0) | 0.7672 [0.7507, 0.7824] | 0.8771 [0.8608, 0.8933] | -0.1099 [-0.1299, -0.0910] | 0.0010 | 735 |
| weak-vs-none AUC (1 vs 0) | 0.5513 [0.5467, 0.5557] | 0.7008 [0.6910, 0.7096] | -0.1495 [-0.1587, -0.1397] | 0.0010 | 1381 |
| AP | 0.5808 [0.5531, 0.6060] | 0.6456 [0.6207, 0.6691] | -0.0648 [-0.0930, -0.0372] | 0.0010 | 735 |
| MRR | 0.6342 [0.6046, 0.6617] | 0.6919 [0.6652, 0.7166] | -0.0577 [-0.0869, -0.0292] | 0.0010 | 735 |
| nDCG@10 | 0.6665 [0.6567, 0.6764] | 0.7683 [0.7592, 0.7771] | -0.1018 [-0.1135, -0.0907] | 0.0010 | 1387 |
| P@10 | 0.0671 [0.0624, 0.0716] | 0.0747 [0.0699, 0.0794] | -0.0076 [-0.0101, -0.0052] | 0.0010 | 1396 |

## φ = P (secondary: simGIC (information-content-weighted hierarchy overlap), pruned annotations)

| metric | φ only | zero-shot MPNet text only | φ − MPNet | p | n |
|---|---|---|---|---|---|
| pooled AUC (2 vs 0,1) | 0.8105 [0.7930, 0.8276] | 0.8297 [0.8125, 0.8466] | -0.0192 [-0.0387, +0.0002] | 0.0540 | 735 |
| hard AUC (2 vs 1) | 0.7600 [0.7391, 0.7802] | 0.7753 [0.7544, 0.7950] | -0.0153 [-0.0380, +0.0083] | 0.2029 | 729 |
| easy AUC (2 vs 0) | 0.8554 [0.8386, 0.8718] | 0.8771 [0.8608, 0.8933] | -0.0217 [-0.0403, -0.0015] | 0.0380 | 735 |
| weak-vs-none AUC (1 vs 0) | 0.6618 [0.6523, 0.6712] | 0.7008 [0.6910, 0.7096] | -0.0390 [-0.0501, -0.0274] | 0.0010 | 1381 |
| AP | 0.6055 [0.5802, 0.6320] | 0.6456 [0.6207, 0.6691] | -0.0401 [-0.0669, -0.0128] | 0.0030 | 735 |
| MRR | 0.6461 [0.6185, 0.6741] | 0.6919 [0.6652, 0.7166] | -0.0459 [-0.0741, -0.0173] | 0.0020 | 735 |
| nDCG@10 | 0.7382 [0.7291, 0.7470] | 0.7683 [0.7592, 0.7771] | -0.0301 [-0.0400, -0.0204] | 0.0010 | 1387 |
| P@10 | 0.0746 [0.0700, 0.0795] | 0.0747 [0.0699, 0.0794] | -0.0001 [-0.0019, +0.0019] | 0.9035 | 1396 |

## φ = S (control: X with anchor annotations shuffled across anchors (stored C2 φ))

| metric | φ only | zero-shot MPNet text only | φ − MPNet | p | n |
|---|---|---|---|---|---|
| pooled AUC (2 vs 0,1) | 0.5203 [0.5118, 0.5293] | 0.8297 [0.8125, 0.8466] | -0.3095 [-0.3277, -0.2904] | 0.0010 | 735 |
| hard AUC (2 vs 1) | 0.5157 [0.5067, 0.5245] | 0.7753 [0.7544, 0.7950] | -0.2596 [-0.2808, -0.2373] | 0.0010 | 729 |
| easy AUC (2 vs 0) | 0.5244 [0.5158, 0.5340] | 0.8771 [0.8608, 0.8933] | -0.3527 [-0.3704, -0.3343] | 0.0010 | 735 |
| weak-vs-none AUC (1 vs 0) | 0.5100 [0.5070, 0.5132] | 0.7008 [0.6910, 0.7096] | -0.1908 [-0.1999, -0.1808] | 0.0010 | 1381 |
| AP | 0.2565 [0.2404, 0.2736] | 0.6456 [0.6207, 0.6691] | -0.3891 [-0.4171, -0.3597] | 0.0010 | 735 |
| MRR | 0.2849 [0.2649, 0.3058] | 0.6919 [0.6652, 0.7166] | -0.4070 [-0.4378, -0.3753] | 0.0010 | 735 |
| nDCG@10 | 0.5512 [0.5419, 0.5606] | 0.7683 [0.7592, 0.7771] | -0.2171 [-0.2294, -0.2044] | 0.0010 | 1387 |
| P@10 | 0.0511 [0.0474, 0.0549] | 0.0747 [0.0699, 0.0794] | -0.0236 [-0.0265, -0.0205] | 0.0010 | 1396 |

## Ties at φ = 0

φ is 0 when either side has no annotation or the annotation sets do not overlap. AUCs give tied pairs half credit (rank average); AP, MRR, nDCG@10, P@10 order tied candidates by their position in the scored file (the paper's stable-sort rule).

| φ | mean share of a query's candidates with φ = 0 | median | min–max | pooled share of pairs | queries with all φ = 0 | mean share of a query's grade-2 candidates with φ = 0 | pooled share by grade (0/1/2) | mean share of candidates in any tie |
|---|---|---|---|---|---|---|---|---|
| X | 0.905 | 0.933 | 0.273–1.000 | 0.904 | 494 / 1396 | 0.446 | 0.976/0.878/0.441 | 0.911 |
| P | 0.159 | 0.111 | 0.000–1.000 | 0.158 | 42 / 1396 | 0.055 | 0.196/0.128/0.044 | 0.147 |

## Tie-order sensitivity of the ranking metrics (primary φ, point levels only)

The same metric function is re-run on the file rows reordered: pessimistic = lower grades first within ties, optimistic = higher grades first, random = mean of five random file orders. AUCs must not move.

**whole test file** (max |ΔAUC| under reordering = 0.0e+00)

| order | AP | MRR | nDCG@10 | P@10 |
|---|---|---|---|---|
| file_order_official | 0.5808 | 0.6342 | 0.6665 | 0.0671 |
| pessimistic_low_grade_first | 0.5197 | 0.5780 | 0.4058 | 0.0485 |
| random_file_order_mean_5 | 0.5816 | 0.6351 | 0.6646 | 0.0677 |
| optimistic_high_grade_first | 0.8264 | 0.8358 | 0.9568 | 0.0834 |

## Checks

- fused_w1_minus_phi_only_max_abs_per_anchor: 0.0
- raw_phi_minus_phi_only_max_abs_per_anchor: 0.0
- raw_phi_minus_phi_only_max_abs_level: 0.0
