# proteins · go_F_ancestor · huri

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: HuRI cohort (independent binary-screen interactions among test-partition proteins), unmasked text; weights from the published validation file
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 3]) as the paper; model draws default_rng([31415, 3, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms)
- Negative rule: both pools: GO-closest 34% window (molecular function, ancestor); anchors without an annotation in the branch draw from the full pool at random
- Coverage: 486 of 4547 training anchors without an annotation in the arm's GO branch draw full-pool random negatives
- Selected primary w (validation only): [0.4, 0.4, 0.4, 0.4, 0.4] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.5739 [0.5578, 0.5904] | 0.5733 [0.5573, 0.5904] | -0.0005 [-0.0039, +0.0034] |
| hard | 0.4617 [0.4310, 0.4932] | 0.4537 [0.4235, 0.4858] | -0.0080 [-0.0182, +0.0028] |
| easy | 0.5860 [0.5697, 0.6026] | 0.5865 [0.5704, 0.6038] | +0.0006 [-0.0027, +0.0045] |
| g1g0 | 0.6496 [0.6279, 0.6717] | 0.6583 [0.6365, 0.6799] | +0.0087 [+0.0036, +0.0140] |
| ap | 0.3388 [0.3216, 0.3566] | 0.3357 [0.3190, 0.3529] | -0.0032 [-0.0100, +0.0036] |
| rr | 0.4115 [0.3886, 0.4343] | 0.4077 [0.3857, 0.4304] | -0.0038 [-0.0166, +0.0092] |
| ndcg10 | 0.4365 [0.4203, 0.4519] | 0.4377 [0.4221, 0.4533] | +0.0013 [-0.0041, +0.0069] |
| p10 | 0.1563 [0.1467, 0.1660] | 0.1566 [0.1470, 0.1662] | +0.0003 [-0.0012, +0.0018] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | -0.0005 [-0.0039, +0.0034] | -0.0080 [-0.0182, +0.0028] | +0.0006 [-0.0027, +0.0045] | +0.0087 [+0.0036, +0.0140] | -0.0032 [-0.0100, +0.0036] | -0.0038 [-0.0166, +0.0092] | +0.0013 [-0.0041, +0.0069] | +0.0003 [-0.0012, +0.0018] |
| GZ-P | +0.0050 [+0.0002, +0.0110] | -0.0237 [-0.0437, -0.0057] | +0.0076 [+0.0025, +0.0142] | +0.0279 [+0.0187, +0.0391] | +0.0013 [-0.0070, +0.0093] | +0.0065 [-0.0069, +0.0206] | +0.0100 [+0.0035, +0.0180] | +0.0009 [-0.0017, +0.0040] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | -0.0013 [-0.0028, +0.0002] | +0.0037 [-0.0040, +0.0116] | +0.0024 [-0.0050, +0.0096] |
| hard | -0.0052 [-0.0118, +0.0007] | +0.0227 [+0.0084, +0.0382] | +0.0175 [+0.0041, +0.0316] |
| easy | -0.0008 [-0.0022, +0.0005] | +0.0021 [-0.0058, +0.0100] | +0.0012 [-0.0065, +0.0089] |
| g1g0 | +0.0010 [-0.0011, +0.0032] | -0.0162 [-0.0286, -0.0046] | -0.0152 [-0.0268, -0.0043] |
| ap | -0.0032 [-0.0082, +0.0010] | +0.0030 [-0.0066, +0.0126] | -0.0002 [-0.0074, +0.0069] |
| rr | -0.0024 [-0.0116, +0.0054] | +0.0021 [-0.0117, +0.0155] | -0.0003 [-0.0109, +0.0099] |
| ndcg10 | -0.0017 [-0.0053, +0.0016] | +0.0003 [-0.0088, +0.0083] | -0.0014 [-0.0084, +0.0053] |
| p10 | -0.0005 [-0.0017, +0.0010] | +0.0009 [-0.0024, +0.0040] | +0.0004 [-0.0030, +0.0038] |

Random-window control: pooled text 0.5701 [0.5542, 0.5869], Δ +0.0007 [-0.0025, +0.0045]; ap text 0.3359 [0.3189, 0.3552], Δ +0.0000 [-0.0055, +0.0057]; hard text 0.4390 [0.4088, 0.4687], Δ -0.0028 [-0.0112, +0.0061]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: inconclusive; ontology-guided negatives and the text-only level: no detectable change
- ap: inconclusive; ontology-guided negatives and the text-only level: no detectable change
- hard: inconclusive; ontology-guided negatives and the text-only level: raise
