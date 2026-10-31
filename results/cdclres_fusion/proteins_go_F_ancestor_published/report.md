# proteins · go_F_ancestor · published

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: published protein-disjoint split test (1,396 anchors, 22,341 pairs), unmasked protein text; weights from the published validation file (5,587 pairs)
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 1]) as the paper; model draws default_rng([31415, 1, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms); A-pub uses the paper's extra-model draws, then C3 for its f100 line
- Negative rule: both pools: GO-closest 34% window (molecular function, ancestor); anchors without an annotation in the branch draw from the full pool at random
- Coverage: 486 of 4547 training anchors without an annotation in the arm's GO branch draw full-pool random negatives
- Selected primary w (validation only): [0.4, 0.4, 0.4, 0.4, 0.4] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.8496 [0.8351, 0.8636] | 0.8770 [0.8633, 0.8903] | +0.0274 [+0.0201, +0.0352] |
| hard | 0.8020 [0.7844, 0.8193] | 0.8302 [0.8124, 0.8470] | +0.0281 [+0.0183, +0.0379] |
| easy | 0.8895 [0.8755, 0.9022] | 0.9158 [0.9035, 0.9274] | +0.0263 [+0.0197, +0.0337] |
| g1g0 | 0.6682 [0.6529, 0.6833] | 0.6783 [0.6636, 0.6928] | +0.0100 [+0.0079, +0.0124] |
| ap | 0.6699 [0.6470, 0.6922] | 0.7117 [0.6878, 0.7344] | +0.0417 [+0.0266, +0.0569] |
| rr | 0.7145 [0.6895, 0.7391] | 0.7503 [0.7257, 0.7741] | +0.0358 [+0.0198, +0.0514] |
| ndcg10 | 0.7528 [0.7416, 0.7632] | 0.7700 [0.7597, 0.7795] | +0.0172 [+0.0134, +0.0212] |
| p10 | 0.0764 [0.0715, 0.0813] | 0.0782 [0.0732, 0.0831] | +0.0017 [+0.0011, +0.0025] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | +0.0274 [+0.0201, +0.0352] | +0.0281 [+0.0183, +0.0379] | +0.0263 [+0.0197, +0.0337] | +0.0100 [+0.0079, +0.0124] | +0.0417 [+0.0266, +0.0569] | +0.0358 [+0.0198, +0.0514] | +0.0172 [+0.0134, +0.0212] | +0.0017 [+0.0011, +0.0025] |
| GZ-P | +0.0250 [+0.0166, +0.0344] | +0.0223 [+0.0110, +0.0342] | +0.0280 [+0.0190, +0.0382] | +0.0293 [+0.0204, +0.0391] | +0.0307 [+0.0153, +0.0461] | +0.0254 [+0.0097, +0.0406] | +0.0281 [+0.0207, +0.0359] | +0.0017 [+0.0009, +0.0026] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | +0.0027 [-0.0008, +0.0062] | -0.0017 [-0.0074, +0.0039] | +0.0010 [-0.0035, +0.0054] |
| hard | +0.0025 [-0.0016, +0.0069] | +0.0005 [-0.0061, +0.0074] | +0.0030 [-0.0027, +0.0093] |
| easy | +0.0023 [-0.0017, +0.0060] | -0.0036 [-0.0101, +0.0027] | -0.0013 [-0.0062, +0.0035] |
| g1g0 | +0.0023 [+0.0014, +0.0033] | -0.0142 [-0.0237, -0.0058] | -0.0118 [-0.0210, -0.0036] |
| ap | +0.0018 [-0.0062, +0.0097] | +0.0004 [-0.0093, +0.0094] | +0.0021 [-0.0048, +0.0089] |
| rr | +0.0010 [-0.0087, +0.0101] | -0.0001 [-0.0111, +0.0097] | +0.0009 [-0.0069, +0.0083] |
| ndcg10 | +0.0024 [+0.0005, +0.0044] | -0.0085 [-0.0155, -0.0028] | -0.0061 [-0.0123, -0.0010] |
| p10 | +0.0002 [-0.0003, +0.0006] | -0.0002 [-0.0010, +0.0007] | -0.0000 [-0.0008, +0.0007] |

Random-window control: pooled text 0.8513 [0.8362, 0.8657], Δ +0.0247 [+0.0176, +0.0321]; ap text 0.6695 [0.6469, 0.6919], Δ +0.0400 [+0.0262, +0.0530]; hard text 0.8015 [0.7843, 0.8190], Δ +0.0256 [+0.0161, +0.0348]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: adds; similar gain; ontology-guided negatives and the text-only level: no detectable change
- ap: adds; similar gain; ontology-guided negatives and the text-only level: no detectable change
- hard: adds; similar gain; ontology-guided negatives and the text-only level: no detectable change
