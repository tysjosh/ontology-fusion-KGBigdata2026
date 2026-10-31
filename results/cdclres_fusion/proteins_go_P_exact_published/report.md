# proteins · go_P_exact · published

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: published protein-disjoint split test (1,396 anchors, 22,341 pairs), unmasked protein text; weights from the published validation file (5,587 pairs)
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 1]) as the paper; model draws default_rng([31415, 1, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms); A-pub uses the paper's extra-model draws, then C3 for its f100 line
- Negative rule: both pools: GO-closest 34% window (biological process, exact); anchors without an annotation in the branch draw from the full pool at random
- Coverage: 0 of 4547 training anchors without an annotation in the arm's GO branch draw full-pool random negatives
- Selected primary w (validation only): [0.4, 0.4, 0.5, 0.4, 0.4] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.8469 [0.8324, 0.8610] | 0.8785 [0.8644, 0.8918] | +0.0315 [+0.0237, +0.0395] |
| hard | 0.8004 [0.7824, 0.8180] | 0.8336 [0.8151, 0.8503] | +0.0332 [+0.0229, +0.0435] |
| easy | 0.8847 [0.8711, 0.8973] | 0.9148 [0.9026, 0.9266] | +0.0301 [+0.0228, +0.0380] |
| g1g0 | 0.6526 [0.6398, 0.6672] | 0.6657 [0.6537, 0.6795] | +0.0131 [+0.0106, +0.0158] |
| ap | 0.6577 [0.6353, 0.6808] | 0.7104 [0.6862, 0.7337] | +0.0527 [+0.0354, +0.0694] |
| rr | 0.7045 [0.6805, 0.7288] | 0.7509 [0.7258, 0.7751] | +0.0464 [+0.0285, +0.0640] |
| ndcg10 | 0.7403 [0.7302, 0.7507] | 0.7627 [0.7533, 0.7718] | +0.0223 [+0.0179, +0.0268] |
| p10 | 0.0764 [0.0715, 0.0811] | 0.0782 [0.0732, 0.0832] | +0.0018 [+0.0011, +0.0026] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | +0.0315 [+0.0237, +0.0395] | +0.0332 [+0.0229, +0.0435] | +0.0301 [+0.0228, +0.0380] | +0.0131 [+0.0106, +0.0158] | +0.0527 [+0.0354, +0.0694] | +0.0464 [+0.0285, +0.0640] | +0.0223 [+0.0179, +0.0268] | +0.0018 [+0.0011, +0.0026] |
| GZ-P | +0.0276 [+0.0188, +0.0368] | +0.0250 [+0.0112, +0.0377] | +0.0316 [+0.0232, +0.0409] | +0.0381 [+0.0292, +0.0477] | +0.0372 [+0.0181, +0.0544] | +0.0303 [+0.0107, +0.0479] | +0.0357 [+0.0290, +0.0424] | +0.0020 [+0.0012, +0.0029] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | +0.0069 [+0.0026, +0.0112] | -0.0043 [-0.0116, +0.0031] | +0.0025 [-0.0034, +0.0088] |
| hard | +0.0076 [+0.0020, +0.0134] | -0.0012 [-0.0113, +0.0089] | +0.0064 [-0.0020, +0.0147] |
| easy | +0.0062 [+0.0001, +0.0120] | -0.0085 [-0.0166, +0.0001] | -0.0023 [-0.0088, +0.0038] |
| g1g0 | +0.0054 [+0.0041, +0.0068] | -0.0298 [-0.0366, -0.0234] | -0.0244 [-0.0307, -0.0183] |
| ap | +0.0127 [+0.0034, +0.0225] | -0.0119 [-0.0241, -0.0005] | +0.0009 [-0.0099, +0.0117] |
| rr | +0.0116 [+0.0013, +0.0231] | -0.0101 [-0.0244, +0.0027] | +0.0015 [-0.0098, +0.0128] |
| ndcg10 | +0.0076 [+0.0051, +0.0101] | -0.0210 [-0.0261, -0.0158] | -0.0135 [-0.0184, -0.0087] |
| p10 | +0.0002 [-0.0003, +0.0008] | -0.0002 [-0.0011, +0.0007] | +0.0000 [-0.0009, +0.0009] |

Random-window control: pooled text 0.8513 [0.8362, 0.8657], Δ +0.0247 [+0.0176, +0.0321]; ap text 0.6695 [0.6469, 0.6919], Δ +0.0400 [+0.0262, +0.0530]; hard text 0.8015 [0.7843, 0.8190], Δ +0.0256 [+0.0161, +0.0348]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: adds; larger gain; ontology-guided negatives and the text-only level: no detectable change
- ap: adds; larger gain; ontology-guided negatives and the text-only level: lower
- hard: adds; larger gain; ontology-guided negatives and the text-only level: no detectable change
