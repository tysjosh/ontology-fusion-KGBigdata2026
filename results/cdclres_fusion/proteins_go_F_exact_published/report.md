# proteins · go_F_exact · published

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: published protein-disjoint split test (1,396 anchors, 22,341 pairs), unmasked protein text; weights from the published validation file (5,587 pairs)
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 1]) as the paper; model draws default_rng([31415, 1, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms); A-pub uses the paper's extra-model draws, then C3 for its f100 line
- Negative rule: both pools: GO-closest 34% window (molecular function, exact); anchors without an annotation in the branch draw from the full pool at random
- Coverage: 486 of 4547 training anchors without an annotation in the arm's GO branch draw full-pool random negatives
- Selected primary w (validation only): [0.4, 0.4, 0.4, 0.4, 0.4] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.8529 [0.8381, 0.8670] | 0.8807 [0.8671, 0.8942] | +0.0278 [+0.0200, +0.0357] |
| hard | 0.8104 [0.7933, 0.8273] | 0.8388 [0.8212, 0.8554] | +0.0284 [+0.0186, +0.0383] |
| easy | 0.8880 [0.8739, 0.9012] | 0.9145 [0.9024, 0.9267] | +0.0265 [+0.0195, +0.0338] |
| g1g0 | 0.6543 [0.6425, 0.6656] | 0.6659 [0.6548, 0.6769] | +0.0116 [+0.0093, +0.0142] |
| ap | 0.6701 [0.6464, 0.6930] | 0.7134 [0.6881, 0.7358] | +0.0433 [+0.0270, +0.0590] |
| rr | 0.7164 [0.6917, 0.7401] | 0.7524 [0.7264, 0.7765] | +0.0360 [+0.0187, +0.0526] |
| ndcg10 | 0.7445 [0.7352, 0.7538] | 0.7634 [0.7544, 0.7720] | +0.0189 [+0.0148, +0.0229] |
| p10 | 0.0768 [0.0719, 0.0817] | 0.0784 [0.0734, 0.0833] | +0.0016 [+0.0009, +0.0023] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | +0.0278 [+0.0200, +0.0357] | +0.0284 [+0.0186, +0.0383] | +0.0265 [+0.0195, +0.0338] | +0.0116 [+0.0093, +0.0142] | +0.0433 [+0.0270, +0.0590] | +0.0360 [+0.0187, +0.0526] | +0.0189 [+0.0148, +0.0229] | +0.0016 [+0.0009, +0.0023] |
| GZ-P | +0.0248 [+0.0160, +0.0343] | +0.0165 [+0.0045, +0.0286] | +0.0316 [+0.0231, +0.0406] | +0.0373 [+0.0315, +0.0433] | +0.0285 [+0.0113, +0.0455] | +0.0220 [+0.0039, +0.0394] | +0.0333 [+0.0278, +0.0390] | +0.0020 [+0.0011, +0.0029] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | +0.0031 [-0.0008, +0.0070] | +0.0016 [-0.0061, +0.0093] | +0.0048 [-0.0014, +0.0113] |
| hard | +0.0028 [-0.0023, +0.0080] | +0.0088 [-0.0007, +0.0178] | +0.0116 [+0.0035, +0.0207] |
| easy | +0.0026 [-0.0023, +0.0070] | -0.0051 [-0.0135, +0.0034] | -0.0026 [-0.0092, +0.0041] |
| g1g0 | +0.0039 [+0.0027, +0.0051] | -0.0281 [-0.0366, -0.0202] | -0.0242 [-0.0322, -0.0167] |
| ap | +0.0033 [-0.0048, +0.0115] | +0.0006 [-0.0091, +0.0105] | +0.0039 [-0.0051, +0.0138] |
| rr | +0.0012 [-0.0085, +0.0108] | +0.0018 [-0.0089, +0.0123] | +0.0030 [-0.0070, +0.0129] |
| ndcg10 | +0.0041 [+0.0019, +0.0062] | -0.0169 [-0.0225, -0.0116] | -0.0128 [-0.0178, -0.0081] |
| p10 | -0.0000 [-0.0006, +0.0006] | +0.0002 [-0.0009, +0.0013] | +0.0001 [-0.0008, +0.0011] |

Random-window control: pooled text 0.8513 [0.8362, 0.8657], Δ +0.0247 [+0.0176, +0.0321]; ap text 0.6695 [0.6469, 0.6919], Δ +0.0400 [+0.0262, +0.0530]; hard text 0.8015 [0.7843, 0.8190], Δ +0.0256 [+0.0161, +0.0348]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: adds; similar gain; ontology-guided negatives and the text-only level: no detectable change
- ap: adds; change in gain not detected; ontology-guided negatives and the text-only level: no detectable change
- hard: adds; similar gain; ontology-guided negatives and the text-only level: no detectable change
