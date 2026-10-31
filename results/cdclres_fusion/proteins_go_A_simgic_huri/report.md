# proteins · go_A_simgic · huri

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: HuRI cohort (independent binary-screen interactions among test-partition proteins), unmasked text; weights from the published validation file
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 3]) as the paper; model draws default_rng([31415, 3, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms)
- Negative rule: both pools: GO-closest 34% window (all three branches, simgic); anchors without an annotation in the branch draw from the full pool at random
- Coverage: 0 of 4547 training anchors without an annotation in the arm's GO branch draw full-pool random negatives
- Selected primary w (validation only): [0.3, 0.4, 0.4, 0.4, 0.4] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.5633 [0.5475, 0.5800] | 0.5633 [0.5472, 0.5809] | +0.0001 [-0.0036, +0.0042] |
| hard | 0.4574 [0.4275, 0.4884] | 0.4483 [0.4181, 0.4795] | -0.0091 [-0.0196, +0.0011] |
| easy | 0.5746 [0.5588, 0.5910] | 0.5760 [0.5596, 0.5932] | +0.0014 [-0.0023, +0.0057] |
| g1g0 | 0.6403 [0.6210, 0.6593] | 0.6515 [0.6325, 0.6700] | +0.0112 [+0.0056, +0.0171] |
| ap | 0.3281 [0.3126, 0.3454] | 0.3270 [0.3111, 0.3438] | -0.0011 [-0.0072, +0.0049] |
| rr | 0.4015 [0.3803, 0.4228] | 0.4002 [0.3789, 0.4235] | -0.0012 [-0.0123, +0.0098] |
| ndcg10 | 0.4243 [0.4092, 0.4398] | 0.4279 [0.4131, 0.4434] | +0.0037 [-0.0015, +0.0087] |
| p10 | 0.1529 [0.1435, 0.1622] | 0.1533 [0.1439, 0.1628] | +0.0003 [-0.0013, +0.0020] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | +0.0001 [-0.0036, +0.0042] | -0.0091 [-0.0196, +0.0011] | +0.0014 [-0.0023, +0.0057] | +0.0112 [+0.0056, +0.0171] | -0.0011 [-0.0072, +0.0049] | -0.0012 [-0.0123, +0.0098] | +0.0037 [-0.0015, +0.0087] | +0.0003 [-0.0013, +0.0020] |
| GZ-P | +0.0093 [+0.0027, +0.0167] | -0.0268 [-0.0466, -0.0081] | +0.0125 [+0.0056, +0.0201] | +0.0382 [+0.0279, +0.0504] | +0.0048 [-0.0040, +0.0136] | +0.0113 [-0.0054, +0.0277] | +0.0162 [+0.0077, +0.0248] | +0.0014 [-0.0022, +0.0045] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | -0.0007 [-0.0024, +0.0009] | -0.0069 [-0.0152, +0.0018] | -0.0075 [-0.0153, +0.0007] |
| hard | -0.0063 [-0.0127, -0.0004] | +0.0184 [+0.0034, +0.0339] | +0.0121 [-0.0015, +0.0251] |
| easy | -0.0000 [-0.0017, +0.0016] | -0.0094 [-0.0178, -0.0008] | -0.0094 [-0.0172, -0.0011] |
| g1g0 | +0.0035 [+0.0009, +0.0064] | -0.0255 [-0.0350, -0.0155] | -0.0220 [-0.0311, -0.0124] |
| ap | -0.0011 [-0.0049, +0.0025] | -0.0078 [-0.0159, +0.0003] | -0.0089 [-0.0162, -0.0020] |
| rr | +0.0002 [-0.0075, +0.0079] | -0.0080 [-0.0202, +0.0043] | -0.0078 [-0.0177, +0.0024] |
| ndcg10 | +0.0007 [-0.0024, +0.0037] | -0.0119 [-0.0201, -0.0041] | -0.0112 [-0.0181, -0.0045] |
| p10 | -0.0004 [-0.0015, +0.0007] | -0.0025 [-0.0062, +0.0008] | -0.0029 [-0.0065, +0.0003] |

Random-window control: pooled text 0.5701 [0.5542, 0.5869], Δ +0.0007 [-0.0025, +0.0045]; ap text 0.3359 [0.3189, 0.3552], Δ +0.0000 [-0.0055, +0.0057]; hard text 0.4390 [0.4088, 0.4687], Δ -0.0028 [-0.0112, +0.0061]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: inconclusive; ontology-guided negatives and the text-only level: no detectable change
- ap: inconclusive; ontology-guided negatives and the text-only level: no detectable change
- hard: inconclusive; ontology-guided negatives and the text-only level: raise
