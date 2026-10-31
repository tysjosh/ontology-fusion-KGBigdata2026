# proteins · go_C_simgic · huri

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: HuRI cohort (independent binary-screen interactions among test-partition proteins), unmasked text; weights from the published validation file
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 3]) as the paper; model draws default_rng([31415, 3, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms)
- Negative rule: both pools: GO-closest 34% window (cellular component, simgic); anchors without an annotation in the branch draw from the full pool at random
- Coverage: 25 of 4547 training anchors without an annotation in the arm's GO branch draw full-pool random negatives
- Selected primary w (validation only): [0.3, 0.4, 0.4, 0.4, 0.4] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.5624 [0.5472, 0.5793] | 0.5622 [0.5469, 0.5795] | -0.0002 [-0.0035, +0.0037] |
| hard | 0.4610 [0.4314, 0.4913] | 0.4546 [0.4246, 0.4855] | -0.0064 [-0.0165, +0.0041] |
| easy | 0.5735 [0.5582, 0.5902] | 0.5744 [0.5589, 0.5914] | +0.0008 [-0.0025, +0.0047] |
| g1g0 | 0.6349 [0.6145, 0.6555] | 0.6453 [0.6255, 0.6652] | +0.0104 [+0.0051, +0.0165] |
| ap | 0.3297 [0.3139, 0.3475] | 0.3285 [0.3122, 0.3461] | -0.0011 [-0.0063, +0.0045] |
| rr | 0.4030 [0.3818, 0.4254] | 0.4022 [0.3809, 0.4257] | -0.0008 [-0.0113, +0.0098] |
| ndcg10 | 0.4235 [0.4083, 0.4394] | 0.4270 [0.4116, 0.4430] | +0.0036 [-0.0009, +0.0086] |
| p10 | 0.1516 [0.1422, 0.1607] | 0.1522 [0.1428, 0.1614] | +0.0006 [-0.0011, +0.0023] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | -0.0002 [-0.0035, +0.0037] | -0.0064 [-0.0165, +0.0041] | +0.0008 [-0.0025, +0.0047] | +0.0104 [+0.0051, +0.0165] | -0.0011 [-0.0063, +0.0045] | -0.0008 [-0.0113, +0.0098] | +0.0036 [-0.0009, +0.0086] | +0.0006 [-0.0011, +0.0023] |
| GZ-P | +0.0081 [+0.0013, +0.0155] | -0.0259 [-0.0469, -0.0066] | +0.0109 [+0.0041, +0.0185] | +0.0372 [+0.0263, +0.0506] | +0.0009 [-0.0086, +0.0096] | +0.0046 [-0.0098, +0.0191] | +0.0142 [+0.0059, +0.0226] | +0.0024 [-0.0016, +0.0065] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | -0.0009 [-0.0025, +0.0007] | -0.0077 [-0.0154, +0.0006] | -0.0087 [-0.0159, -0.0008] |
| hard | -0.0035 [-0.0088, +0.0019] | +0.0220 [+0.0075, +0.0368] | +0.0185 [+0.0036, +0.0327] |
| easy | -0.0006 [-0.0021, +0.0010] | -0.0104 [-0.0180, -0.0018] | -0.0110 [-0.0183, -0.0027] |
| g1g0 | +0.0027 [-0.0002, +0.0059] | -0.0309 [-0.0445, -0.0176] | -0.0283 [-0.0401, -0.0160] |
| ap | -0.0012 [-0.0054, +0.0032] | -0.0062 [-0.0150, +0.0030] | -0.0073 [-0.0144, -0.0003] |
| rr | +0.0006 [-0.0071, +0.0081] | -0.0064 [-0.0183, +0.0057] | -0.0058 [-0.0157, +0.0046] |
| ndcg10 | +0.0006 [-0.0024, +0.0039] | -0.0127 [-0.0218, -0.0039] | -0.0121 [-0.0194, -0.0045] |
| p10 | -0.0001 [-0.0016, +0.0012] | -0.0038 [-0.0076, -0.0001] | -0.0039 [-0.0079, +0.0000] |

Random-window control: pooled text 0.5701 [0.5542, 0.5869], Δ +0.0007 [-0.0025, +0.0045]; ap text 0.3359 [0.3189, 0.3552], Δ +0.0000 [-0.0055, +0.0057]; hard text 0.4390 [0.4088, 0.4687], Δ -0.0028 [-0.0112, +0.0061]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: inconclusive; ontology-guided negatives and the text-only level: no detectable change
- ap: inconclusive; ontology-guided negatives and the text-only level: no detectable change
- hard: inconclusive; ontology-guided negatives and the text-only level: raise
