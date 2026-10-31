# trials · disease_hierarchy_not_relevant · trec2022

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: TREC-CT 2022 test (50 patients, 35,394 pairs); weights from the 15 2021 validation patients (3,108 pairs)
- Fusion: primary: hierarchy-aware MeSH φ, validation-file global z, w ∈ {0,…,0.5} by validation macro nDCG@10 (ties → smaller w)
- Bootstrap: two-level (models × patients), B = 2000; patient draws P of default_rng([31415, 2022]) after the paper's 19-model c*; model draws default_rng([31415, 2022, 9101]): C5 (5 seed positions, shared by every 5-seed population), then C30 (pooled MeSH arms)
- Negative rule: not-relevant pool: MeSH-closest 34% window (hierarchy disease-descriptor similarity); other pool random 34% window
- Selected primary w (validation only): [0.1, 0.3, 0.1, 0.2, 0.3] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.7761 [0.7445, 0.8083] | 0.7915 [0.7613, 0.8217] | +0.0154 [+0.0082, +0.0255] |
| hard | 0.5750 [0.5436, 0.6084] | 0.5749 [0.5392, 0.6114] | -0.0001 [-0.0129, +0.0100] |
| g1g0 | 0.7524 [0.7188, 0.7830] | 0.7690 [0.7346, 0.8020] | +0.0167 [+0.0086, +0.0268] |
| ap | 0.3136 [0.2635, 0.3646] | 0.3326 [0.2791, 0.3865] | +0.0189 [+0.0084, +0.0309] |
| ndcg10 | 0.4675 [0.4020, 0.5337] | 0.4885 [0.4175, 0.5580] | +0.0210 [-0.0055, +0.0488] |
| p10 | 0.3892 [0.3276, 0.4540] | 0.4040 [0.3368, 0.4708] | +0.0148 [-0.0096, +0.0416] |
| rr | 0.6167 [0.5272, 0.6999] | 0.6351 [0.5432, 0.7268] | +0.0184 [-0.0349, +0.0741] |
| r10 | 0.0840 [0.0617, 0.1096] | 0.0876 [0.0625, 0.1167] | +0.0036 [-0.0043, +0.0126] |

## Controls (Δ, 95% CI)

| control | pooled | hard | g1g0 | ap | ndcg10 | p10 | rr | r10 |
|---|---|---|---|---|---|---|---|---|
| C1_exact | +0.0077 [+0.0025, +0.0145] | -0.0020 [-0.0119, +0.0049] | +0.0097 [+0.0032, +0.0182] | +0.0107 [+0.0028, +0.0214] | +0.0123 [-0.0077, +0.0386] | +0.0076 [-0.0124, +0.0300] | +0.0064 [-0.0317, +0.0520] | +0.0016 [-0.0049, +0.0091] |
| C2_shuffled | +0.0003 [-0.0018, +0.0030] | -0.0001 [-0.0023, +0.0018] | +0.0001 [-0.0025, +0.0037] | -0.0019 [-0.0064, +0.0017] | -0.0026 [-0.0143, +0.0074] | -0.0004 [-0.0128, +0.0120] | +0.0045 [-0.0227, +0.0289] | -0.0003 [-0.0037, +0.0027] |
| hier_minus_C2 | +0.0151 [+0.0081, +0.0247] | +0.0000 [-0.0119, +0.0094] | +0.0165 [+0.0088, +0.0258] | +0.0208 [+0.0100, +0.0330] | +0.0236 [-0.0026, +0.0507] | +0.0152 [-0.0096, +0.0424] | +0.0139 [-0.0412, +0.0742] | +0.0039 [-0.0043, +0.0131] |
| sens_within_patient_z | +0.0106 [+0.0024, +0.0218] | -0.0012 [-0.0115, +0.0066] | +0.0111 [+0.0024, +0.0227] | +0.0121 [+0.0026, +0.0254] | +0.0090 [-0.0120, +0.0321] | +0.0072 [-0.0112, +0.0308] | +0.0199 [-0.0277, +0.0740] | +0.0021 [-0.0040, +0.0099] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | +0.0025 [-0.0053, +0.0109] | -0.0061 [-0.0152, +0.0021] | -0.0037 [-0.0133, +0.0049] |
| hard | +0.0012 [-0.0033, +0.0059] | -0.0017 [-0.0133, +0.0100] | -0.0005 [-0.0108, +0.0104] |
| g1g0 | +0.0026 [-0.0061, +0.0122] | -0.0057 [-0.0196, +0.0071] | -0.0031 [-0.0148, +0.0090] |
| ap | +0.0012 [-0.0105, +0.0139] | -0.0045 [-0.0153, +0.0064] | -0.0033 [-0.0185, +0.0096] |
| ndcg10 | +0.0020 [-0.0196, +0.0287] | -0.0044 [-0.0275, +0.0193] | -0.0025 [-0.0306, +0.0238] |
| p10 | +0.0024 [-0.0220, +0.0268] | +0.0008 [-0.0272, +0.0308] | +0.0032 [-0.0288, +0.0316] |
| rr | -0.0002 [-0.0608, +0.0594] | -0.0168 [-0.0790, +0.0421] | -0.0171 [-0.0762, +0.0447] |
| r10 | +0.0017 [-0.0051, +0.0084] | -0.0009 [-0.0099, +0.0084] | +0.0007 [-0.0069, +0.0076] |

Random-window control: pooled text 0.7822 [0.7522, 0.8126], Δ +0.0130 [+0.0049, +0.0223]; ap text 0.3181 [0.2696, 0.3690], Δ +0.0177 [+0.0059, +0.0331]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: adds; similar gain; ontology-guided negatives and the text-only level: no detectable change
- ap: adds; change in gain not detected; ontology-guided negatives and the text-only level: no detectable change
