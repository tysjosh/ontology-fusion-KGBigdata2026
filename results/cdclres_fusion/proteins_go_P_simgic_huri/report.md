# proteins · go_P_simgic · huri

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: HuRI cohort (independent binary-screen interactions among test-partition proteins), unmasked text; weights from the published validation file
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 3]) as the paper; model draws default_rng([31415, 3, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms)
- Negative rule: both pools: GO-closest 34% window (biological process, simgic); anchors without an annotation in the branch draw from the full pool at random
- Coverage: 0 of 4547 training anchors without an annotation in the arm's GO branch draw full-pool random negatives
- Selected primary w (validation only): [0.4, 0.3, 0.4, 0.4, 0.3] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.5665 [0.5508, 0.5833] | 0.5668 [0.5502, 0.5844] | +0.0002 [-0.0031, +0.0039] |
| hard | 0.4563 [0.4264, 0.4866] | 0.4494 [0.4201, 0.4803] | -0.0069 [-0.0164, +0.0026] |
| easy | 0.5782 [0.5620, 0.5953] | 0.5795 [0.5622, 0.5975] | +0.0013 [-0.0020, +0.0052] |
| g1g0 | 0.6440 [0.6250, 0.6623] | 0.6554 [0.6368, 0.6738] | +0.0114 [+0.0059, +0.0175] |
| ap | 0.3331 [0.3170, 0.3503] | 0.3316 [0.3152, 0.3490] | -0.0015 [-0.0070, +0.0040] |
| rr | 0.4065 [0.3845, 0.4296] | 0.4057 [0.3844, 0.4292] | -0.0008 [-0.0109, +0.0091] |
| ndcg10 | 0.4291 [0.4138, 0.4443] | 0.4321 [0.4167, 0.4482] | +0.0031 [-0.0011, +0.0077] |
| p10 | 0.1552 [0.1454, 0.1651] | 0.1553 [0.1455, 0.1651] | +0.0001 [-0.0014, +0.0016] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | +0.0002 [-0.0031, +0.0039] | -0.0069 [-0.0164, +0.0026] | +0.0013 [-0.0020, +0.0052] | +0.0114 [+0.0059, +0.0175] | -0.0015 [-0.0070, +0.0040] | -0.0008 [-0.0109, +0.0091] | +0.0031 [-0.0011, +0.0077] | +0.0001 [-0.0014, +0.0016] |
| GZ-P | +0.0086 [+0.0025, +0.0155] | -0.0291 [-0.0480, -0.0115] | +0.0119 [+0.0056, +0.0191] | +0.0360 [+0.0256, +0.0492] | +0.0017 [-0.0062, +0.0102] | +0.0053 [-0.0095, +0.0216] | +0.0126 [+0.0052, +0.0201] | +0.0002 [-0.0030, +0.0031] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | -0.0005 [-0.0019, +0.0010] | -0.0036 [-0.0118, +0.0048] | -0.0041 [-0.0120, +0.0038] |
| hard | -0.0041 [-0.0098, +0.0013] | +0.0173 [+0.0007, +0.0324] | +0.0133 [-0.0015, +0.0273] |
| easy | -0.0001 [-0.0016, +0.0013] | -0.0057 [-0.0135, +0.0026] | -0.0059 [-0.0134, +0.0021] |
| g1g0 | +0.0037 [+0.0012, +0.0062] | -0.0218 [-0.0328, -0.0110] | -0.0181 [-0.0279, -0.0085] |
| ap | -0.0015 [-0.0052, +0.0022] | -0.0028 [-0.0109, +0.0054] | -0.0043 [-0.0118, +0.0027] |
| rr | +0.0006 [-0.0060, +0.0074] | -0.0029 [-0.0163, +0.0096] | -0.0023 [-0.0146, +0.0087] |
| ndcg10 | +0.0001 [-0.0025, +0.0028] | -0.0071 [-0.0147, +0.0005] | -0.0070 [-0.0137, +0.0000] |
| p10 | -0.0006 [-0.0020, +0.0007] | -0.0003 [-0.0034, +0.0028] | -0.0009 [-0.0040, +0.0021] |

Random-window control: pooled text 0.5701 [0.5542, 0.5869], Δ +0.0007 [-0.0025, +0.0045]; ap text 0.3359 [0.3189, 0.3552], Δ +0.0000 [-0.0055, +0.0057]; hard text 0.4390 [0.4088, 0.4687], Δ -0.0028 [-0.0112, +0.0061]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: inconclusive; ontology-guided negatives and the text-only level: no detectable change
- ap: inconclusive; ontology-guided negatives and the text-only level: no detectable change
- hard: inconclusive; ontology-guided negatives and the text-only level: raise
