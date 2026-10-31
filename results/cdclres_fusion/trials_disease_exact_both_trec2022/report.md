# trials · disease_exact_both · trec2022

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: TREC-CT 2022 test (50 patients, 35,394 pairs); weights from the 15 2021 validation patients (3,108 pairs)
- Fusion: primary: hierarchy-aware MeSH φ, validation-file global z, w ∈ {0,…,0.5} by validation macro nDCG@10 (ties → smaller w)
- Bootstrap: two-level (models × patients), B = 2000; patient draws P of default_rng([31415, 2022]) after the paper's 19-model c*; model draws default_rng([31415, 2022, 9101]): C5 (5 seed positions, shared by every 5-seed population), then C30 (pooled MeSH arms)
- Negative rule: both pools: MeSH-closest 34% window (exact disease-descriptor similarity)
- Selected primary w (validation only): [0.1, 0.4, 0.4, 0.2, 0.2] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.7746 [0.7453, 0.8045] | 0.7930 [0.7647, 0.8217] | +0.0184 [+0.0096, +0.0295] |
| hard | 0.5774 [0.5437, 0.6096] | 0.5747 [0.5387, 0.6099] | -0.0027 [-0.0177, +0.0090] |
| g1g0 | 0.7477 [0.7127, 0.7792] | 0.7686 [0.7319, 0.8029] | +0.0209 [+0.0112, +0.0329] |
| ap | 0.3068 [0.2576, 0.3582] | 0.3302 [0.2765, 0.3843] | +0.0234 [+0.0102, +0.0399] |
| ndcg10 | 0.4568 [0.3856, 0.5272] | 0.4816 [0.4069, 0.5565] | +0.0248 [-0.0060, +0.0546] |
| p10 | 0.3808 [0.3168, 0.4496] | 0.3960 [0.3256, 0.4688] | +0.0152 [-0.0168, +0.0452] |
| rr | 0.5975 [0.5158, 0.6819] | 0.6424 [0.5524, 0.7316] | +0.0449 [-0.0088, +0.1039] |
| r10 | 0.0818 [0.0589, 0.1086] | 0.0832 [0.0585, 0.1127] | +0.0014 [-0.0072, +0.0109] |

## Controls (Δ, 95% CI)

| control | pooled | hard | g1g0 | ap | ndcg10 | p10 | rr | r10 |
|---|---|---|---|---|---|---|---|---|
| C1_exact | +0.0132 [+0.0060, +0.0224] | -0.0038 [-0.0186, +0.0074] | +0.0159 [+0.0081, +0.0247] | +0.0175 [+0.0049, +0.0317] | +0.0196 [-0.0134, +0.0503] | +0.0100 [-0.0252, +0.0408] | +0.0404 [-0.0225, +0.1074] | +0.0010 [-0.0087, +0.0114] |
| C2_shuffled | +0.0002 [-0.0033, +0.0037] | -0.0001 [-0.0027, +0.0022] | -0.0003 [-0.0044, +0.0043] | -0.0035 [-0.0119, +0.0018] | -0.0120 [-0.0449, +0.0057] | -0.0072 [-0.0360, +0.0096] | -0.0185 [-0.0613, +0.0083] | -0.0010 [-0.0072, +0.0025] |
| hier_minus_C2 | +0.0182 [+0.0100, +0.0291] | -0.0026 [-0.0166, +0.0084] | +0.0212 [+0.0115, +0.0327] | +0.0269 [+0.0129, +0.0456] | +0.0368 [+0.0049, +0.0732] | +0.0224 [-0.0084, +0.0564] | +0.0633 [+0.0048, +0.1319] | +0.0025 [-0.0071, +0.0127] |
| sens_within_patient_z | +0.0154 [+0.0097, +0.0232] | +0.0005 [-0.0089, +0.0085] | +0.0160 [+0.0096, +0.0243] | +0.0199 [+0.0101, +0.0318] | +0.0236 [-0.0004, +0.0492] | +0.0204 [-0.0040, +0.0468] | +0.0318 [-0.0196, +0.0858] | +0.0046 [-0.0015, +0.0117] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | +0.0054 [+0.0006, +0.0118] | -0.0076 [-0.0182, +0.0020] | -0.0021 [-0.0135, +0.0080] |
| hard | -0.0014 [-0.0072, +0.0038] | +0.0007 [-0.0107, +0.0116] | -0.0008 [-0.0109, +0.0094] |
| g1g0 | +0.0068 [+0.0016, +0.0128] | -0.0103 [-0.0252, +0.0036] | -0.0035 [-0.0186, +0.0098] |
| ap | +0.0057 [-0.0017, +0.0152] | -0.0113 [-0.0253, +0.0020] | -0.0057 [-0.0203, +0.0107] |
| ndcg10 | +0.0057 [-0.0160, +0.0266] | -0.0151 [-0.0451, +0.0113] | -0.0093 [-0.0415, +0.0224] |
| p10 | +0.0028 [-0.0260, +0.0288] | -0.0076 [-0.0388, +0.0220] | -0.0048 [-0.0432, +0.0320] |
| rr | +0.0262 [-0.0204, +0.0766] | -0.0360 [-0.0997, +0.0269] | -0.0097 [-0.0646, +0.0503] |
| r10 | -0.0005 [-0.0079, +0.0073] | -0.0032 [-0.0110, +0.0047] | -0.0037 [-0.0136, +0.0048] |

Random-window control: pooled text 0.7822 [0.7522, 0.8126], Δ +0.0130 [+0.0049, +0.0223]; ap text 0.3181 [0.2696, 0.3690], Δ +0.0177 [+0.0059, +0.0331]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: adds; larger gain; ontology-guided negatives and the text-only level: no detectable change
- ap: adds; change in gain not detected; ontology-guided negatives and the text-only level: no detectable change
