# trials · disease_hierarchy_ineligible · trec2022

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: TREC-CT 2022 test (50 patients, 35,394 pairs); weights from the 15 2021 validation patients (3,108 pairs)
- Fusion: primary: hierarchy-aware MeSH φ, validation-file global z, w ∈ {0,…,0.5} by validation macro nDCG@10 (ties → smaller w)
- Bootstrap: two-level (models × patients), B = 2000; patient draws P of default_rng([31415, 2022]) after the paper's 19-model c*; model draws default_rng([31415, 2022, 9101]): C5 (5 seed positions, shared by every 5-seed population), then C30 (pooled MeSH arms)
- Negative rule: ineligible pool: MeSH-closest 34% window (hierarchy disease-descriptor similarity); other pool random 34% window
- Selected primary w (validation only): [0.0, 0.1, 0.0, 0.0, 0.2] (share w = 0: 0.60; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.7732 [0.7423, 0.8054] | 0.7790 [0.7480, 0.8097] | +0.0058 [+0.0000, +0.0140] |
| hard | 0.5809 [0.5482, 0.6141] | 0.5794 [0.5468, 0.6120] | -0.0016 [-0.0079, +0.0021] |
| g1g0 | 0.7428 [0.7053, 0.7760] | 0.7493 [0.7136, 0.7817] | +0.0065 [+0.0000, +0.0160] |
| ap | 0.3044 [0.2560, 0.3546] | 0.3117 [0.2624, 0.3626] | +0.0073 [+0.0000, +0.0174] |
| ndcg10 | 0.4519 [0.3862, 0.5182] | 0.4640 [0.3985, 0.5342] | +0.0120 [+0.0000, +0.0337] |
| p10 | 0.3808 [0.3216, 0.4444] | 0.3896 [0.3288, 0.4548] | +0.0088 [-0.0016, +0.0296] |
| rr | 0.6067 [0.5289, 0.6859] | 0.6194 [0.5403, 0.6998] | +0.0128 [-0.0076, +0.0480] |
| r10 | 0.0837 [0.0612, 0.1087] | 0.0853 [0.0618, 0.1119] | +0.0016 [-0.0020, +0.0071] |

## Controls (Δ, 95% CI)

| control | pooled | hard | g1g0 | ap | ndcg10 | p10 | rr | r10 |
|---|---|---|---|---|---|---|---|---|
| C1_exact | +0.0113 [+0.0037, +0.0207] | -0.0050 [-0.0192, +0.0053] | +0.0146 [+0.0056, +0.0249] | +0.0141 [+0.0025, +0.0291] | +0.0201 [-0.0064, +0.0512] | +0.0132 [-0.0132, +0.0432] | +0.0170 [-0.0401, +0.0767] | -0.0001 [-0.0109, +0.0096] |
| C2_shuffled | -0.0012 [-0.0048, +0.0019] | -0.0014 [-0.0056, +0.0015] | -0.0017 [-0.0060, +0.0022] | -0.0067 [-0.0173, +0.0002] | -0.0324 [-0.0777, -0.0002] | -0.0248 [-0.0636, +0.0000] | -0.0433 [-0.1090, +0.0049] | -0.0074 [-0.0197, +0.0001] |
| hier_minus_C2 | +0.0070 [+0.0007, +0.0143] | -0.0002 [-0.0062, +0.0043] | +0.0082 [+0.0010, +0.0166] | +0.0140 [+0.0049, +0.0237] | +0.0445 [+0.0147, +0.0845] | +0.0336 [+0.0072, +0.0696] | +0.0561 [+0.0020, +0.1154] | +0.0089 [+0.0004, +0.0215] |
| sens_within_patient_z | +0.0050 [+0.0000, +0.0111] | -0.0006 [-0.0054, +0.0029] | +0.0053 [+0.0000, +0.0120] | +0.0067 [+0.0000, +0.0158] | +0.0106 [+0.0000, +0.0280] | +0.0076 [-0.0012, +0.0240] | +0.0105 [-0.0075, +0.0368] | +0.0009 [-0.0023, +0.0054] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | -0.0072 [-0.0157, -0.0006] | -0.0090 [-0.0208, +0.0002] | -0.0162 [-0.0306, -0.0051] |
| hard | -0.0002 [-0.0066, +0.0074] | +0.0042 [-0.0097, +0.0186] | +0.0039 [-0.0120, +0.0203] |
| g1g0 | -0.0076 [-0.0174, +0.0007] | -0.0153 [-0.0316, -0.0002] | -0.0229 [-0.0390, -0.0078] |
| ap | -0.0104 [-0.0243, -0.0009] | -0.0137 [-0.0264, -0.0029] | -0.0242 [-0.0453, -0.0089] |
| ndcg10 | -0.0070 [-0.0309, +0.0169] | -0.0200 [-0.0451, +0.0056] | -0.0270 [-0.0548, +0.0018] |
| p10 | -0.0036 [-0.0272, +0.0204] | -0.0076 [-0.0372, +0.0208] | -0.0112 [-0.0404, +0.0180] |
| rr | -0.0058 [-0.0586, +0.0464] | -0.0268 [-0.0860, +0.0420] | -0.0327 [-0.0991, +0.0359] |
| r10 | -0.0004 [-0.0054, +0.0052] | -0.0012 [-0.0096, +0.0069] | -0.0016 [-0.0099, +0.0073] |

Random-window control: pooled text 0.7822 [0.7522, 0.8126], Δ +0.0130 [+0.0049, +0.0223]; ap text 0.3181 [0.2696, 0.3690], Δ +0.0177 [+0.0059, +0.0331]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: inconclusive; ontology-guided negatives and the text-only level: no detectable change
- ap: inconclusive; ontology-guided negatives and the text-only level: lower
