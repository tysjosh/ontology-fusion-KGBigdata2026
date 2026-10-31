# proteins · go_A_simgic · published

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: published protein-disjoint split test (1,396 anchors, 22,341 pairs), unmasked protein text; weights from the published validation file (5,587 pairs)
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 1]) as the paper; model draws default_rng([31415, 1, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms); A-pub uses the paper's extra-model draws, then C3 for its f100 line
- Negative rule: both pools: GO-closest 34% window (all three branches, simgic); anchors without an annotation in the branch draw from the full pool at random
- Coverage: 0 of 4547 training anchors without an annotation in the arm's GO branch draw full-pool random negatives
- Selected primary w (validation only): [0.3, 0.4, 0.4, 0.4, 0.4] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.8455 [0.8297, 0.8605] | 0.8757 [0.8616, 0.8893] | +0.0303 [+0.0224, +0.0383] |
| hard | 0.7996 [0.7812, 0.8179] | 0.8315 [0.8135, 0.8485] | +0.0319 [+0.0216, +0.0423] |
| easy | 0.8832 [0.8688, 0.8971] | 0.9127 [0.9002, 0.9245] | +0.0294 [+0.0222, +0.0374] |
| g1g0 | 0.6533 [0.6424, 0.6636] | 0.6646 [0.6540, 0.6747] | +0.0113 [+0.0093, +0.0135] |
| ap | 0.6663 [0.6426, 0.6899] | 0.7098 [0.6854, 0.7329] | +0.0435 [+0.0288, +0.0577] |
| rr | 0.7132 [0.6887, 0.7373] | 0.7495 [0.7241, 0.7737] | +0.0363 [+0.0208, +0.0513] |
| ndcg10 | 0.7435 [0.7348, 0.7520] | 0.7624 [0.7537, 0.7708] | +0.0189 [+0.0152, +0.0226] |
| p10 | 0.0761 [0.0712, 0.0810] | 0.0780 [0.0730, 0.0830] | +0.0019 [+0.0012, +0.0027] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | +0.0303 [+0.0224, +0.0383] | +0.0319 [+0.0216, +0.0423] | +0.0294 [+0.0222, +0.0374] | +0.0113 [+0.0093, +0.0135] | +0.0435 [+0.0288, +0.0577] | +0.0363 [+0.0208, +0.0513] | +0.0189 [+0.0152, +0.0226] | +0.0019 [+0.0012, +0.0027] |
| GZ-P | +0.0326 [+0.0233, +0.0436] | +0.0288 [+0.0157, +0.0423] | +0.0379 [+0.0286, +0.0483] | +0.0403 [+0.0348, +0.0461] | +0.0369 [+0.0187, +0.0543] | +0.0282 [+0.0100, +0.0458] | +0.0363 [+0.0310, +0.0415] | +0.0027 [+0.0018, +0.0036] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | +0.0056 [+0.0022, +0.0093] | -0.0058 [-0.0106, -0.0009] | -0.0002 [-0.0049, +0.0045] |
| hard | +0.0063 [+0.0013, +0.0113] | -0.0020 [-0.0103, +0.0061] | +0.0044 [-0.0029, +0.0117] |
| easy | +0.0055 [+0.0018, +0.0095] | -0.0099 [-0.0150, -0.0044] | -0.0044 [-0.0089, +0.0001] |
| g1g0 | +0.0036 [+0.0025, +0.0047] | -0.0291 [-0.0341, -0.0233] | -0.0255 [-0.0302, -0.0201] |
| ap | +0.0035 [-0.0048, +0.0116] | -0.0032 [-0.0127, +0.0063] | +0.0003 [-0.0071, +0.0077] |
| rr | +0.0015 [-0.0071, +0.0103] | -0.0014 [-0.0117, +0.0084] | +0.0001 [-0.0077, +0.0077] |
| ndcg10 | +0.0041 [+0.0022, +0.0062] | -0.0178 [-0.0214, -0.0141] | -0.0137 [-0.0171, -0.0100] |
| p10 | +0.0003 [-0.0002, +0.0008] | -0.0005 [-0.0011, +0.0001] | -0.0002 [-0.0009, +0.0005] |

Random-window control: pooled text 0.8513 [0.8362, 0.8657], Δ +0.0247 [+0.0176, +0.0321]; ap text 0.6695 [0.6469, 0.6919], Δ +0.0400 [+0.0262, +0.0530]; hard text 0.8015 [0.7843, 0.8190], Δ +0.0256 [+0.0161, +0.0348]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: adds; larger gain; ontology-guided negatives and the text-only level: lower
- ap: adds; change in gain not detected; ontology-guided negatives and the text-only level: no detectable change
- hard: adds; larger gain; ontology-guided negatives and the text-only level: no detectable change
