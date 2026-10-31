# trials · disease_exact_ineligible · trec2022

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: TREC-CT 2022 test (50 patients, 35,394 pairs); weights from the 15 2021 validation patients (3,108 pairs)
- Fusion: primary: hierarchy-aware MeSH φ, validation-file global z, w ∈ {0,…,0.5} by validation macro nDCG@10 (ties → smaller w)
- Bootstrap: two-level (models × patients), B = 2000; patient draws P of default_rng([31415, 2022]) after the paper's 19-model c*; model draws default_rng([31415, 2022, 9101]): C5 (5 seed positions, shared by every 5-seed population), then C30 (pooled MeSH arms)
- Negative rule: ineligible pool: MeSH-closest 34% window (exact disease-descriptor similarity); other pool random 34% window
- Selected primary w (validation only): [0.1, 0.4, 0.3, 0.0, 0.1] (share w = 0: 0.20; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.7797 [0.7493, 0.8102] | 0.7933 [0.7639, 0.8225] | +0.0136 [+0.0043, +0.0263] |
| hard | 0.5827 [0.5490, 0.6168] | 0.5790 [0.5431, 0.6139] | -0.0037 [-0.0180, +0.0057] |
| g1g0 | 0.7486 [0.7124, 0.7816] | 0.7644 [0.7277, 0.7985] | +0.0158 [+0.0048, +0.0293] |
| ap | 0.3132 [0.2637, 0.3638] | 0.3294 [0.2769, 0.3811] | +0.0162 [+0.0046, +0.0325] |
| ndcg10 | 0.4618 [0.3948, 0.5308] | 0.4820 [0.4104, 0.5544] | +0.0203 [-0.0077, +0.0537] |
| p10 | 0.3832 [0.3192, 0.4504] | 0.3972 [0.3300, 0.4676] | +0.0140 [-0.0132, +0.0420] |
| rr | 0.6280 [0.5445, 0.7063] | 0.6444 [0.5528, 0.7302] | +0.0164 [-0.0470, +0.0841] |
| r10 | 0.0825 [0.0599, 0.1084] | 0.0830 [0.0590, 0.1100] | +0.0005 [-0.0088, +0.0083] |

## Controls (Δ, 95% CI)

| control | pooled | hard | g1g0 | ap | ndcg10 | p10 | rr | r10 |
|---|---|---|---|---|---|---|---|---|
| C1_exact | +0.0101 [+0.0027, +0.0199] | -0.0052 [-0.0210, +0.0052] | +0.0131 [+0.0042, +0.0241] | +0.0116 [+0.0010, +0.0249] | +0.0122 [-0.0154, +0.0401] | +0.0096 [-0.0180, +0.0344] | -0.0062 [-0.0610, +0.0498] | +0.0006 [-0.0087, +0.0088] |
| C2_shuffled | -0.0000 [-0.0032, +0.0042] | -0.0016 [-0.0057, +0.0016] | -0.0008 [-0.0047, +0.0037] | -0.0041 [-0.0110, +0.0017] | -0.0170 [-0.0404, +0.0007] | -0.0112 [-0.0316, +0.0064] | -0.0269 [-0.0678, +0.0084] | -0.0028 [-0.0083, +0.0013] |
| hier_minus_C2 | +0.0136 [+0.0046, +0.0258] | -0.0021 [-0.0158, +0.0063] | +0.0166 [+0.0055, +0.0300] | +0.0204 [+0.0065, +0.0393] | +0.0373 [+0.0007, +0.0818] | +0.0252 [-0.0060, +0.0612] | +0.0433 [-0.0368, +0.1259] | +0.0033 [-0.0075, +0.0148] |
| sens_within_patient_z | +0.0090 [+0.0021, +0.0178] | +0.0001 [-0.0061, +0.0065] | +0.0094 [+0.0021, +0.0187] | +0.0127 [+0.0031, +0.0260] | +0.0209 [+0.0038, +0.0447] | +0.0200 [+0.0024, +0.0436] | +0.0211 [-0.0085, +0.0647] | +0.0041 [-0.0012, +0.0109] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | +0.0006 [-0.0043, +0.0062] | -0.0025 [-0.0136, +0.0069] | -0.0018 [-0.0108, +0.0069] |
| hard | -0.0024 [-0.0085, +0.0015] | +0.0059 [-0.0065, +0.0192] | +0.0035 [-0.0071, +0.0153] |
| g1g0 | +0.0017 [-0.0041, +0.0076] | -0.0095 [-0.0226, +0.0015] | -0.0078 [-0.0183, +0.0011] |
| ap | -0.0015 [-0.0084, +0.0048] | -0.0049 [-0.0205, +0.0074] | -0.0064 [-0.0189, +0.0042] |
| ndcg10 | +0.0012 [-0.0219, +0.0280] | -0.0101 [-0.0401, +0.0170] | -0.0089 [-0.0323, +0.0161] |
| p10 | +0.0016 [-0.0268, +0.0340] | -0.0052 [-0.0420, +0.0276] | -0.0036 [-0.0316, +0.0252] |
| rr | -0.0022 [-0.0586, +0.0515] | -0.0055 [-0.0597, +0.0491] | -0.0077 [-0.0680, +0.0585] |
| r10 | -0.0015 [-0.0096, +0.0075] | -0.0024 [-0.0101, +0.0050] | -0.0039 [-0.0122, +0.0038] |

Random-window control: pooled text 0.7822 [0.7522, 0.8126], Δ +0.0130 [+0.0049, +0.0223]; ap text 0.3181 [0.2696, 0.3690], Δ +0.0177 [+0.0059, +0.0331]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: adds; similar gain; ontology-guided negatives and the text-only level: no detectable change
- ap: adds; similar gain; ontology-guided negatives and the text-only level: no detectable change
