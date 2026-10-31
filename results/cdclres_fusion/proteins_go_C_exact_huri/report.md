# proteins · go_C_exact · huri

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: HuRI cohort (independent binary-screen interactions among test-partition proteins), unmasked text; weights from the published validation file
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 3]) as the paper; model draws default_rng([31415, 3, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms)
- Negative rule: both pools: GO-closest 34% window (cellular component, exact); anchors without an annotation in the branch draw from the full pool at random
- Coverage: 25 of 4547 training anchors without an annotation in the arm's GO branch draw full-pool random negatives
- Selected primary w (validation only): [0.4, 0.4, 0.4, 0.3, 0.4] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.5601 [0.5445, 0.5764] | 0.5607 [0.5446, 0.5778] | +0.0006 [-0.0029, +0.0046] |
| hard | 0.4551 [0.4237, 0.4878] | 0.4477 [0.4170, 0.4791] | -0.0074 [-0.0162, +0.0017] |
| easy | 0.5713 [0.5555, 0.5878] | 0.5732 [0.5568, 0.5906] | +0.0019 [-0.0018, +0.0061] |
| g1g0 | 0.6346 [0.6088, 0.6583] | 0.6456 [0.6212, 0.6683] | +0.0110 [+0.0054, +0.0175] |
| ap | 0.3290 [0.3133, 0.3465] | 0.3281 [0.3115, 0.3460] | -0.0009 [-0.0077, +0.0056] |
| rr | 0.4061 [0.3846, 0.4300] | 0.4050 [0.3837, 0.4291] | -0.0011 [-0.0129, +0.0110] |
| ndcg10 | 0.4242 [0.4085, 0.4404] | 0.4277 [0.4118, 0.4437] | +0.0035 [-0.0017, +0.0090] |
| p10 | 0.1518 [0.1425, 0.1614] | 0.1523 [0.1431, 0.1619] | +0.0004 [-0.0011, +0.0021] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | +0.0006 [-0.0029, +0.0046] | -0.0074 [-0.0162, +0.0017] | +0.0019 [-0.0018, +0.0061] | +0.0110 [+0.0054, +0.0175] | -0.0009 [-0.0077, +0.0056] | -0.0011 [-0.0129, +0.0110] | +0.0035 [-0.0017, +0.0090] | +0.0004 [-0.0011, +0.0021] |
| GZ-P | +0.0083 [+0.0024, +0.0145] | -0.0213 [-0.0361, -0.0076] | +0.0112 [+0.0052, +0.0175] | +0.0333 [+0.0222, +0.0467] | +0.0029 [-0.0048, +0.0106] | +0.0048 [-0.0085, +0.0189] | +0.0134 [+0.0061, +0.0217] | +0.0022 [-0.0005, +0.0051] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | -0.0001 [-0.0015, +0.0012] | -0.0101 [-0.0183, -0.0010] | -0.0102 [-0.0182, -0.0015] |
| hard | -0.0046 [-0.0108, +0.0010] | +0.0162 [-0.0017, +0.0326] | +0.0116 [-0.0045, +0.0273] |
| easy | +0.0005 [-0.0008, +0.0019] | -0.0126 [-0.0212, -0.0034] | -0.0122 [-0.0205, -0.0031] |
| g1g0 | +0.0033 [+0.0005, +0.0064] | -0.0312 [-0.0438, -0.0190] | -0.0279 [-0.0388, -0.0172] |
| ap | -0.0009 [-0.0058, +0.0036] | -0.0069 [-0.0162, +0.0030] | -0.0078 [-0.0152, +0.0000] |
| rr | +0.0004 [-0.0076, +0.0083] | -0.0033 [-0.0154, +0.0093] | -0.0030 [-0.0120, +0.0064] |
| ndcg10 | +0.0005 [-0.0024, +0.0035] | -0.0119 [-0.0209, -0.0035] | -0.0114 [-0.0192, -0.0039] |
| p10 | -0.0003 [-0.0015, +0.0009] | -0.0036 [-0.0076, +0.0002] | -0.0039 [-0.0081, +0.0002] |

Random-window control: pooled text 0.5701 [0.5542, 0.5869], Δ +0.0007 [-0.0025, +0.0045]; ap text 0.3359 [0.3189, 0.3552], Δ +0.0000 [-0.0055, +0.0057]; hard text 0.4390 [0.4088, 0.4687], Δ -0.0028 [-0.0112, +0.0061]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: inconclusive; ontology-guided negatives and the text-only level: lower
- ap: inconclusive; ontology-guided negatives and the text-only level: no detectable change
- hard: inconclusive; ontology-guided negatives and the text-only level: no detectable change
