# proteins · go_A_exact · huri

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: HuRI cohort (independent binary-screen interactions among test-partition proteins), unmasked text; weights from the published validation file
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 3]) as the paper; model draws default_rng([31415, 3, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms)
- Negative rule: both pools: GO-closest 34% window (all three branches, exact); anchors without an annotation in the branch draw from the full pool at random
- Coverage: 0 of 4547 training anchors without an annotation in the arm's GO branch draw full-pool random negatives
- Selected primary w (validation only): [0.4, 0.3, 0.4, 0.4, 0.3] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.5621 [0.5461, 0.5790] | 0.5623 [0.5460, 0.5800] | +0.0002 [-0.0031, +0.0040] |
| hard | 0.4596 [0.4302, 0.4915] | 0.4501 [0.4202, 0.4823] | -0.0096 [-0.0185, -0.0006] |
| easy | 0.5731 [0.5572, 0.5903] | 0.5746 [0.5581, 0.5923] | +0.0015 [-0.0019, +0.0054] |
| g1g0 | 0.6350 [0.6139, 0.6552] | 0.6466 [0.6268, 0.6668] | +0.0116 [+0.0063, +0.0175] |
| ap | 0.3311 [0.3148, 0.3492] | 0.3295 [0.3137, 0.3473] | -0.0016 [-0.0073, +0.0042] |
| rr | 0.4068 [0.3848, 0.4317] | 0.4036 [0.3826, 0.4265] | -0.0032 [-0.0139, +0.0072] |
| ndcg10 | 0.4264 [0.4101, 0.4435] | 0.4293 [0.4129, 0.4461] | +0.0028 [-0.0016, +0.0075] |
| p10 | 0.1530 [0.1439, 0.1623] | 0.1534 [0.1442, 0.1630] | +0.0004 [-0.0011, +0.0020] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | +0.0002 [-0.0031, +0.0040] | -0.0096 [-0.0185, -0.0006] | +0.0015 [-0.0019, +0.0054] | +0.0116 [+0.0063, +0.0175] | -0.0016 [-0.0073, +0.0042] | -0.0032 [-0.0139, +0.0072] | +0.0028 [-0.0016, +0.0075] | +0.0004 [-0.0011, +0.0020] |
| GZ-P | +0.0092 [+0.0024, +0.0170] | -0.0304 [-0.0487, -0.0135] | +0.0127 [+0.0059, +0.0206] | +0.0364 [+0.0255, +0.0481] | +0.0019 [-0.0065, +0.0107] | +0.0058 [-0.0088, +0.0202] | +0.0138 [+0.0060, +0.0228] | +0.0022 [-0.0008, +0.0053] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | -0.0005 [-0.0018, +0.0009] | -0.0081 [-0.0171, +0.0016] | -0.0085 [-0.0170, +0.0005] |
| hard | -0.0067 [-0.0120, -0.0016] | +0.0207 [+0.0048, +0.0368] | +0.0139 [-0.0016, +0.0308] |
| easy | +0.0001 [-0.0013, +0.0016] | -0.0108 [-0.0204, -0.0003] | -0.0107 [-0.0197, -0.0008] |
| g1g0 | +0.0039 [+0.0011, +0.0069] | -0.0309 [-0.0448, -0.0166] | -0.0270 [-0.0396, -0.0141] |
| ap | -0.0016 [-0.0057, +0.0028] | -0.0047 [-0.0148, +0.0059] | -0.0063 [-0.0145, +0.0020] |
| rr | -0.0018 [-0.0089, +0.0059] | -0.0026 [-0.0166, +0.0109] | -0.0044 [-0.0159, +0.0063] |
| ndcg10 | -0.0001 [-0.0032, +0.0031] | -0.0097 [-0.0211, +0.0019] | -0.0098 [-0.0196, +0.0000] |
| p10 | -0.0003 [-0.0015, +0.0009] | -0.0025 [-0.0056, +0.0007] | -0.0028 [-0.0060, +0.0005] |

Random-window control: pooled text 0.5701 [0.5542, 0.5869], Δ +0.0007 [-0.0025, +0.0045]; ap text 0.3359 [0.3189, 0.3552], Δ +0.0000 [-0.0055, +0.0057]; hard text 0.4390 [0.4088, 0.4687], Δ -0.0028 [-0.0112, +0.0061]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: inconclusive; ontology-guided negatives and the text-only level: no detectable change
- ap: inconclusive; ontology-guided negatives and the text-only level: no detectable change
- hard: interferes; ontology-guided negatives and the text-only level: raise
