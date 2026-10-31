# proteins · go_F_simgic · huri

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: HuRI cohort (independent binary-screen interactions among test-partition proteins), unmasked text; weights from the published validation file
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 3]) as the paper; model draws default_rng([31415, 3, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms)
- Negative rule: both pools: GO-closest 34% window (molecular function, simgic); anchors without an annotation in the branch draw from the full pool at random
- Coverage: 486 of 4547 training anchors without an annotation in the arm's GO branch draw full-pool random negatives
- Selected primary w (validation only): [0.4, 0.4, 0.4, 0.4, 0.4] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.5710 [0.5549, 0.5875] | 0.5709 [0.5546, 0.5877] | -0.0002 [-0.0035, +0.0039] |
| hard | 0.4542 [0.4224, 0.4869] | 0.4477 [0.4172, 0.4793] | -0.0066 [-0.0172, +0.0042] |
| easy | 0.5829 [0.5671, 0.5997] | 0.5838 [0.5675, 0.6010] | +0.0009 [-0.0024, +0.0048] |
| g1g0 | 0.6494 [0.6283, 0.6703] | 0.6590 [0.6387, 0.6793] | +0.0096 [+0.0042, +0.0154] |
| ap | 0.3383 [0.3215, 0.3565] | 0.3363 [0.3191, 0.3545] | -0.0020 [-0.0089, +0.0048] |
| rr | 0.4143 [0.3923, 0.4377] | 0.4116 [0.3895, 0.4365] | -0.0027 [-0.0155, +0.0093] |
| ndcg10 | 0.4357 [0.4197, 0.4530] | 0.4380 [0.4217, 0.4551] | +0.0023 [-0.0028, +0.0074] |
| p10 | 0.1550 [0.1451, 0.1648] | 0.1552 [0.1454, 0.1652] | +0.0002 [-0.0013, +0.0018] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | -0.0002 [-0.0035, +0.0039] | -0.0066 [-0.0172, +0.0042] | +0.0009 [-0.0024, +0.0048] | +0.0096 [+0.0042, +0.0154] | -0.0020 [-0.0089, +0.0048] | -0.0027 [-0.0155, +0.0093] | +0.0023 [-0.0028, +0.0074] | +0.0002 [-0.0013, +0.0018] |
| GZ-P | +0.0069 [+0.0007, +0.0136] | -0.0210 [-0.0397, -0.0041] | +0.0093 [+0.0033, +0.0161] | +0.0308 [+0.0206, +0.0424] | +0.0008 [-0.0072, +0.0083] | +0.0015 [-0.0121, +0.0151] | +0.0107 [+0.0036, +0.0180] | +0.0018 [-0.0012, +0.0048] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | -0.0009 [-0.0021, +0.0003] | +0.0009 [-0.0052, +0.0073] | -0.0000 [-0.0058, +0.0062] |
| hard | -0.0037 [-0.0105, +0.0022] | +0.0152 [-0.0012, +0.0320] | +0.0115 [-0.0015, +0.0257] |
| easy | -0.0005 [-0.0018, +0.0007] | -0.0010 [-0.0073, +0.0054] | -0.0016 [-0.0075, +0.0047] |
| g1g0 | +0.0019 [+0.0001, +0.0039] | -0.0164 [-0.0255, -0.0077] | -0.0145 [-0.0233, -0.0061] |
| ap | -0.0020 [-0.0067, +0.0020] | +0.0025 [-0.0043, +0.0093] | +0.0004 [-0.0054, +0.0062] |
| rr | -0.0013 [-0.0101, +0.0067] | +0.0049 [-0.0057, +0.0152] | +0.0036 [-0.0057, +0.0132] |
| ndcg10 | -0.0006 [-0.0037, +0.0020] | -0.0005 [-0.0074, +0.0058] | -0.0012 [-0.0075, +0.0049] |
| p10 | -0.0005 [-0.0017, +0.0008] | -0.0005 [-0.0039, +0.0027] | -0.0010 [-0.0045, +0.0023] |

Random-window control: pooled text 0.5701 [0.5542, 0.5869], Δ +0.0007 [-0.0025, +0.0045]; ap text 0.3359 [0.3189, 0.3552], Δ +0.0000 [-0.0055, +0.0057]; hard text 0.4390 [0.4088, 0.4687], Δ -0.0028 [-0.0112, +0.0061]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: inconclusive; ontology-guided negatives and the text-only level: no detectable change
- ap: inconclusive; ontology-guided negatives and the text-only level: no detectable change
- hard: inconclusive; ontology-guided negatives and the text-only level: no detectable change
