# trials · disease_exact_not_relevant · trec2022

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: TREC-CT 2022 test (50 patients, 35,394 pairs); weights from the 15 2021 validation patients (3,108 pairs)
- Fusion: primary: hierarchy-aware MeSH φ, validation-file global z, w ∈ {0,…,0.5} by validation macro nDCG@10 (ties → smaller w)
- Bootstrap: two-level (models × patients), B = 2000; patient draws P of default_rng([31415, 2022]) after the paper's 19-model c*; model draws default_rng([31415, 2022, 9101]): C5 (5 seed positions, shared by every 5-seed population), then C30 (pooled MeSH arms)
- Negative rule: not-relevant pool: MeSH-closest 34% window (exact disease-descriptor similarity); other pool random 34% window
- Selected primary w (validation only): [0.2, 0.3, 0.1, 0.2, 0.2] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.7779 [0.7471, 0.8091] | 0.7933 [0.7632, 0.8229] | +0.0154 [+0.0086, +0.0242] |
| hard | 0.5793 [0.5468, 0.6117] | 0.5775 [0.5429, 0.6118] | -0.0018 [-0.0146, +0.0081] |
| g1g0 | 0.7509 [0.7177, 0.7818] | 0.7683 [0.7331, 0.8012] | +0.0174 [+0.0098, +0.0263] |
| ap | 0.3107 [0.2611, 0.3621] | 0.3317 [0.2779, 0.3858] | +0.0210 [+0.0100, +0.0332] |
| ndcg10 | 0.4564 [0.3881, 0.5256] | 0.4850 [0.4133, 0.5572] | +0.0286 [+0.0039, +0.0545] |
| p10 | 0.3836 [0.3204, 0.4488] | 0.4044 [0.3356, 0.4736] | +0.0208 [-0.0056, +0.0464] |
| rr | 0.5967 [0.5139, 0.6796] | 0.6265 [0.5389, 0.7160] | +0.0297 [-0.0213, +0.0775] |
| r10 | 0.0823 [0.0606, 0.1082] | 0.0846 [0.0605, 0.1152] | +0.0023 [-0.0063, +0.0104] |

## Controls (Δ, 95% CI)

| control | pooled | hard | g1g0 | ap | ndcg10 | p10 | rr | r10 |
|---|---|---|---|---|---|---|---|---|
| C1_exact | +0.0126 [+0.0034, +0.0229] | -0.0062 [-0.0227, +0.0068] | +0.0179 [+0.0090, +0.0271] | +0.0140 [-0.0044, +0.0304] | +0.0086 [-0.0400, +0.0511] | +0.0012 [-0.0420, +0.0432] | +0.0047 [-0.0770, +0.0831] | +0.0004 [-0.0112, +0.0122] |
| C2_shuffled | -0.0026 [-0.0098, +0.0017] | -0.0021 [-0.0092, +0.0020] | -0.0031 [-0.0121, +0.0021] | -0.0118 [-0.0344, +0.0005] | -0.0412 [-0.1258, +0.0048] | -0.0312 [-0.0992, +0.0056] | -0.0469 [-0.1599, +0.0230] | -0.0082 [-0.0241, +0.0007] |
| hier_minus_C2 | +0.0180 [+0.0116, +0.0250] | +0.0003 [-0.0117, +0.0094] | +0.0206 [+0.0133, +0.0278] | +0.0328 [+0.0162, +0.0544] | +0.0698 [+0.0140, +0.1540] | +0.0520 [+0.0032, +0.1196] | +0.0767 [-0.0162, +0.1992] | +0.0105 [-0.0031, +0.0293] |
| sens_within_patient_z | +0.0120 [+0.0050, +0.0201] | +0.0008 [-0.0074, +0.0081] | +0.0128 [+0.0050, +0.0214] | +0.0150 [+0.0046, +0.0284] | +0.0131 [-0.0102, +0.0390] | +0.0100 [-0.0132, +0.0352] | +0.0204 [-0.0266, +0.0757] | +0.0011 [-0.0067, +0.0092] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | +0.0025 [-0.0059, +0.0103] | -0.0044 [-0.0135, +0.0040] | -0.0019 [-0.0120, +0.0069] |
| hard | -0.0005 [-0.0054, +0.0039] | +0.0026 [-0.0105, +0.0149] | +0.0021 [-0.0100, +0.0136] |
| g1g0 | +0.0034 [-0.0052, +0.0113] | -0.0072 [-0.0176, +0.0034] | -0.0038 [-0.0164, +0.0092] |
| ap | +0.0032 [-0.0088, +0.0155] | -0.0074 [-0.0191, +0.0034] | -0.0042 [-0.0187, +0.0095] |
| ndcg10 | +0.0096 [-0.0108, +0.0312] | -0.0156 [-0.0409, +0.0080] | -0.0060 [-0.0313, +0.0186] |
| p10 | +0.0084 [-0.0168, +0.0324] | -0.0048 [-0.0312, +0.0200] | +0.0036 [-0.0224, +0.0292] |
| rr | +0.0111 [-0.0448, +0.0608] | -0.0368 [-0.0956, +0.0195] | -0.0256 [-0.0832, +0.0339] |
| r10 | +0.0004 [-0.0079, +0.0076] | -0.0027 [-0.0105, +0.0051] | -0.0023 [-0.0095, +0.0050] |

Random-window control: pooled text 0.7822 [0.7522, 0.8126], Δ +0.0130 [+0.0049, +0.0223]; ap text 0.3181 [0.2696, 0.3690], Δ +0.0177 [+0.0059, +0.0331]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: adds; similar gain; ontology-guided negatives and the text-only level: no detectable change
- ap: adds; change in gain not detected; ontology-guided negatives and the text-only level: no detectable change
