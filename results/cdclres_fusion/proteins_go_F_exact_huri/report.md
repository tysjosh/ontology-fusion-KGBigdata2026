# proteins · go_F_exact · huri

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: HuRI cohort (independent binary-screen interactions among test-partition proteins), unmasked text; weights from the published validation file
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 3]) as the paper; model draws default_rng([31415, 3, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms)
- Negative rule: both pools: GO-closest 34% window (molecular function, exact); anchors without an annotation in the branch draw from the full pool at random
- Coverage: 486 of 4547 training anchors without an annotation in the arm's GO branch draw full-pool random negatives
- Selected primary w (validation only): [0.4, 0.4, 0.4, 0.4, 0.4] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.5643 [0.5478, 0.5822] | 0.5637 [0.5465, 0.5817] | -0.0006 [-0.0039, +0.0030] |
| hard | 0.4557 [0.4267, 0.4854] | 0.4470 [0.4184, 0.4771] | -0.0087 [-0.0186, +0.0012] |
| easy | 0.5751 [0.5581, 0.5934] | 0.5757 [0.5590, 0.5938] | +0.0006 [-0.0028, +0.0042] |
| g1g0 | 0.6464 [0.6267, 0.6665] | 0.6572 [0.6371, 0.6770] | +0.0108 [+0.0052, +0.0171] |
| ap | 0.3338 [0.3176, 0.3522] | 0.3308 [0.3146, 0.3488] | -0.0031 [-0.0099, +0.0035] |
| rr | 0.4082 [0.3861, 0.4317] | 0.4030 [0.3818, 0.4265] | -0.0052 [-0.0166, +0.0061] |
| ndcg10 | 0.4304 [0.4145, 0.4477] | 0.4327 [0.4163, 0.4499] | +0.0023 [-0.0030, +0.0074] |
| p10 | 0.1540 [0.1440, 0.1645] | 0.1540 [0.1438, 0.1647] | +0.0001 [-0.0012, +0.0014] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | -0.0006 [-0.0039, +0.0030] | -0.0087 [-0.0186, +0.0012] | +0.0006 [-0.0028, +0.0042] | +0.0108 [+0.0052, +0.0171] | -0.0031 [-0.0099, +0.0035] | -0.0052 [-0.0166, +0.0061] | +0.0023 [-0.0030, +0.0074] | +0.0001 [-0.0012, +0.0014] |
| GZ-P | +0.0066 [+0.0005, +0.0133] | -0.0281 [-0.0463, -0.0102] | +0.0097 [+0.0037, +0.0165] | +0.0361 [+0.0258, +0.0476] | +0.0000 [-0.0084, +0.0089] | +0.0009 [-0.0138, +0.0151] | +0.0130 [+0.0053, +0.0211] | +0.0022 [-0.0011, +0.0056] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | -0.0014 [-0.0029, +0.0002] | -0.0058 [-0.0144, +0.0036] | -0.0072 [-0.0155, +0.0020] |
| hard | -0.0059 [-0.0127, +0.0006] | +0.0168 [-0.0006, +0.0331] | +0.0109 [-0.0050, +0.0262] |
| easy | -0.0008 [-0.0026, +0.0010] | -0.0088 [-0.0177, +0.0009] | -0.0096 [-0.0183, -0.0002] |
| g1g0 | +0.0031 [+0.0004, +0.0062] | -0.0194 [-0.0328, -0.0062] | -0.0163 [-0.0289, -0.0041] |
| ap | -0.0031 [-0.0067, +0.0007] | -0.0020 [-0.0113, +0.0070] | -0.0051 [-0.0139, +0.0038] |
| rr | -0.0037 [-0.0111, +0.0041] | -0.0013 [-0.0150, +0.0119] | -0.0050 [-0.0176, +0.0068] |
| ndcg10 | -0.0006 [-0.0033, +0.0021] | -0.0058 [-0.0145, +0.0032] | -0.0064 [-0.0144, +0.0021] |
| p10 | -0.0007 [-0.0021, +0.0009] | -0.0015 [-0.0054, +0.0028] | -0.0021 [-0.0062, +0.0024] |

Random-window control: pooled text 0.5701 [0.5542, 0.5869], Δ +0.0007 [-0.0025, +0.0045]; ap text 0.3359 [0.3189, 0.3552], Δ +0.0000 [-0.0055, +0.0057]; hard text 0.4390 [0.4088, 0.4687], Δ -0.0028 [-0.0112, +0.0061]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: inconclusive; ontology-guided negatives and the text-only level: no detectable change
- ap: inconclusive; ontology-guided negatives and the text-only level: no detectable change
- hard: inconclusive; ontology-guided negatives and the text-only level: no detectable change
