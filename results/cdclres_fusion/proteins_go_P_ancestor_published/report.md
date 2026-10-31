# proteins · go_P_ancestor · published

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: published protein-disjoint split test (1,396 anchors, 22,341 pairs), unmasked protein text; weights from the published validation file (5,587 pairs)
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 1]) as the paper; model draws default_rng([31415, 1, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms); A-pub uses the paper's extra-model draws, then C3 for its f100 line
- Negative rule: both pools: GO-closest 34% window (biological process, ancestor); anchors without an annotation in the branch draw from the full pool at random
- Coverage: 0 of 4547 training anchors without an annotation in the arm's GO branch draw full-pool random negatives
- Selected primary w (validation only): [0.3, 0.4, 0.4, 0.4, 0.3] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.8470 [0.8317, 0.8617] | 0.8751 [0.8611, 0.8886] | +0.0281 [+0.0210, +0.0358] |
| hard | 0.8005 [0.7818, 0.8184] | 0.8299 [0.8122, 0.8466] | +0.0294 [+0.0195, +0.0390] |
| easy | 0.8859 [0.8715, 0.8992] | 0.9134 [0.9007, 0.9255] | +0.0275 [+0.0210, +0.0345] |
| g1g0 | 0.6575 [0.6466, 0.6668] | 0.6686 [0.6579, 0.6783] | +0.0111 [+0.0090, +0.0132] |
| ap | 0.6676 [0.6440, 0.6910] | 0.7124 [0.6887, 0.7351] | +0.0449 [+0.0306, +0.0594] |
| rr | 0.7138 [0.6891, 0.7385] | 0.7524 [0.7278, 0.7762] | +0.0386 [+0.0235, +0.0537] |
| ndcg10 | 0.7460 [0.7373, 0.7547] | 0.7645 [0.7558, 0.7730] | +0.0185 [+0.0150, +0.0219] |
| p10 | 0.0760 [0.0711, 0.0808] | 0.0779 [0.0731, 0.0828] | +0.0019 [+0.0012, +0.0027] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | +0.0281 [+0.0210, +0.0358] | +0.0294 [+0.0195, +0.0390] | +0.0275 [+0.0210, +0.0345] | +0.0111 [+0.0090, +0.0132] | +0.0449 [+0.0306, +0.0594] | +0.0386 [+0.0235, +0.0537] | +0.0185 [+0.0150, +0.0219] | +0.0019 [+0.0012, +0.0027] |
| GZ-P | +0.0297 [+0.0208, +0.0394] | +0.0268 [+0.0141, +0.0393] | +0.0341 [+0.0251, +0.0436] | +0.0386 [+0.0333, +0.0442] | +0.0348 [+0.0178, +0.0516] | +0.0270 [+0.0094, +0.0441] | +0.0343 [+0.0291, +0.0394] | +0.0025 [+0.0016, +0.0036] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | +0.0034 [-0.0001, +0.0068] | -0.0042 [-0.0101, +0.0020] | -0.0008 [-0.0061, +0.0043] |
| hard | +0.0038 [-0.0009, +0.0086] | -0.0011 [-0.0099, +0.0078] | +0.0028 [-0.0054, +0.0105] |
| easy | +0.0036 [-0.0009, +0.0075] | -0.0073 [-0.0127, -0.0009] | -0.0037 [-0.0083, +0.0008] |
| g1g0 | +0.0034 [+0.0021, +0.0047] | -0.0249 [-0.0307, -0.0193] | -0.0215 [-0.0270, -0.0160] |
| ap | +0.0049 [-0.0039, +0.0132] | -0.0020 [-0.0112, +0.0070] | +0.0029 [-0.0058, +0.0114] |
| rr | +0.0038 [-0.0054, +0.0122] | -0.0008 [-0.0107, +0.0094] | +0.0030 [-0.0060, +0.0118] |
| ndcg10 | +0.0037 [+0.0015, +0.0058] | -0.0154 [-0.0192, -0.0115] | -0.0117 [-0.0154, -0.0078] |
| p10 | +0.0003 [-0.0001, +0.0008] | -0.0006 [-0.0014, +0.0002] | -0.0003 [-0.0009, +0.0004] |

Random-window control: pooled text 0.8513 [0.8362, 0.8657], Δ +0.0247 [+0.0176, +0.0321]; ap text 0.6695 [0.6469, 0.6919], Δ +0.0400 [+0.0262, +0.0530]; hard text 0.8015 [0.7843, 0.8190], Δ +0.0256 [+0.0161, +0.0348]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: adds; similar gain; ontology-guided negatives and the text-only level: no detectable change
- ap: adds; change in gain not detected; ontology-guided negatives and the text-only level: no detectable change
- hard: adds; similar gain; ontology-guided negatives and the text-only level: no detectable change
