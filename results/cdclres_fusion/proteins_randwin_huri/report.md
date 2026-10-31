# proteins · randwin · huri

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: HuRI cohort (independent binary-screen interactions among test-partition proteins), unmasked text; weights from the published validation file
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 3]) as the paper; model draws default_rng([31415, 3, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms)
- Negative rule: random 34% window in both pools
- Selected primary w (validation only): [0.3, 0.3, 0.4, 0.3, 0.4] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.5701 [0.5542, 0.5869] | 0.5709 [0.5546, 0.5879] | +0.0007 [-0.0025, +0.0045] |
| hard | 0.4390 [0.4088, 0.4687] | 0.4361 [0.4065, 0.4679] | -0.0028 [-0.0112, +0.0061] |
| easy | 0.5839 [0.5676, 0.6010] | 0.5853 [0.5686, 0.6026] | +0.0014 [-0.0018, +0.0052] |
| g1g0 | 0.6658 [0.6447, 0.6857] | 0.6735 [0.6531, 0.6931] | +0.0077 [+0.0031, +0.0130] |
| ap | 0.3359 [0.3189, 0.3552] | 0.3359 [0.3190, 0.3544] | +0.0000 [-0.0055, +0.0057] |
| rr | 0.4094 [0.3874, 0.4341] | 0.4080 [0.3861, 0.4318] | -0.0014 [-0.0116, +0.0089] |
| ndcg10 | 0.4362 [0.4205, 0.4529] | 0.4391 [0.4233, 0.4559] | +0.0029 [-0.0013, +0.0074] |
| p10 | 0.1554 [0.1458, 0.1647] | 0.1562 [0.1463, 0.1660] | +0.0007 [-0.0009, +0.0024] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | +0.0007 [-0.0025, +0.0045] | -0.0028 [-0.0112, +0.0061] | +0.0014 [-0.0018, +0.0052] | +0.0077 [+0.0031, +0.0130] | +0.0000 [-0.0055, +0.0057] | -0.0014 [-0.0116, +0.0089] | +0.0029 [-0.0013, +0.0074] | +0.0007 [-0.0009, +0.0024] |
| GZ-P | +0.0045 [-0.0010, +0.0106] | -0.0120 [-0.0263, +0.0022] | +0.0056 [+0.0001, +0.0117] | +0.0242 [+0.0149, +0.0356] | +0.0001 [-0.0078, +0.0078] | +0.0021 [-0.0107, +0.0149] | +0.0094 [+0.0029, +0.0163] | +0.0014 [-0.0012, +0.0042] |
