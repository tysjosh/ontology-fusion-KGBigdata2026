# Ontology-only ranking baseline: summary

**POST HOC: ontology-only ranking (score = φ alone, the w = 1 end of the fusion, no text); not preregistered; descriptive, uncorrected**

Every candidate is ranked by the ontology similarity φ(q, c) alone, under the fusion's own normalisation (proteins: per-anchor z; trials: validation-file global z). Both are monotone maps of φ, so the ranking is φ's ranking, and it equals the fused score at w = 1. No text is used and no weight is fitted. Each test file was scored with the paper's per-query metric functions and the paper's query-level bootstrap (B = 2000, the zero-shot MPNet draws), so every "φ − MPNet" CI is paired.

## Gate (run before any test scoring)

- φ reproduction, proteins (cohort-A validation file, 5587 pairs, recomputed from the record GO annotations with the confirmed matcher): max |diff| φ_X = 0.0e+00, φ_P = 0.0e+00; file sha256 and pair order equal the stored export; the local copies of the A/all score files have the same sha256 as the confirmed Hugging Face export. Pass: True.
- φ reproduction, trials (TREC-CT 2022 validation file, 3108 pairs, recomputed from the record MeSH sets with the confirmed matchers): max |diff| hierarchy = 0.0e+00, exact = 0.0e+00. Pass: True.
- Metric functions, trials: zero-shot MPNet text-only pooled AUC on TREC-CT 2022 reproduced 0.7951585236825203 vs stored 0.7951585236825203 (exact; Table III 0.795). Zero-shot primary Δ pooled AUC reproduced the confirmed analysis.json exactly (0.011882, same 95% CI and p), which also checks the bootstrap draws.
- Metric functions, proteins: zero-shot MPNet text-only pooled AUC on cohort A reproduced 0.8297150875850435 vs stored 0.8297150875850435 (exact; Table II 0.830). Zero-shot AZ-X Δ pooled AUC reproduced the confirmed analysis.json exactly (0.029509, same 95% CI and p; w = 0.4).

## Headline (primary φ: proteins exact GO-BP Jaccard X; trials hierarchy MeSH)

| cohort | pooled AUC | hard AUC | AP | φ − MPNet pooled AUC | φ − MPNet AP | φ = 0 share (mean over queries) |
|---|---|---|---|---|---|---|
| Proteins, published split (A, 1,396 anchors) | 0.751 [0.734, 0.767] | 0.731 [0.713, 0.748] | 0.581 [0.553, 0.606] | -0.078 [-0.098, -0.059] | -0.065 [-0.093, -0.037] | 0.905 |
| Proteins, protein-disjoint (Bclean, 4,942 anchors, 5 folds) | 0.760 [0.751, 0.769] | 0.740 [0.730, 0.749] | 0.597 [0.583, 0.611] | -0.089 [-0.098, -0.079] | -0.075 [-0.090, -0.060] | 0.892 |
| Proteins, HuRI (768 anchors) | 0.518 [0.511, 0.526] | 0.487 [0.471, 0.503] | 0.284 [0.268, 0.301] | -0.062 [-0.080, -0.044] | -0.054 [-0.076, -0.035] | 0.961 |
| Trials, TREC-CT 2022 (50 patients) | 0.696 [0.652, 0.740] | 0.529 [0.493, 0.564] | 0.247 [0.198, 0.301] | -0.099 [-0.147, -0.053] | -0.118 [-0.164, -0.077] | 0.181 |
| Trials, TREC-CT 2021 5-fold CV (75 patients) | 0.712 [0.680, 0.744] | 0.541 [0.519, 0.565] | 0.308 [0.270, 0.345] | -0.060 [-0.091, -0.029] | -0.074 [-0.105, -0.047] | 0.098 |

Hard AUC: proteins grade 2 vs 1; trials eligibility (eligible vs excluded).

## Proteins: φ = X (primary: exact GO-BP term Jaccard, pruned annotations (AZ-X φ)), all table metrics

