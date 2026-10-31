# proteins · go_C_ancestor · huri

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: HuRI cohort (independent binary-screen interactions among test-partition proteins), unmasked text; weights from the published validation file
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 3]) as the paper; model draws default_rng([31415, 3, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms)
- Negative rule: both pools: GO-closest 34% window (cellular component, ancestor); anchors without an annotation in the branch draw from the full pool at random
- Coverage: 25 of 4547 training anchors without an annotation in the arm's GO branch draw full-pool random negatives
- Selected primary w (validation only): [0.4, 0.4, 0.4, 0.4, 0.4] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.5602 [0.5439, 0.5774] | 0.5602 [0.5436, 0.5778] | +0.0000 [-0.0035, +0.0041] |
| hard | 0.4604 [0.4312, 0.4898] | 0.4536 [0.4246, 0.4841] | -0.0068 [-0.0162, +0.0034] |
| easy | 0.5712 [0.5552, 0.5882] | 0.5723 [0.5558, 0.5896] | +0.0011 [-0.0026, +0.0053] |
| g1g0 | 0.6358 [0.6151, 0.6569] | 0.6470 [0.6269, 0.6673] | +0.0112 [+0.0056, +0.0176] |
| ap | 0.3280 [0.3117, 0.3456] | 0.3262 [0.3096, 0.3434] | -0.0019 [-0.0079, +0.0041] |
| rr | 0.4015 [0.3796, 0.4246] | 0.3996 [0.3789, 0.4227] | -0.0019 [-0.0131, +0.0094] |
| ndcg10 | 0.4225 [0.4072, 0.4380] | 0.4257 [0.4104, 0.4410] | +0.0032 [-0.0014, +0.0082] |
| p10 | 0.1519 [0.1422, 0.1610] | 0.1523 [0.1428, 0.1617] | +0.0004 [-0.0010, +0.0019] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | +0.0000 [-0.0035, +0.0041] | -0.0068 [-0.0162, +0.0034] | +0.0011 [-0.0026, +0.0053] | +0.0112 [+0.0056, +0.0176] | -0.0019 [-0.0079, +0.0041] | -0.0019 [-0.0131, +0.0094] | +0.0032 [-0.0014, +0.0082] | +0.0004 [-0.0010, +0.0019] |
| GZ-P | +0.0082 [+0.0021, +0.0148] | -0.0282 [-0.0457, -0.0108] | +0.0112 [+0.0052, +0.0178] | +0.0360 [+0.0265, +0.0466] | +0.0041 [-0.0036, +0.0117] | +0.0081 [-0.0043, +0.0211] | +0.0151 [+0.0085, +0.0220] | +0.0022 [-0.0008, +0.0051] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | -0.0007 [-0.0020, +0.0008] | -0.0100 [-0.0179, -0.0011] | -0.0107 [-0.0185, -0.0020] |
| hard | -0.0040 [-0.0087, +0.0008] | +0.0214 [+0.0077, +0.0351] | +0.0174 [+0.0040, +0.0306] |
| easy | -0.0003 [-0.0017, +0.0012] | -0.0127 [-0.0210, -0.0039] | -0.0131 [-0.0212, -0.0043] |
| g1g0 | +0.0035 [+0.0006, +0.0066] | -0.0300 [-0.0445, -0.0170] | -0.0266 [-0.0394, -0.0148] |
| ap | -0.0019 [-0.0062, +0.0020] | -0.0078 [-0.0168, +0.0030] | -0.0097 [-0.0175, -0.0016] |
| rr | -0.0004 [-0.0080, +0.0069] | -0.0079 [-0.0201, +0.0044] | -0.0084 [-0.0197, +0.0028] |
| ndcg10 | +0.0003 [-0.0027, +0.0032] | -0.0137 [-0.0225, -0.0047] | -0.0134 [-0.0210, -0.0058] |
| p10 | -0.0003 [-0.0016, +0.0009] | -0.0035 [-0.0067, -0.0005] | -0.0039 [-0.0070, -0.0007] |

Random-window control: pooled text 0.5701 [0.5542, 0.5869], Δ +0.0007 [-0.0025, +0.0045]; ap text 0.3359 [0.3189, 0.3552], Δ +0.0000 [-0.0055, +0.0057]; hard text 0.4390 [0.4088, 0.4687], Δ -0.0028 [-0.0112, +0.0061]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: inconclusive; ontology-guided negatives and the text-only level: lower
- ap: inconclusive; ontology-guided negatives and the text-only level: no detectable change
- hard: inconclusive; ontology-guided negatives and the text-only level: raise
