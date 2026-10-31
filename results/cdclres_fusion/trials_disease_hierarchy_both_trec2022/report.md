# trials · disease_hierarchy_both · trec2022

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: TREC-CT 2022 test (50 patients, 35,394 pairs); weights from the 15 2021 validation patients (3,108 pairs)
- Fusion: primary: hierarchy-aware MeSH φ, validation-file global z, w ∈ {0,…,0.5} by validation macro nDCG@10 (ties → smaller w)
- Bootstrap: two-level (models × patients), B = 2000; patient draws P of default_rng([31415, 2022]) after the paper's 19-model c*; model draws default_rng([31415, 2022, 9101]): C5 (5 seed positions, shared by every 5-seed population), then C30 (pooled MeSH arms)
- Negative rule: both pools: MeSH-closest 34% window (hierarchy disease-descriptor similarity)
- Selected primary w (validation only): [0.1, 0.4, 0.1, 0.3, 0.1] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.7744 [0.7429, 0.8059] | 0.7896 [0.7593, 0.8197] | +0.0153 [+0.0079, +0.0257] |
| hard | 0.5735 [0.5402, 0.6085] | 0.5729 [0.5357, 0.6096] | -0.0005 [-0.0117, +0.0087] |
| g1g0 | 0.7493 [0.7144, 0.7809] | 0.7655 [0.7292, 0.7978] | +0.0162 [+0.0079, +0.0272] |
| ap | 0.3076 [0.2600, 0.3573] | 0.3277 [0.2753, 0.3796] | +0.0201 [+0.0095, +0.0337] |
| ndcg10 | 0.4561 [0.3908, 0.5227] | 0.4904 [0.4184, 0.5606] | +0.0343 [+0.0127, +0.0598] |
| p10 | 0.3800 [0.3168, 0.4448] | 0.4044 [0.3360, 0.4724] | +0.0244 [+0.0048, +0.0444] |
| rr | 0.6020 [0.5238, 0.6828] | 0.6398 [0.5446, 0.7333] | +0.0379 [-0.0225, +0.1062] |
| r10 | 0.0803 [0.0585, 0.1053] | 0.0842 [0.0602, 0.1116] | +0.0039 [-0.0029, +0.0109] |

## Controls (Δ, 95% CI)

| control | pooled | hard | g1g0 | ap | ndcg10 | p10 | rr | r10 |
|---|---|---|---|---|---|---|---|---|
| C1_exact | +0.0129 [+0.0053, +0.0225] | -0.0023 [-0.0160, +0.0093] | +0.0148 [+0.0072, +0.0236] | +0.0181 [+0.0051, +0.0323] | +0.0298 [-0.0005, +0.0606] | +0.0176 [-0.0096, +0.0448] | +0.0507 [-0.0237, +0.1222] | +0.0031 [-0.0062, +0.0135] |
| C2_shuffled | -0.0029 [-0.0104, +0.0014] | -0.0017 [-0.0070, +0.0015] | -0.0035 [-0.0123, +0.0014] | -0.0133 [-0.0402, +0.0001] | -0.0416 [-0.1279, +0.0030] | -0.0296 [-0.0996, +0.0068] | -0.0567 [-0.1775, +0.0076] | -0.0086 [-0.0293, +0.0017] |
| hier_minus_C2 | +0.0181 [+0.0081, +0.0327] | +0.0012 [-0.0098, +0.0109] | +0.0197 [+0.0084, +0.0344] | +0.0333 [+0.0117, +0.0709] | +0.0758 [+0.0155, +0.1809] | +0.0540 [+0.0080, +0.1288] | +0.0945 [-0.0182, +0.2627] | +0.0125 [-0.0008, +0.0346] |
| sens_within_patient_z | +0.0119 [+0.0050, +0.0195] | +0.0004 [-0.0079, +0.0078] | +0.0123 [+0.0047, +0.0206] | +0.0174 [+0.0062, +0.0321] | +0.0260 [+0.0045, +0.0512] | +0.0260 [+0.0032, +0.0524] | +0.0201 [-0.0293, +0.0754] | +0.0056 [-0.0002, +0.0130] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | +0.0023 [-0.0078, +0.0157] | -0.0078 [-0.0213, +0.0029] | -0.0055 [-0.0155, +0.0041] |
| hard | +0.0008 [-0.0048, +0.0061] | -0.0033 [-0.0164, +0.0119] | -0.0025 [-0.0165, +0.0128] |
| g1g0 | +0.0021 [-0.0087, +0.0156] | -0.0087 [-0.0267, +0.0083] | -0.0066 [-0.0214, +0.0088] |
| ap | +0.0023 [-0.0119, +0.0204] | -0.0105 [-0.0235, +0.0018] | -0.0081 [-0.0227, +0.0060] |
| ndcg10 | +0.0152 [-0.0118, +0.0447] | -0.0158 [-0.0427, +0.0093] | -0.0006 [-0.0253, +0.0276] |
| p10 | +0.0120 [-0.0152, +0.0356] | -0.0084 [-0.0336, +0.0156] | +0.0036 [-0.0216, +0.0288] |
| rr | +0.0192 [-0.0441, +0.0852] | -0.0315 [-0.0955, +0.0326] | -0.0123 [-0.0703, +0.0504] |
| r10 | +0.0019 [-0.0053, +0.0086] | -0.0047 [-0.0117, +0.0026] | -0.0027 [-0.0111, +0.0052] |

Random-window control: pooled text 0.7822 [0.7522, 0.8126], Δ +0.0130 [+0.0049, +0.0223]; ap text 0.3181 [0.2696, 0.3690], Δ +0.0177 [+0.0059, +0.0331]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: adds; change in gain not detected; ontology-guided negatives and the text-only level: no detectable change
- ap: adds; change in gain not detected; ontology-guided negatives and the text-only level: no detectable change