| cohort | pooled AUC (2 vs 0,1) | hard AUC (2 vs 1) | easy AUC (2 vs 0) | weak-vs-none AUC (1 vs 0) | AP | MRR | nDCG@10 | P@10 |
|---|---|---|---|---|---|---|---|---|
| Proteins, published split (A, 1,396 anchors) | 0.751 [0.734, 0.767] | 0.731 [0.713, 0.748] | 0.767 [0.751, 0.782] | 0.551 [0.547, 0.556] | 0.581 [0.553, 0.606] | 0.634 [0.605, 0.662] | 0.666 [0.657, 0.676] | 0.067 [0.062, 0.072] |
| Proteins, protein-disjoint (Bclean, 4,942 anchors, 5 folds) | 0.760 [0.751, 0.769] | 0.740 [0.730, 0.749] | 0.780 [0.771, 0.788] | 0.558 [0.555, 0.560] | 0.597 [0.583, 0.611] | 0.651 [0.637, 0.666] | 0.674 [0.669, 0.680] | 0.073 [0.070, 0.076] |
| Proteins, HuRI (768 anchors) | 0.518 [0.511, 0.526] | 0.487 [0.471, 0.503] | 0.522 [0.515, 0.530] | 0.548 [0.537, 0.559] | 0.284 [0.268, 0.301] | 0.350 [0.327, 0.374] | 0.369 [0.352, 0.385] | 0.141 [0.132, 0.151] |
| Proteins, published split (A, 1,396 anchors): φ − MPNet | -0.078 [-0.098, -0.059] | -0.044 [-0.066, -0.023] | -0.110 [-0.130, -0.091] | -0.149 [-0.159, -0.140] | -0.065 [-0.093, -0.037] | -0.058 [-0.087, -0.029] | -0.102 [-0.113, -0.091] | -0.008 [-0.010, -0.005] |
| Proteins, protein-disjoint (Bclean, 4,942 anchors, 5 folds): φ − MPNet | -0.089 [-0.098, -0.079] | -0.060 [-0.071, -0.049] | -0.116 [-0.126, -0.106] | -0.151 [-0.156, -0.146] | -0.075 [-0.090, -0.060] | -0.064 [-0.078, -0.048] | -0.104 [-0.109, -0.098] | -0.009 [-0.010, -0.007] |
| Proteins, HuRI (768 anchors): φ − MPNet | -0.062 [-0.080, -0.044] | +0.057 [+0.022, +0.089] | -0.074 [-0.093, -0.056] | -0.143 [-0.163, -0.123] | -0.054 [-0.076, -0.035] | -0.060 [-0.090, -0.032] | -0.079 [-0.099, -0.060] | -0.018 [-0.026, -0.010] |

## Proteins: φ = P (secondary: simGIC (information-content-weighted hierarchy overlap), pruned annotations), all table metrics

| cohort | pooled AUC (2 vs 0,1) | hard AUC (2 vs 1) | easy AUC (2 vs 0) | weak-vs-none AUC (1 vs 0) | AP | MRR | nDCG@10 | P@10 |
|---|---|---|---|---|---|---|---|---|
| Proteins, published split (A, 1,396 anchors) | 0.811 [0.793, 0.828] | 0.760 [0.739, 0.780] | 0.855 [0.839, 0.872] | 0.662 [0.652, 0.671] | 0.606 [0.580, 0.632] | 0.646 [0.619, 0.674] | 0.738 [0.729, 0.747] | 0.075 [0.070, 0.080] |
| Proteins, protein-disjoint (Bclean, 4,942 anchors, 5 folds) | 0.819 [0.810, 0.828] | 0.770 [0.760, 0.780] | 0.865 [0.856, 0.873] | 0.673 [0.668, 0.678] | 0.619 [0.606, 0.633] | 0.661 [0.648, 0.676] | 0.748 [0.743, 0.753] | 0.080 [0.077, 0.083] |
| Proteins, HuRI (768 anchors) | 0.554 [0.539, 0.570] | 0.436 [0.407, 0.469] | 0.565 [0.549, 0.581] | 0.640 [0.617, 0.661] | 0.306 [0.290, 0.322] | 0.386 [0.361, 0.410] | 0.416 [0.400, 0.431] | 0.153 [0.143, 0.163] |
| Proteins, published split (A, 1,396 anchors): φ − MPNet | -0.019 [-0.039, +0.000] | -0.015 [-0.038, +0.008] | -0.022 [-0.040, -0.001] | -0.039 [-0.050, -0.027] | -0.040 [-0.067, -0.013] | -0.046 [-0.074, -0.017] | -0.030 [-0.040, -0.020] | -0.000 [-0.002, +0.002] |
| Proteins, protein-disjoint (Bclean, 4,942 anchors, 5 folds): φ − MPNet | -0.030 [-0.039, -0.020] | -0.030 [-0.041, -0.018] | -0.031 [-0.039, -0.021] | -0.036 [-0.041, -0.030] | -0.053 [-0.067, -0.039] | -0.053 [-0.067, -0.037] | -0.030 [-0.034, -0.025] | -0.001 [-0.003, -0.000] |
| Proteins, HuRI (768 anchors): φ − MPNet | -0.026 [-0.046, -0.007] | +0.006 [-0.032, +0.046] | -0.031 [-0.052, -0.012] | -0.051 [-0.077, -0.025] | -0.032 [-0.051, -0.014] | -0.024 [-0.050, +0.000] | -0.032 [-0.050, -0.015] | -0.007 [-0.014, +0.001] |

