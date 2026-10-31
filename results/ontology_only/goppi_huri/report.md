# Ontology-only ranking: proteins, HuRI (literature-independent labels)

**POST HOC: ontology-only ranking (score = φ alone, the w = 1 end of the fusion, no text); not preregistered; descriptive, uncorrected**

- Score: φ(anchor, partner) alone, under the AZ fusion's per-anchor z (a monotone map of φ within each anchor, identical to the fused score at w = 1); no text, no fitted weight.
- Test file: huri/all test (not test_g1u); 768 anchors.
- Bootstrap: B = 2000, fc.Draws([31415, 3], 19, 768, 2000).zero_shot(). identical anchor draws to the paper's zero-shot rows; φ-only and MPNet share them (paired).
- Metric functions: go_ppi_domain.fusion_confirm.anchor_metrics (epf.rank_auc, rank-average ties; epf.ranking_metrics, ties in file order); fc.summarize.
- Levels are means over defined queries with 95% bootstrap CIs; "φ − MPNet" is the paired per-query difference φ-only minus zero-shot MPNet text-only (same draws). p is the two-sided bootstrap p of that difference.

## φ = X (primary: exact GO-BP term Jaccard, pruned annotations (AZ-X φ))

| metric | φ only | zero-shot MPNet text only | φ − MPNet | p | n |
|---|---|---|---|---|---|
| pooled AUC (2 vs 0,1) | 0.5180 [0.5111, 0.5257] | 0.5803 [0.5625, 0.5994] | -0.0623 [-0.0805, -0.0443] | 0.0010 | 768 |
| hard AUC (2 vs 1) | 0.4871 [0.4712, 0.5035] | 0.4303 [0.3972, 0.4659] | +0.0568 [+0.0223, +0.0887] | 0.0010 | 395 |
| easy AUC (2 vs 0) | 0.5219 [0.5148, 0.5296] | 0.5963 [0.5783, 0.6154] | -0.0744 [-0.0926, -0.0562] | 0.0010 | 768 |
| weak-vs-none AUC (1 vs 0) | 0.5476 [0.5367, 0.5594] | 0.6906 [0.6696, 0.7095] | -0.1429 [-0.1626, -0.1226] | 0.0010 | 395 |
| AP | 0.2840 [0.2681, 0.3006] | 0.3382 [0.3203, 0.3575] | -0.0541 [-0.0756, -0.0349] | 0.0010 | 768 |
| MRR | 0.3500 [0.3266, 0.3738] | 0.4101 [0.3855, 0.4356] | -0.0600 [-0.0900, -0.0322] | 0.0010 | 768 |
| nDCG@10 | 0.3688 [0.3520, 0.3848] | 0.4478 [0.4304, 0.4654] | -0.0790 [-0.0995, -0.0596] | 0.0010 | 768 |
| P@10 | 0.1414 [0.1320, 0.1510] | 0.1599 [0.1496, 0.1699] | -0.0185 [-0.0262, -0.0103] | 0.0010 | 768 |

## φ = P (secondary: simGIC (information-content-weighted hierarchy overlap), pruned annotations)

| metric | φ only | zero-shot MPNet text only | φ − MPNet | p | n |
|---|---|---|---|---|---|
| pooled AUC (2 vs 0,1) | 0.5538 [0.5386, 0.5696] | 0.5803 [0.5625, 0.5994] | -0.0265 [-0.0461, -0.0068] | 0.0090 | 768 |
| hard AUC (2 vs 1) | 0.4359 [0.4068, 0.4689] | 0.4303 [0.3972, 0.4659] | +0.0056 [-0.0319, +0.0457] | 0.8056 | 395 |
| easy AUC (2 vs 0) | 0.5649 [0.5495, 0.5810] | 0.5963 [0.5783, 0.6154] | -0.0314 [-0.0522, -0.0119] | 0.0070 | 768 |
| weak-vs-none AUC (1 vs 0) | 0.6395 [0.6165, 0.6607] | 0.6906 [0.6696, 0.7095] | -0.0510 [-0.0766, -0.0253] | 0.0010 | 395 |
| AP | 0.3058 [0.2899, 0.3222] | 0.3382 [0.3203, 0.3575] | -0.0323 [-0.0511, -0.0137] | 0.0020 | 768 |
| MRR | 0.3857 [0.3613, 0.4101] | 0.4101 [0.3855, 0.4356] | -0.0243 [-0.0504, +0.0003] | 0.0550 | 768 |
| nDCG@10 | 0.4155 [0.4001, 0.4308] | 0.4478 [0.4304, 0.4654] | -0.0323 [-0.0502, -0.0148] | 0.0010 | 768 |
| P@10 | 0.1534 [0.1435, 0.1633] | 0.1599 [0.1496, 0.1699] | -0.0065 [-0.0141, +0.0010] | 0.0950 | 768 |

