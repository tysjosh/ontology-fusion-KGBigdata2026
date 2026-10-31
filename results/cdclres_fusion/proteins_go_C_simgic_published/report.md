# proteins · go_C_simgic · published

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: published protein-disjoint split test (1,396 anchors, 22,341 pairs), unmasked protein text; weights from the published validation file (5,587 pairs)
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 1]) as the paper; model draws default_rng([31415, 1, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms); A-pub uses the paper's extra-model draws, then C3 for its f100 line
- Negative rule: both pools: GO-closest 34% window (cellular component, simgic); anchors without an annotation in the branch draw from the full pool at random
- Coverage: 25 of 4547 training anchors without an annotation in the arm's GO branch draw full-pool random negatives
- Selected primary w (validation only): [0.3, 0.4, 0.4, 0.4, 0.4] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.8462 [0.8318, 0.8608] | 0.8760 [0.8622, 0.8892] | +0.0297 [+0.0220, +0.0375] |
| hard | 0.8011 [0.7836, 0.8180] | 0.8311 [0.8141, 0.8474] | +0.0300 [+0.0201, +0.0395] |
| easy | 0.8827 [0.8685, 0.8966] | 0.9125 [0.9001, 0.9248] | +0.0299 [+0.0226, +0.0376] |
| g1g0 | 0.6465 [0.6340, 0.6579] | 0.6584 [0.6465, 0.6692] | +0.0119 [+0.0098, +0.0142] |
| ap | 0.6671 [0.6443, 0.6893] | 0.7113 [0.6876, 0.7340] | +0.0442 [+0.0299, +0.0584] |
| rr | 0.7136 [0.6896, 0.7376] | 0.7520 [0.7274, 0.7765] | +0.0384 [+0.0225, +0.0543] |
| ndcg10 | 0.7401 [0.7303, 0.7502] | 0.7599 [0.7500, 0.7693] | +0.0197 [+0.0161, +0.0235] |
| p10 | 0.0762 [0.0714, 0.0810] | 0.0781 [0.0731, 0.0830] | +0.0019 [+0.0012, +0.0026] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | +0.0297 [+0.0220, +0.0375] | +0.0300 [+0.0201, +0.0395] | +0.0299 [+0.0226, +0.0376] | +0.0119 [+0.0098, +0.0142] | +0.0442 [+0.0299, +0.0584] | +0.0384 [+0.0225, +0.0543] | +0.0197 [+0.0161, +0.0235] | +0.0019 [+0.0012, +0.0026] |
| GZ-P | +0.0297 [+0.0206, +0.0395] | +0.0262 [+0.0137, +0.0390] | +0.0358 [+0.0272, +0.0454] | +0.0417 [+0.0348, +0.0496] | +0.0324 [+0.0152, +0.0492] | +0.0262 [+0.0077, +0.0441] | +0.0361 [+0.0300, +0.0425] | +0.0024 [+0.0014, +0.0034] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | +0.0050 [+0.0008, +0.0095] | -0.0050 [-0.0113, +0.0010] | +0.0000 [-0.0052, +0.0052] |
| hard | +0.0044 [-0.0008, +0.0097] | -0.0005 [-0.0089, +0.0082] | +0.0039 [-0.0030, +0.0112] |
| easy | +0.0059 [+0.0004, +0.0109] | -0.0105 [-0.0177, -0.0026] | -0.0046 [-0.0105, +0.0021] |
| g1g0 | +0.0042 [+0.0028, +0.0055] | -0.0360 [-0.0460, -0.0250] | -0.0318 [-0.0409, -0.0215] |
| ap | +0.0042 [-0.0043, +0.0124] | -0.0024 [-0.0132, +0.0083] | +0.0018 [-0.0065, +0.0098] |
| rr | +0.0036 [-0.0065, +0.0133] | -0.0010 [-0.0133, +0.0105] | +0.0026 [-0.0062, +0.0113] |
| ndcg10 | +0.0050 [+0.0026, +0.0072] | -0.0212 [-0.0278, -0.0138] | -0.0162 [-0.0228, -0.0094] |
| p10 | +0.0003 [-0.0002, +0.0008] | -0.0004 [-0.0013, +0.0005] | -0.0001 [-0.0010, +0.0007] |

Random-window control: pooled text 0.8513 [0.8362, 0.8657], Δ +0.0247 [+0.0176, +0.0321]; ap text 0.6695 [0.6469, 0.6919], Δ +0.0400 [+0.0262, +0.0530]; hard text 0.8015 [0.7843, 0.8190], Δ +0.0256 [+0.0161, +0.0348]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: adds; larger gain; ontology-guided negatives and the text-only level: no detectable change
- ap: adds; change in gain not detected; ontology-guided negatives and the text-only level: no detectable change
- hard: adds; similar gain; ontology-guided negatives and the text-only level: no detectable change