## Proteins: φ = S (control: X with anchor annotations shuffled across anchors (stored C2 φ)), all table metrics

| cohort | pooled AUC (2 vs 0,1) | hard AUC (2 vs 1) | easy AUC (2 vs 0) | weak-vs-none AUC (1 vs 0) | AP | MRR | nDCG@10 | P@10 |
|---|---|---|---|---|---|---|---|---|
| Proteins, published split (A, 1,396 anchors) | 0.520 [0.512, 0.529] | 0.516 [0.507, 0.525] | 0.524 [0.516, 0.534] | 0.510 [0.507, 0.513] | 0.257 [0.240, 0.274] | 0.285 [0.265, 0.306] | 0.551 [0.542, 0.561] | 0.051 [0.047, 0.055] |
| Proteins, protein-disjoint (Bclean, 4,942 anchors, 5 folds) | 0.514 [0.510, 0.519] | 0.507 [0.502, 0.511] | 0.521 [0.517, 0.526] | 0.513 [0.512, 0.515] | 0.255 [0.247, 0.264] | 0.282 [0.272, 0.292] | 0.551 [0.546, 0.556] | 0.055 [0.053, 0.057] |
| Proteins, HuRI (768 anchors) | 0.503 [0.497, 0.509] | 0.497 [0.488, 0.507] | 0.503 [0.498, 0.509] | 0.504 [0.497, 0.512] | 0.258 [0.243, 0.272] | 0.306 [0.285, 0.327] | 0.334 [0.318, 0.349] | 0.136 [0.127, 0.146] |
| Proteins, published split (A, 1,396 anchors): φ − MPNet | -0.309 [-0.328, -0.290] | -0.260 [-0.281, -0.237] | -0.353 [-0.370, -0.334] | -0.191 [-0.200, -0.181] | -0.389 [-0.417, -0.360] | -0.407 [-0.438, -0.375] | -0.217 [-0.229, -0.204] | -0.024 [-0.027, -0.020] |
| Proteins, protein-disjoint (Bclean, 4,942 anchors, 5 folds): φ − MPNet | -0.335 [-0.344, -0.325] | -0.293 [-0.304, -0.282] | -0.374 [-0.383, -0.365] | -0.195 [-0.200, -0.190] | -0.418 [-0.432, -0.402] | -0.433 [-0.450, -0.416] | -0.227 [-0.233, -0.220] | -0.027 [-0.029, -0.025] |
| Proteins, HuRI (768 anchors): φ − MPNet | -0.078 [-0.097, -0.059] | +0.067 [+0.030, +0.100] | -0.093 [-0.112, -0.075] | -0.186 [-0.207, -0.165] | -0.080 [-0.103, -0.059] | -0.104 [-0.135, -0.076] | -0.114 [-0.135, -0.093] | -0.024 [-0.032, -0.015] |

## Proteins: zero-shot MPNet text only (same draws, for reference)

