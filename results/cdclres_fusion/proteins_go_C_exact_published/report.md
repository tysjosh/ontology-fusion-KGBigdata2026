# proteins · go_C_exact · published

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: published protein-disjoint split test (1,396 anchors, 22,341 pairs), unmasked protein text; weights from the published validation file (5,587 pairs)
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 1]) as the paper; model draws default_rng([31415, 1, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms); A-pub uses the paper's extra-model draws, then C3 for its f100 line
- Negative rule: both pools: GO-closest 34% window (cellular component, exact); anchors without an annotation in the branch draw from the full pool at random
- Coverage: 25 of 4547 training anchors without an annotation in the arm's GO branch draw full-pool random negatives
- Selected primary w (validation only): [0.4, 0.4, 0.4, 0.3, 0.4] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.8449 [0.8303, 0.8592] | 0.8732 [0.8591, 0.8870] | +0.0284 [+0.0206, +0.0364] |
| hard | 0.8003 [0.7825, 0.8174] | 0.8294 [0.8117, 0.8463] | +0.0291 [+0.0191, +0.0391] |
| easy | 0.8820 [0.8679, 0.8954] | 0.9101 [0.8977, 0.9225] | +0.0281 [+0.0209, +0.0360] |
| g1g0 | 0.6529 [0.6383, 0.6684] | 0.6639 [0.6501, 0.6784] | +0.0110 [+0.0086, +0.0136] |
| ap | 0.6639 [0.6405, 0.6872] | 0.7075 [0.6843, 0.7300] | +0.0436 [+0.0286, +0.0590] |
| rr | 0.7101 [0.6852, 0.7349] | 0.7470 [0.7223, 0.7711] | +0.0369 [+0.0211, +0.0526] |
| ndcg10 | 0.7443 [0.7342, 0.7546] | 0.7624 [0.7526, 0.7719] | +0.0180 [+0.0144, +0.0217] |
| p10 | 0.0760 [0.0711, 0.0809] | 0.0779 [0.0729, 0.0828] | +0.0019 [+0.0012, +0.0026] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | +0.0284 [+0.0206, +0.0364] | +0.0291 [+0.0191, +0.0391] | +0.0281 [+0.0209, +0.0360] | +0.0110 [+0.0086, +0.0136] | +0.0436 [+0.0286, +0.0590] | +0.0369 [+0.0211, +0.0526] | +0.0180 [+0.0144, +0.0217] | +0.0019 [+0.0012, +0.0026] |
| GZ-P | +0.0289 [+0.0207, +0.0382] | +0.0260 [+0.0142, +0.0381] | +0.0331 [+0.0248, +0.0424] | +0.0343 [+0.0256, +0.0435] | +0.0378 [+0.0215, +0.0528] | +0.0314 [+0.0137, +0.0475] | +0.0317 [+0.0254, +0.0386] | +0.0022 [+0.0014, +0.0032] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | +0.0037 [+0.0007, +0.0068] | -0.0064 [-0.0128, -0.0004] | -0.0027 [-0.0076, +0.0023] |
| hard | +0.0035 [-0.0016, +0.0083] | -0.0012 [-0.0102, +0.0085] | +0.0022 [-0.0053, +0.0096] |
| easy | +0.0042 [+0.0001, +0.0082] | -0.0112 [-0.0181, -0.0047] | -0.0070 [-0.0123, -0.0018] |
| g1g0 | +0.0033 [+0.0019, +0.0049] | -0.0296 [-0.0383, -0.0215] | -0.0262 [-0.0346, -0.0188] |
| ap | +0.0036 [-0.0047, +0.0111] | -0.0056 [-0.0156, +0.0040] | -0.0020 [-0.0100, +0.0056] |
| rr | +0.0021 [-0.0072, +0.0105] | -0.0045 [-0.0149, +0.0059] | -0.0024 [-0.0107, +0.0055] |
| ndcg10 | +0.0033 [+0.0011, +0.0054] | -0.0170 [-0.0230, -0.0116] | -0.0138 [-0.0190, -0.0090] |
| p10 | +0.0003 [-0.0001, +0.0007] | -0.0006 [-0.0014, +0.0001] | -0.0003 [-0.0011, +0.0003] |

Random-window control: pooled text 0.8513 [0.8362, 0.8657], Δ +0.0247 [+0.0176, +0.0321]; ap text 0.6695 [0.6469, 0.6919], Δ +0.0400 [+0.0262, +0.0530]; hard text 0.8015 [0.7843, 0.8190], Δ +0.0256 [+0.0161, +0.0348]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: adds; larger gain; ontology-guided negatives and the text-only level: lower
- ap: adds; similar gain; ontology-guided negatives and the text-only level: no detectable change
- hard: adds; similar gain; ontology-guided negatives and the text-only level: no detectable change
