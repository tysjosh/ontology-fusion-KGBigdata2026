# proteins · go_C_ancestor · published

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: published protein-disjoint split test (1,396 anchors, 22,341 pairs), unmasked protein text; weights from the published validation file (5,587 pairs)
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 1]) as the paper; model draws default_rng([31415, 1, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms); A-pub uses the paper's extra-model draws, then C3 for its f100 line
- Negative rule: both pools: GO-closest 34% window (cellular component, ancestor); anchors without an annotation in the branch draw from the full pool at random
- Coverage: 25 of 4547 training anchors without an annotation in the arm's GO branch draw full-pool random negatives
- Selected primary w (validation only): [0.4, 0.4, 0.4, 0.4, 0.4] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.8458 [0.8312, 0.8603] | 0.8758 [0.8623, 0.8891] | +0.0300 [+0.0224, +0.0383] |
| hard | 0.7983 [0.7801, 0.8150] | 0.8312 [0.8141, 0.8475] | +0.0329 [+0.0226, +0.0439] |
| easy | 0.8842 [0.8697, 0.8974] | 0.9130 [0.9005, 0.9251] | +0.0288 [+0.0218, +0.0366] |
| g1g0 | 0.6505 [0.6396, 0.6602] | 0.6619 [0.6516, 0.6713] | +0.0115 [+0.0094, +0.0137] |
| ap | 0.6651 [0.6421, 0.6869] | 0.7097 [0.6860, 0.7317] | +0.0446 [+0.0294, +0.0598] |
| rr | 0.7124 [0.6884, 0.7362] | 0.7496 [0.7254, 0.7736] | +0.0372 [+0.0212, +0.0532] |
| ndcg10 | 0.7421 [0.7331, 0.7508] | 0.7615 [0.7526, 0.7700] | +0.0194 [+0.0156, +0.0233] |
| p10 | 0.0763 [0.0713, 0.0812] | 0.0783 [0.0732, 0.0832] | +0.0019 [+0.0012, +0.0028] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | +0.0300 [+0.0224, +0.0383] | +0.0329 [+0.0226, +0.0439] | +0.0288 [+0.0218, +0.0366] | +0.0115 [+0.0094, +0.0137] | +0.0446 [+0.0294, +0.0598] | +0.0372 [+0.0212, +0.0532] | +0.0194 [+0.0156, +0.0233] | +0.0019 [+0.0012, +0.0028] |
| GZ-P | +0.0317 [+0.0229, +0.0417] | +0.0307 [+0.0186, +0.0438] | +0.0357 [+0.0271, +0.0453] | +0.0371 [+0.0322, +0.0427] | +0.0381 [+0.0224, +0.0539] | +0.0295 [+0.0126, +0.0464] | +0.0348 [+0.0298, +0.0398] | +0.0022 [+0.0014, +0.0031] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | +0.0053 [+0.0022, +0.0087] | -0.0054 [-0.0117, +0.0002] | -0.0001 [-0.0064, +0.0055] |
| hard | +0.0073 [+0.0017, +0.0125] | -0.0033 [-0.0110, +0.0040] | +0.0040 [-0.0038, +0.0108] |
| easy | +0.0049 [+0.0011, +0.0086] | -0.0090 [-0.0166, -0.0018] | -0.0041 [-0.0112, +0.0023] |
| g1g0 | +0.0038 [+0.0025, +0.0050] | -0.0320 [-0.0422, -0.0216] | -0.0282 [-0.0376, -0.0186] |
| ap | +0.0046 [-0.0034, +0.0128] | -0.0044 [-0.0163, +0.0065] | +0.0001 [-0.0096, +0.0094] |
| rr | +0.0024 [-0.0069, +0.0116] | -0.0022 [-0.0150, +0.0097] | +0.0002 [-0.0096, +0.0101] |
| ndcg10 | +0.0046 [+0.0028, +0.0064] | -0.0192 [-0.0250, -0.0134] | -0.0146 [-0.0203, -0.0091] |
| p10 | +0.0004 [-0.0002, +0.0009] | -0.0003 [-0.0011, +0.0004] | +0.0000 [-0.0008, +0.0008] |

Random-window control: pooled text 0.8513 [0.8362, 0.8657], Δ +0.0247 [+0.0176, +0.0321]; ap text 0.6695 [0.6469, 0.6919], Δ +0.0400 [+0.0262, +0.0530]; hard text 0.8015 [0.7843, 0.8190], Δ +0.0256 [+0.0161, +0.0348]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: adds; larger gain; ontology-guided negatives and the text-only level: no detectable change
- ap: adds; change in gain not detected; ontology-guided negatives and the text-only level: no detectable change
- hard: adds; larger gain; ontology-guided negatives and the text-only level: no detectable change