| cohort | pooled AUC (2 vs 0,1) | hard AUC (2 vs 1) | easy AUC (2 vs 0) | weak-vs-none AUC (1 vs 0) | AP | MRR | nDCG@10 | P@10 |
|---|---|---|---|---|---|---|---|---|
| Proteins, published split (A, 1,396 anchors) | 0.830 [0.812, 0.847] | 0.775 [0.754, 0.795] | 0.877 [0.861, 0.893] | 0.701 [0.691, 0.710] | 0.646 [0.621, 0.669] | 0.692 [0.665, 0.717] | 0.768 [0.759, 0.777] | 0.075 [0.070, 0.079] |
| Proteins, protein-disjoint (Bclean, 4,942 anchors, 5 folds) | 0.849 [0.840, 0.857] | 0.800 [0.790, 0.810] | 0.896 [0.888, 0.904] | 0.708 [0.704, 0.713] | 0.672 [0.659, 0.685] | 0.715 [0.700, 0.728] | 0.778 [0.773, 0.782] | 0.082 [0.079, 0.085] |
| Proteins, HuRI (768 anchors) | 0.580 [0.563, 0.599] | 0.430 [0.397, 0.466] | 0.596 [0.578, 0.615] | 0.691 [0.670, 0.709] | 0.338 [0.320, 0.357] | 0.410 [0.386, 0.436] | 0.448 [0.430, 0.465] | 0.160 [0.150, 0.170] |

## Trials: φ = hierarchy (primary: hierarchy-credited MeSH similarity), all table metrics

| cohort | pooled AUC (2 vs 0,1) | eligibility AUC (2 vs 1) | relevance AUC (1 vs 0) | AP | MRR | nDCG@10 | P@10 | Recall@10 |
|---|---|---|---|---|---|---|---|---|
| Trials, TREC-CT 2022 (50 patients) | 0.696 [0.652, 0.740] | 0.529 [0.493, 0.564] | 0.678 [0.632, 0.725] | 0.247 [0.198, 0.301] | 0.435 [0.328, 0.549] | 0.299 [0.217, 0.380] | 0.242 [0.172, 0.314] | 0.045 [0.025, 0.068] |
| Trials, TREC-CT 2021 5-fold CV (75 patients) | 0.712 [0.680, 0.744] | 0.541 [0.519, 0.565] | 0.722 [0.685, 0.756] | 0.308 [0.270, 0.345] | 0.456 [0.370, 0.541] | 0.374 [0.322, 0.426] | 0.281 [0.229, 0.333] | 0.061 [0.041, 0.088] |
| Trials, TREC-CT 2022 (50 patients): φ − MPNet | -0.099 [-0.147, -0.053] | -0.024 [-0.065, +0.017] | -0.121 [-0.170, -0.074] | -0.118 [-0.164, -0.077] | -0.244 [-0.382, -0.096] | -0.252 [-0.336, -0.171] | -0.224 [-0.304, -0.142] | -0.055 [-0.081, -0.032] |
| Trials, TREC-CT 2021 5-fold CV (75 patients): φ − MPNet | -0.060 [-0.091, -0.029] | +0.034 [+0.006, +0.061] | -0.118 [-0.149, -0.086] | -0.074 [-0.105, -0.047] | -0.225 [-0.347, -0.109] | -0.209 [-0.269, -0.156] | -0.160 [-0.216, -0.105] | -0.032 [-0.048, -0.020] |

## Trials: φ = exact (secondary: exact MeSH descriptor overlap), all table metrics

| cohort | pooled AUC (2 vs 0,1) | eligibility AUC (2 vs 1) | relevance AUC (1 vs 0) | AP | MRR | nDCG@10 | P@10 | Recall@10 |
|---|---|---|---|---|---|---|---|---|
| Trials, TREC-CT 2022 (50 patients) | 0.638 [0.598, 0.680] | 0.523 [0.494, 0.551] | 0.628 [0.591, 0.669] | 0.218 [0.170, 0.267] | 0.430 [0.329, 0.538] | 0.290 [0.219, 0.366] | 0.232 [0.172, 0.294] | 0.044 [0.025, 0.065] |
| Trials, TREC-CT 2021 5-fold CV (75 patients) | 0.682 [0.650, 0.714] | 0.535 [0.511, 0.558] | 0.691 [0.658, 0.725] | 0.292 [0.256, 0.330] | 0.452 [0.372, 0.539] | 0.385 [0.335, 0.436] | 0.296 [0.247, 0.347] | 0.055 [0.041, 0.071] |
| Trials, TREC-CT 2022 (50 patients): φ − MPNet | -0.158 [-0.206, -0.107] | -0.029 [-0.066, +0.005] | -0.171 [-0.217, -0.125] | -0.147 [-0.196, -0.104] | -0.249 [-0.383, -0.106] | -0.261 [-0.336, -0.184] | -0.234 [-0.308, -0.156] | -0.057 [-0.082, -0.035] |
| Trials, TREC-CT 2021 5-fold CV (75 patients): φ − MPNet | -0.091 [-0.124, -0.057] | +0.027 [-0.001, +0.055] | -0.149 [-0.181, -0.117] | -0.090 [-0.121, -0.061] | -0.228 [-0.341, -0.121] | -0.198 [-0.254, -0.147] | -0.145 [-0.200, -0.092] | -0.039 [-0.059, -0.021] |

