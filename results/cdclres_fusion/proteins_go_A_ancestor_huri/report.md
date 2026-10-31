# proteins · go_A_ancestor · huri

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: HuRI cohort (independent binary-screen interactions among test-partition proteins), unmasked text; weights from the published validation file
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 3]) as the paper; model draws default_rng([31415, 3, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms)
- Negative rule: both pools: GO-closest 34% window (all three branches, ancestor); anchors without an annotation in the branch draw from the full pool at random
- Coverage: 0 of 4547 training anchors without an annotation in the arm's GO branch draw full-pool random negatives
- Selected primary w (validation only): [0.4, 0.4, 0.4, 0.3, 0.3] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.5634 [0.5472, 0.5808] | 0.5641 [0.5478, 0.5820] | +0.0007 [-0.0026, +0.0047] |
| hard | 0.4645 [0.4335, 0.4970] | 0.4589 [0.4285, 0.4907] | -0.0056 [-0.0139, +0.0036] |
| easy | 0.5739 [0.5572, 0.5911] | 0.5756 [0.5586, 0.5937] | +0.0017 [-0.0016, +0.0058] |
| g1g0 | 0.6332 [0.6105, 0.6546] | 0.6445 [0.6225, 0.6648] | +0.0114 [+0.0061, +0.0174] |
| ap | 0.3303 [0.3146, 0.3472] | 0.3305 [0.3144, 0.3478] | +0.0002 [-0.0054, +0.0061] |
| rr | 0.4049 [0.3841, 0.4277] | 0.4049 [0.3837, 0.4282] | -0.0000 [-0.0102, +0.0101] |
| ndcg10 | 0.4244 [0.4090, 0.4401] | 0.4285 [0.4130, 0.4443] | +0.0042 [-0.0004, +0.0090] |
| p10 | 0.1537 [0.1443, 0.1633] | 0.1538 [0.1445, 0.1632] | +0.0001 [-0.0016, +0.0017] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | +0.0007 [-0.0026, +0.0047] | -0.0056 [-0.0139, +0.0036] | +0.0017 [-0.0016, +0.0058] | +0.0114 [+0.0061, +0.0174] | +0.0002 [-0.0054, +0.0061] | -0.0000 [-0.0102, +0.0101] | +0.0042 [-0.0004, +0.0090] | +0.0001 [-0.0016, +0.0017] |
| GZ-P | +0.0096 [+0.0022, +0.0171] | -0.0286 [-0.0500, -0.0094] | +0.0130 [+0.0061, +0.0205] | +0.0404 [+0.0294, +0.0539] | +0.0034 [-0.0050, +0.0117] | +0.0089 [-0.0050, +0.0232] | +0.0158 [+0.0079, +0.0239] | +0.0016 [-0.0019, +0.0052] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | -0.0000 [-0.0015, +0.0015] | -0.0067 [-0.0159, +0.0032] | -0.0067 [-0.0152, +0.0027] |
| hard | -0.0027 [-0.0080, +0.0023] | +0.0255 [+0.0072, +0.0434] | +0.0228 [+0.0053, +0.0408] |
| easy | +0.0003 [-0.0012, +0.0020] | -0.0100 [-0.0189, -0.0004] | -0.0097 [-0.0182, -0.0003] |
| g1g0 | +0.0037 [+0.0013, +0.0063] | -0.0326 [-0.0427, -0.0228] | -0.0290 [-0.0390, -0.0196] |
| ap | +0.0001 [-0.0033, +0.0038] | -0.0055 [-0.0144, +0.0036] | -0.0054 [-0.0128, +0.0022] |
| rr | +0.0014 [-0.0052, +0.0081] | -0.0045 [-0.0164, +0.0067] | -0.0031 [-0.0140, +0.0077] |
| ndcg10 | +0.0012 [-0.0014, +0.0041] | -0.0118 [-0.0196, -0.0040] | -0.0106 [-0.0174, -0.0034] |
| p10 | -0.0007 [-0.0018, +0.0005] | -0.0017 [-0.0053, +0.0018] | -0.0024 [-0.0060, +0.0010] |

Random-window control: pooled text 0.5701 [0.5542, 0.5869], Δ +0.0007 [-0.0025, +0.0045]; ap text 0.3359 [0.3189, 0.3552], Δ +0.0000 [-0.0055, +0.0057]; hard text 0.4390 [0.4088, 0.4687], Δ -0.0028 [-0.0112, +0.0061]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: inconclusive; ontology-guided negatives and the text-only level: no detectable change
- ap: inconclusive; ontology-guided negatives and the text-only level: no detectable change
- hard: inconclusive; ontology-guided negatives and the text-only level: raise