## φ = S (control: X with anchor annotations shuffled across anchors (stored C2 φ))

| metric | φ only | zero-shot MPNet text only | φ − MPNet | p | n |
|---|---|---|---|---|---|
| pooled AUC (2 vs 0,1) | 0.5028 [0.4974, 0.5086] | 0.5803 [0.5625, 0.5994] | -0.0775 [-0.0966, -0.0591] | 0.0010 | 768 |
| hard AUC (2 vs 1) | 0.4969 [0.4878, 0.5068] | 0.4303 [0.3972, 0.4659] | +0.0666 [+0.0304, +0.1001] | 0.0010 | 395 |
| easy AUC (2 vs 0) | 0.5030 [0.4976, 0.5089] | 0.5963 [0.5783, 0.6154] | -0.0933 [-0.1121, -0.0747] | 0.0010 | 768 |
| weak-vs-none AUC (1 vs 0) | 0.5041 [0.4971, 0.5116] | 0.6906 [0.6696, 0.7095] | -0.1865 [-0.2068, -0.1648] | 0.0010 | 395 |
| AP | 0.2579 [0.2433, 0.2723] | 0.3382 [0.3203, 0.3575] | -0.0802 [-0.1032, -0.0593] | 0.0010 | 768 |
| MRR | 0.3057 [0.2850, 0.3271] | 0.4101 [0.3855, 0.4356] | -0.1043 [-0.1352, -0.0756] | 0.0010 | 768 |
| nDCG@10 | 0.3339 [0.3185, 0.3491] | 0.4478 [0.4304, 0.4654] | -0.1139 [-0.1348, -0.0933] | 0.0010 | 768 |
| P@10 | 0.1361 [0.1271, 0.1457] | 0.1599 [0.1496, 0.1699] | -0.0238 [-0.0322, -0.0151] | 0.0010 | 768 |

## Ties at φ = 0

φ is 0 when either side has no annotation or the annotation sets do not overlap. AUCs give tied pairs half credit (rank average); AP, MRR, nDCG@10, P@10 order tied candidates by their position in the scored file (the paper's stable-sort rule).

| φ | mean share of a query's candidates with φ = 0 | median | min–max | pooled share of pairs | queries with all φ = 0 | mean share of a query's grade-2 candidates with φ = 0 | pooled share by grade (0/1/2) | mean share of candidates in any tie |
|---|---|---|---|---|---|---|---|---|
| X | 0.961 | 1.000 | 0.250–1.000 | 0.959 | 468 / 768 | 0.931 | 0.972/0.876/0.940 | 0.965 |
| P | 0.236 | 0.107 | 0.000–1.000 | 0.233 | 64 / 768 | 0.228 | 0.242/0.118/0.244 | 0.241 |

## Tie-order sensitivity of the ranking metrics (primary φ, point levels only)

The same metric function is re-run on the file rows reordered: pessimistic = lower grades first within ties, optimistic = higher grades first, random = mean of five random file orders. AUCs must not move.

**whole test file** (max |ΔAUC| under reordering = 0.0e+00)

| order | AP | MRR | nDCG@10 | P@10 |
|---|---|---|---|---|
| file_order_official | 0.2840 | 0.3500 | 0.3688 | 0.1414 |
| pessimistic_low_grade_first | 0.1532 | 0.1746 | 0.1228 | 0.0306 |
| random_file_order_mean_5 | 0.2856 | 0.3554 | 0.3677 | 0.1396 |
| optimistic_high_grade_first | 0.8515 | 0.8336 | 0.9112 | 0.3051 |

## Checks

- fused_w1_minus_phi_only_max_abs_per_anchor: 0.0
- raw_phi_minus_phi_only_max_abs_per_anchor: 0.0
- raw_phi_minus_phi_only_max_abs_level: 0.0