## Trials: φ = shuffled (control: hierarchy φ with patient MeSH sets shuffled across patients (stored C2 φ)), all table metrics

| cohort | pooled AUC (2 vs 0,1) | eligibility AUC (2 vs 1) | relevance AUC (1 vs 0) | AP | MRR | nDCG@10 | P@10 | Recall@10 |
|---|---|---|---|---|---|---|---|---|
| Trials, TREC-CT 2022 (50 patients) | 0.538 [0.504, 0.572] | 0.512 [0.480, 0.541] | 0.521 [0.483, 0.562] | 0.128 [0.099, 0.162] | 0.146 [0.079, 0.224] | 0.068 [0.036, 0.106] | 0.056 [0.028, 0.088] | 0.007 [0.003, 0.011] |
| Trials, TREC-CT 2021 5-fold CV (75 patients) | 0.523 [0.498, 0.548] | 0.498 [0.476, 0.521] | 0.527 [0.496, 0.557] | 0.164 [0.141, 0.187] | 0.168 [0.117, 0.227] | 0.115 [0.082, 0.152] | 0.095 [0.065, 0.128] | 0.015 [0.009, 0.020] |
| Trials, TREC-CT 2022 (50 patients): φ − MPNet | -0.257 [-0.304, -0.209] | -0.041 [-0.085, +0.003] | -0.278 [-0.324, -0.231] | -0.237 [-0.286, -0.189] | -0.533 [-0.646, -0.424] | -0.483 [-0.562, -0.405] | -0.410 [-0.486, -0.332] | -0.094 [-0.124, -0.067] |
| Trials, TREC-CT 2021 5-fold CV (75 patients): φ − MPNet | -0.250 [-0.280, -0.220] | -0.010 [-0.046, +0.026] | -0.313 [-0.348, -0.278] | -0.218 [-0.260, -0.181] | -0.512 [-0.608, -0.420] | -0.468 [-0.524, -0.413] | -0.347 [-0.408, -0.288] | -0.079 [-0.111, -0.054] |

## Trials: zero-shot MPNet text only (same draws, for reference)

| cohort | pooled AUC (2 vs 0,1) | eligibility AUC (2 vs 1) | relevance AUC (1 vs 0) | AP | MRR | nDCG@10 | P@10 | Recall@10 |
|---|---|---|---|---|---|---|---|---|
| Trials, TREC-CT 2022 (50 patients) | 0.795 [0.758, 0.831] | 0.553 [0.521, 0.588] | 0.799 [0.769, 0.829] | 0.365 [0.306, 0.424] | 0.679 [0.578, 0.777] | 0.551 [0.474, 0.623] | 0.466 [0.390, 0.540] | 0.100 [0.073, 0.132] |
| Trials, TREC-CT 2021 5-fold CV (75 patients) | 0.772 [0.746, 0.799] | 0.508 [0.483, 0.533] | 0.840 [0.815, 0.862] | 0.382 [0.340, 0.426] | 0.680 [0.598, 0.768] | 0.583 [0.537, 0.629] | 0.441 [0.384, 0.497] | 0.093 [0.069, 0.125] |

## Ties

