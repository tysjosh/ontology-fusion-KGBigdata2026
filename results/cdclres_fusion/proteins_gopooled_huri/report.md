# proteins · gopooled · huri

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: HuRI cohort (independent binary-screen interactions among test-partition proteins), unmasked text; weights from the published validation file
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 3]) as the paper; model draws default_rng([31415, 3, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms)
- Negative rule: all 12 GO-guided rules pooled
- Selected primary w (validation only): [0.4, 0.4, 0.5, 0.4, 0.4, 0.3, 0.4, 0.4, 0.4, 0.3, 0.4, 0.3, 0.4, 0.4, 0.3, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.3, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.3, 0.4, 0.4, 0.4, 0.4, 0.4, 0.3, 0.4, 0.4, 0.3, 0.4, 0.4, 0.4, 0.3, 0.3, 0.3, 0.4, 0.4, 0.4, 0.4] (share w = 0: 0.00; 60 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.5643 [0.5500, 0.5792] | 0.5643 [0.5500, 0.5802] | +0.0000 [-0.0031, +0.0035] |
| hard | 0.4574 [0.4311, 0.4841] | 0.4497 [0.4225, 0.4778] | -0.0077 [-0.0160, +0.0010] |
| easy | 0.5756 [0.5612, 0.5909] | 0.5768 [0.5624, 0.5927] | +0.0012 [-0.0020, +0.0046] |
| g1g0 | 0.6410 [0.6241, 0.6585] | 0.6519 [0.6340, 0.6694] | +0.0108 [+0.0058, +0.0164] |
| ap | 0.3314 [0.3165, 0.3478] | 0.3300 [0.3150, 0.3459] | -0.0014 [-0.0067, +0.0040] |
| rr | 0.4058 [0.3857, 0.4270] | 0.4042 [0.3837, 0.4259] | -0.0016 [-0.0113, +0.0079] |
| ndcg10 | 0.4275 [0.4135, 0.4422] | 0.4306 [0.4163, 0.4448] | +0.0031 [-0.0011, +0.0077] |
| p10 | 0.1536 [0.1445, 0.1625] | 0.1539 [0.1449, 0.1630] | +0.0003 [-0.0008, +0.0015] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | +0.0000 [-0.0031, +0.0035] | -0.0077 [-0.0160, +0.0010] | +0.0012 [-0.0020, +0.0046] | +0.0108 [+0.0058, +0.0164] | -0.0014 [-0.0067, +0.0040] | -0.0016 [-0.0113, +0.0079] | +0.0031 [-0.0011, +0.0077] | +0.0003 [-0.0008, +0.0015] |
| GZ-P | +0.0080 [+0.0026, +0.0141] | -0.0262 [-0.0406, -0.0119] | +0.0111 [+0.0057, +0.0172] | +0.0353 [+0.0267, +0.0448] | +0.0025 [-0.0042, +0.0098] | +0.0063 [-0.0055, +0.0185] | +0.0137 [+0.0076, +0.0203] | +0.0017 [-0.0005, +0.0040] |

## Contrast with the random-window control (independent model draws, shared anchor draws (replicate difference))

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | -0.0007 [-0.0022, +0.0010] | -0.0059 [-0.0130, +0.0019] | -0.0066 [-0.0139, +0.0015] |
| hard | -0.0049 [-0.0097, +0.0008] | +0.0184 [+0.0044, +0.0322] | +0.0136 [+0.0007, +0.0264] |
| easy | -0.0002 [-0.0018, +0.0015] | -0.0083 [-0.0158, -0.0001] | -0.0086 [-0.0165, -0.0002] |
| g1g0 | +0.0031 [+0.0005, +0.0058] | -0.0248 [-0.0375, -0.0120] | -0.0216 [-0.0327, -0.0105] |
| ap | -0.0014 [-0.0043, +0.0015] | -0.0045 [-0.0131, +0.0039] | -0.0059 [-0.0140, +0.0020] |
| rr | -0.0001 [-0.0065, +0.0063] | -0.0037 [-0.0143, +0.0065] | -0.0038 [-0.0152, +0.0068] |
| ndcg10 | +0.0002 [-0.0020, +0.0023] | -0.0087 [-0.0160, -0.0015] | -0.0085 [-0.0157, -0.0013] |
| p10 | -0.0004 [-0.0016, +0.0008] | -0.0018 [-0.0053, +0.0014] | -0.0023 [-0.0060, +0.0013] |

Random-window control: pooled text 0.5701 [0.5542, 0.5869], Δ +0.0007 [-0.0025, +0.0045]; ap text 0.3359 [0.3189, 0.3552], Δ +0.0000 [-0.0055, +0.0057]; hard text 0.4390 [0.4088, 0.4687], Δ -0.0028 [-0.0112, +0.0061]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: inconclusive; ontology-guided negatives and the text-only level: no detectable change
- ap: inconclusive; ontology-guided negatives and the text-only level: no detectable change
- hard: inconclusive; ontology-guided negatives and the text-only level: raise
