# proteins · go_P_ancestor · huri

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: HuRI cohort (independent binary-screen interactions among test-partition proteins), unmasked text; weights from the published validation file
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 3]) as the paper; model draws default_rng([31415, 3, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms)
- Negative rule: both pools: GO-closest 34% window (biological process, ancestor); anchors without an annotation in the branch draw from the full pool at random
- Coverage: 0 of 4547 training anchors without an annotation in the arm's GO branch draw full-pool random negatives
- Selected primary w (validation only): [0.3, 0.4, 0.4, 0.4, 0.3] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.5668 [0.5505, 0.5838] | 0.5667 [0.5500, 0.5846] | -0.0001 [-0.0036, +0.0041] |
| hard | 0.4611 [0.4328, 0.4909] | 0.4525 [0.4238, 0.4826] | -0.0086 [-0.0198, +0.0012] |
| easy | 0.5783 [0.5614, 0.5952] | 0.5794 [0.5623, 0.5975] | +0.0011 [-0.0024, +0.0053] |
| g1g0 | 0.6406 [0.6211, 0.6602] | 0.6514 [0.6313, 0.6709] | +0.0108 [+0.0050, +0.0173] |
| ap | 0.3326 [0.3166, 0.3506] | 0.3314 [0.3148, 0.3493] | -0.0012 [-0.0072, +0.0049] |
| rr | 0.4077 [0.3861, 0.4309] | 0.4058 [0.3844, 0.4298] | -0.0019 [-0.0127, +0.0089] |
| ndcg10 | 0.4276 [0.4124, 0.4440] | 0.4308 [0.4153, 0.4472] | +0.0032 [-0.0016, +0.0085] |
| p10 | 0.1542 [0.1448, 0.1638] | 0.1542 [0.1449, 0.1638] | +0.0001 [-0.0014, +0.0015] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | -0.0001 [-0.0036, +0.0041] | -0.0086 [-0.0198, +0.0012] | +0.0011 [-0.0024, +0.0053] | +0.0108 [+0.0050, +0.0173] | -0.0012 [-0.0072, +0.0049] | -0.0019 [-0.0127, +0.0089] | +0.0032 [-0.0016, +0.0085] | +0.0001 [-0.0014, +0.0015] |
| GZ-P | +0.0082 [+0.0017, +0.0155] | -0.0289 [-0.0466, -0.0113] | +0.0116 [+0.0050, +0.0190] | +0.0375 [+0.0275, +0.0487] | +0.0039 [-0.0039, +0.0125] | +0.0078 [-0.0059, +0.0232] | +0.0144 [+0.0063, +0.0228] | +0.0010 [-0.0024, +0.0045] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | -0.0008 [-0.0022, +0.0006] | -0.0034 [-0.0111, +0.0048] | -0.0042 [-0.0118, +0.0040] |
| hard | -0.0058 [-0.0124, -0.0002] | +0.0221 [+0.0066, +0.0371] | +0.0164 [+0.0020, +0.0294] |
| easy | -0.0003 [-0.0017, +0.0011] | -0.0056 [-0.0136, +0.0026] | -0.0059 [-0.0136, +0.0023] |
| g1g0 | +0.0031 [+0.0003, +0.0061] | -0.0252 [-0.0349, -0.0150] | -0.0221 [-0.0318, -0.0117] |
| ap | -0.0012 [-0.0051, +0.0025] | -0.0032 [-0.0109, +0.0046] | -0.0044 [-0.0123, +0.0034] |
| rr | -0.0005 [-0.0086, +0.0086] | -0.0017 [-0.0132, +0.0108] | -0.0022 [-0.0143, +0.0095] |
| ndcg10 | +0.0003 [-0.0031, +0.0035] | -0.0086 [-0.0158, -0.0016] | -0.0083 [-0.0146, -0.0019] |
| p10 | -0.0007 [-0.0018, +0.0006] | -0.0013 [-0.0047, +0.0021] | -0.0019 [-0.0053, +0.0015] |

Random-window control: pooled text 0.5701 [0.5542, 0.5869], Δ +0.0007 [-0.0025, +0.0045]; ap text 0.3359 [0.3189, 0.3552], Δ +0.0000 [-0.0055, +0.0057]; hard text 0.4390 [0.4088, 0.4687], Δ -0.0028 [-0.0112, +0.0061]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: inconclusive; ontology-guided negatives and the text-only level: no detectable change
- ap: inconclusive; ontology-guided negatives and the text-only level: no detectable change
- hard: inconclusive; ontology-guided negatives and the text-only level: raise