| cohort | φ | φ = 0 share, mean over queries | median | pooled share of pairs | queries with all φ = 0 | grade-2 candidates with φ = 0 (mean over queries) | share by grade 0/1/2 (pooled) |
|---|---|---|---|---|---|---|---|
| Proteins, published split (A, 1,396 anchors) | X | 0.905 | 0.933 | 0.904 | 494 / 1396 | 0.446 | 0.976/0.878/0.441 |
| Proteins, published split (A, 1,396 anchors) | P | 0.159 | 0.111 | 0.158 | 42 / 1396 | 0.055 | 0.196/0.128/0.044 |
| Proteins, protein-disjoint (Bclean, 4,942 anchors, 5 folds) | X | 0.892 | 0.923 | 0.890 | 1594 / 4942 | 0.423 | 0.974/0.858/0.408 |
| Proteins, protein-disjoint (Bclean, 4,942 anchors, 5 folds) | P | 0.149 | 0.100 | 0.148 | 143 / 4942 | 0.054 | 0.186/0.120/0.051 |
| Proteins, HuRI (768 anchors) | X | 0.961 | 1.000 | 0.959 | 468 / 768 | 0.931 | 0.972/0.876/0.940 |
| Proteins, HuRI (768 anchors) | P | 0.236 | 0.107 | 0.233 | 64 / 768 | 0.228 | 0.242/0.118/0.244 |
| Trials, TREC-CT 2022 (50 patients) | hierarchy | 0.181 | 0.107 | 0.180 | 1 / 50 | 0.141 | 0.187/0.175/0.137 |
| Trials, TREC-CT 2022 (50 patients) | exact | 0.808 | 0.843 | 0.814 | 4 / 50 | 0.573 | 0.866/0.656/0.554 |
| Trials, TREC-CT 2021 5-fold CV (75 patients) | hierarchy | 0.098 | 0.067 | 0.099 | 0 / 75 | 0.072 | 0.112/0.068/0.075 |
| Trials, TREC-CT 2021 5-fold CV (75 patients) | exact | 0.679 | 0.697 | 0.679 | 2 / 75 | 0.389 | 0.815/0.397/0.391 |

