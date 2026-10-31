# proteins · go_A_exact · published

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: published protein-disjoint split test (1,396 anchors, 22,341 pairs), unmasked protein text; weights from the published validation file (5,587 pairs)
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 1]) as the paper; model draws default_rng([31415, 1, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms); A-pub uses the paper's extra-model draws, then C3 for its f100 line
- Negative rule: both pools: GO-closest 34% window (all three branches, exact); anchors without an annotation in the branch draw from the full pool at random
- Coverage: 0 of 4547 training anchors without an annotation in the arm's GO branch draw full-pool random negatives
- Selected primary w (validation only): [0.4, 0.3, 0.4, 0.4, 0.3] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.8450 [0.8295, 0.8596] | 0.8743 [0.8603, 0.8877] | +0.0293 [+0.0221, +0.0375] |
| hard | 0.8004 [0.7821, 0.8183] | 0.8308 [0.8136, 0.8472] | +0.0304 [+0.0207, +0.0408] |
| easy | 0.8820 [0.8678, 0.8954] | 0.9106 [0.8979, 0.9226] | +0.0286 [+0.0219, +0.0361] |
| g1g0 | 0.6526 [0.6395, 0.6636] | 0.6630 [0.6503, 0.6738] | +0.0104 [+0.0085, +0.0125] |
| ap | 0.6646 [0.6415, 0.6868] | 0.7095 [0.6869, 0.7326] | +0.0450 [+0.0312, +0.0586] |
| rr | 0.7117 [0.6865, 0.7348] | 0.7505 [0.7259, 0.7747] | +0.0389 [+0.0234, +0.0544] |
| ndcg10 | 0.7440 [0.7344, 0.7534] | 0.7622 [0.7530, 0.7708] | +0.0182 [+0.0146, +0.0217] |
| p10 | 0.0761 [0.0711, 0.0809] | 0.0779 [0.0729, 0.0828] | +0.0018 [+0.0012, +0.0025] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | +0.0293 [+0.0221, +0.0375] | +0.0304 [+0.0207, +0.0408] | +0.0286 [+0.0219, +0.0361] | +0.0104 [+0.0085, +0.0125] | +0.0450 [+0.0312, +0.0586] | +0.0389 [+0.0234, +0.0544] | +0.0182 [+0.0146, +0.0217] | +0.0018 [+0.0012, +0.0025] |
| GZ-P | +0.0305 [+0.0211, +0.0402] | +0.0251 [+0.0123, +0.0382] | +0.0369 [+0.0280, +0.0469] | +0.0378 [+0.0301, +0.0450] | +0.0351 [+0.0181, +0.0514] | +0.0282 [+0.0109, +0.0450] | +0.0346 [+0.0282, +0.0411] | +0.0026 [+0.0017, +0.0035] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | +0.0047 [+0.0014, +0.0080] | -0.0063 [-0.0115, -0.0012] | -0.0016 [-0.0064, +0.0028] |
| hard | +0.0048 [+0.0001, +0.0098] | -0.0012 [-0.0083, +0.0062] | +0.0036 [-0.0027, +0.0098] |
| easy | +0.0046 [+0.0011, +0.0082] | -0.0111 [-0.0171, -0.0052] | -0.0065 [-0.0123, -0.0012] |
| g1g0 | +0.0027 [+0.0016, +0.0038] | -0.0298 [-0.0424, -0.0173] | -0.0271 [-0.0393, -0.0151] |
| ap | +0.0050 [-0.0029, +0.0129] | -0.0050 [-0.0149, +0.0048] | +0.0000 [-0.0085, +0.0081] |
| rr | +0.0041 [-0.0049, +0.0134] | -0.0029 [-0.0148, +0.0079] | +0.0011 [-0.0089, +0.0106] |
| ndcg10 | +0.0034 [+0.0010, +0.0057] | -0.0173 [-0.0247, -0.0098] | -0.0140 [-0.0206, -0.0076] |
| p10 | +0.0002 [-0.0003, +0.0007] | -0.0006 [-0.0015, +0.0003] | -0.0004 [-0.0013, +0.0004] |

Random-window control: pooled text 0.8513 [0.8362, 0.8657], Δ +0.0247 [+0.0176, +0.0321]; ap text 0.6695 [0.6469, 0.6919], Δ +0.0400 [+0.0262, +0.0530]; hard text 0.8015 [0.7843, 0.8190], Δ +0.0256 [+0.0161, +0.0348]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: adds; larger gain; ontology-guided negatives and the text-only level: lower
- ap: adds; change in gain not detected; ontology-guided negatives and the text-only level: no detectable change
- hard: adds; larger gain; ontology-guided negatives and the text-only level: no detectable change
