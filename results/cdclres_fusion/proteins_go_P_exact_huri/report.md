# proteins · go_P_exact · huri

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: HuRI cohort (independent binary-screen interactions among test-partition proteins), unmasked text; weights from the published validation file
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 3]) as the paper; model draws default_rng([31415, 3, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms)
- Negative rule: both pools: GO-closest 34% window (biological process, exact); anchors without an annotation in the branch draw from the full pool at random
- Coverage: 0 of 4547 training anchors without an annotation in the arm's GO branch draw full-pool random negatives
- Selected primary w (validation only): [0.4, 0.4, 0.5, 0.4, 0.4] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.5572 [0.5396, 0.5756] | 0.5572 [0.5391, 0.5759] | +0.0000 [-0.0035, +0.0040] |
| hard | 0.4420 [0.4122, 0.4747] | 0.4334 [0.4036, 0.4653] | -0.0086 [-0.0196, +0.0026] |
| easy | 0.5691 [0.5508, 0.5879] | 0.5702 [0.5519, 0.5895] | +0.0011 [-0.0024, +0.0050] |
| g1g0 | 0.6487 [0.6274, 0.6689] | 0.6609 [0.6409, 0.6806] | +0.0122 [+0.0058, +0.0193] |
| ap | 0.3239 [0.3076, 0.3414] | 0.3248 [0.3085, 0.3423] | +0.0008 [-0.0058, +0.0076] |
| rr | 0.3972 [0.3760, 0.4197] | 0.4009 [0.3790, 0.4243] | +0.0037 [-0.0083, +0.0159] |
| ndcg10 | 0.4253 [0.4092, 0.4417] | 0.4300 [0.4134, 0.4466] | +0.0047 [-0.0005, +0.0101] |
| p10 | 0.1535 [0.1437, 0.1634] | 0.1540 [0.1446, 0.1639] | +0.0005 [-0.0011, +0.0022] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | +0.0000 [-0.0035, +0.0040] | -0.0086 [-0.0196, +0.0026] | +0.0011 [-0.0024, +0.0050] | +0.0122 [+0.0058, +0.0193] | +0.0008 [-0.0058, +0.0076] | +0.0037 [-0.0083, +0.0159] | +0.0047 [-0.0005, +0.0101] | +0.0005 [-0.0011, +0.0022] |
| GZ-P | +0.0087 [+0.0021, +0.0164] | -0.0223 [-0.0425, -0.0034] | +0.0116 [+0.0050, +0.0193] | +0.0342 [+0.0234, +0.0465] | +0.0047 [-0.0040, +0.0137] | +0.0104 [-0.0038, +0.0256] | +0.0152 [+0.0076, +0.0231] | +0.0027 [-0.0002, +0.0058] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | -0.0007 [-0.0024, +0.0010] | -0.0129 [-0.0240, -0.0018] | -0.0137 [-0.0247, -0.0028] |
| hard | -0.0058 [-0.0128, +0.0011] | +0.0030 [-0.0183, +0.0235] | -0.0028 [-0.0219, +0.0162] |
| easy | -0.0003 [-0.0021, +0.0016] | -0.0148 [-0.0266, -0.0034] | -0.0151 [-0.0264, -0.0038] |
| g1g0 | +0.0045 [+0.0014, +0.0079] | -0.0171 [-0.0309, -0.0041] | -0.0126 [-0.0248, -0.0001] |
| ap | +0.0008 [-0.0028, +0.0049] | -0.0119 [-0.0211, -0.0029] | -0.0111 [-0.0192, -0.0022] |
| rr | +0.0051 [-0.0027, +0.0125] | -0.0123 [-0.0266, +0.0012] | -0.0071 [-0.0191, +0.0050] |
| ndcg10 | +0.0017 [-0.0010, +0.0046] | -0.0109 [-0.0194, -0.0020] | -0.0092 [-0.0172, -0.0010] |
| p10 | -0.0002 [-0.0017, +0.0013] | -0.0019 [-0.0056, +0.0018] | -0.0022 [-0.0058, +0.0017] |

Random-window control: pooled text 0.5701 [0.5542, 0.5869], Δ +0.0007 [-0.0025, +0.0045]; ap text 0.3359 [0.3189, 0.3552], Δ +0.0000 [-0.0055, +0.0057]; hard text 0.4390 [0.4088, 0.4687], Δ -0.0028 [-0.0112, +0.0061]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: inconclusive; ontology-guided negatives and the text-only level: lower
- ap: inconclusive; ontology-guided negatives and the text-only level: lower
- hard: inconclusive; ontology-guided negatives and the text-only level: no detectable change