AUCs give tied candidates half credit (rank average), so they do not depend on how ties are ordered (checked: max |ΔAUC| = 0 under every reordering). AP, MRR, nDCG@10, P@10 and Recall@10 order tied candidates by file position (the paper's stable sort). The table below re-runs the same metric function with the file rows reordered (primary φ; point levels; Bclean and TREC-CT 2021 are per-fold means).

| cohort | metric | file order (reported) | random order, mean of 5 | pessimistic (low grades first) | optimistic (high grades first) |
|---|---|---|---|---|---|
| Proteins, published split (A, 1,396 anchors) | ap | 0.581 | 0.582 | 0.520 | 0.826 |
| Proteins, published split (A, 1,396 anchors) | rr | 0.634 | 0.635 | 0.578 | 0.836 |
| Proteins, published split (A, 1,396 anchors) | ndcg10 | 0.666 | 0.665 | 0.406 | 0.957 |
| Proteins, published split (A, 1,396 anchors) | p10 | 0.067 | 0.068 | 0.048 | 0.083 |
| Proteins, protein-disjoint (Bclean, 4,942 anchors, 5 folds) | ap | 0.598 | 0.597 | 0.541 | 0.820 |
| Proteins, protein-disjoint (Bclean, 4,942 anchors, 5 folds) | rr | 0.652 | 0.652 | 0.600 | 0.834 |
| Proteins, protein-disjoint (Bclean, 4,942 anchors, 5 folds) | ndcg10 | 0.674 | 0.674 | 0.426 | 0.953 |
| Proteins, protein-disjoint (Bclean, 4,942 anchors, 5 folds) | p10 | 0.073 | 0.074 | 0.054 | 0.090 |
| Proteins, HuRI (768 anchors) | ap | 0.284 | 0.286 | 0.153 | 0.852 |
| Proteins, HuRI (768 anchors) | rr | 0.350 | 0.355 | 0.175 | 0.834 |
| Proteins, HuRI (768 anchors) | ndcg10 | 0.369 | 0.368 | 0.123 | 0.911 |
| Proteins, HuRI (768 anchors) | p10 | 0.141 | 0.140 | 0.031 | 0.305 |
| Trials, TREC-CT 2022 (50 patients) | ap | 0.247 | 0.248 | 0.224 | 0.324 |
| Trials, TREC-CT 2022 (50 patients) | ndcg10 | 0.299 | 0.283 | 0.195 | 0.432 |
| Trials, TREC-CT 2022 (50 patients) | p10 | 0.242 | 0.222 | 0.152 | 0.338 |
| Trials, TREC-CT 2022 (50 patients) | rr | 0.435 | 0.409 | 0.251 | 0.607 |
| Trials, TREC-CT 2022 (50 patients) | r10 | 0.045 | 0.044 | 0.030 | 0.077 |
| Trials, TREC-CT 2021 5-fold CV (75 patients) | ap | 0.308 | 0.312 | 0.282 | 0.380 |
| Trials, TREC-CT 2021 5-fold CV (75 patients) | ndcg10 | 0.374 | 0.384 | 0.266 | 0.510 |
| Trials, TREC-CT 2021 5-fold CV (75 patients) | p10 | 0.281 | 0.299 | 0.179 | 0.428 |
| Trials, TREC-CT 2021 5-fold CV (75 patients) | rr | 0.456 | 0.449 | 0.301 | 0.608 |
| Trials, TREC-CT 2021 5-fold CV (75 patients) | r10 | 0.061 | 0.066 | 0.043 | 0.096 |

## Sanity comparison with the exploratory numbers (not for the paper)

- TREC-CT 2022 φ-alone pooled AUC: hierarchy 0.6959 (exploratory 0.696), exact 0.6376 (0.638), shuffled 0.5382 (0.503). Hierarchy and exact agree to 3 dp: same 50 test patients, same per-patient macro AUC, so there is no normalisation or subset gap. The shuffled control is a different random reassignment: the stored C2 φ uses the confirmed protocol's group-aware cyclic shift (paraphrase groups never map to each other), the exploratory control an earlier plain shuffle. Both are near chance, which is what the control is for.
- TREC-CT 2022 hard (eligibility) AUC: 0.5288 here vs 0.511 exploratory. The exploratory number is the within-patient part of a global (pair-pooled) hard AUC, which weights patients by their number of eligible × excluded pairs; this run uses the paper's per-patient macro mean. Both say φ alone barely separates eligible from excluded trials of one patient.
- Proteins: the exploratory global simGIC AUC (0.674 on Lit-BM, 0.548 on HuRI, whole interactome) uses another metric and cohort. Here simGIC (φ = P) gives per-anchor pooled AUC 0.811 (A), 0.819 (Bclean) and 0.554 (HuRI); the same direction (much weaker on HuRI).

## Reading (descriptive, for the paper team)

- On pooled AUC and AP, ontology-only ranking is below zero-shot MPNet text-only in every cohort, with every paired 95% CI below 0 (primary φ). It is far above the shuffled-ontology control (pooled AUC 0.50–0.54) everywhere except HuRI, where φ_X alone is near chance (0.518).
- Proteins: simGIC (φ = P) ranks closer to text than exact Jaccard (A pooled AUC 0.811 vs MPNet 0.830, paired difference −0.019 [−0.039, +0.000]). About 90% of a protein anchor's candidates share no pruned GO-BP term with it (φ_X = 0), against 15% for φ_P.
- Hard / eligibility AUC: ontology-only beats MPNet only where MPNet is at or below chance: HuRI hard AUC (φ_X 0.487 vs MPNet 0.430) and TREC-CT 2021 eligibility AUC (0.541 vs 0.508, +0.034 [+0.006, +0.061]). On TREC-CT 2022 the eligibility difference is −0.024 [−0.065, +0.017].
- AP, MRR, nDCG@10, P@10 and Recall@10 of ontology-only ranking depend on how ties are ordered (table above). The reported file-order values are within 0.03 of the random-order mean in every cohort and metric (largest gaps on trials: TREC-CT 2022 MRR +0.026, P@10 +0.020; TREC-CT 2021 P@10 −0.018), so file order does not systematically favour either grade; the pessimistic and optimistic orders bound what tie handling can do.

## Run record

- Commands: `PYTHONHASHSEED=0 .venv/bin/python scripts/ontology_only/trials.py`, `PYTHONHASHSEED=0 .venv/bin/python scripts/ontology_only/proteins.py`, then `scripts/ontology_only/summarize.py`.
- One recorded re-run (run_info_*.json `rerun_reason`): the first run ranked raw φ. Raw trials hierarchy φ has floating-point near-ties (differences about 2e-18) that raw φ orders arbitrarily and the fusion's z merges. The score was redefined as the fusion's normalised φ (the exact w = 1 end) before any result was used; levels moved by at most 1.5e-5 (see `checks.raw_phi_minus_phi_only_max_abs_level`). Nothing was tuned.
- Checks per cohort (`checks` in each analysis.json): the fused score at w = 1 gives the same per-query metrics as the ontology-only score (max |diff| 0).
- Files: `results/ontology_only/<cohort>/{analysis.json, report.md}` for goppi_published, goppi_disjoint, goppi_huri, trec2022, trec2021cv; `gate_proteins.json`, `gate_trials.json`, `run_info_proteins.json`, `run_info_trials.json`.
