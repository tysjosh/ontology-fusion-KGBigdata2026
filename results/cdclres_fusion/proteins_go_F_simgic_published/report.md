# proteins · go_F_simgic · published

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: published protein-disjoint split test (1,396 anchors, 22,341 pairs), unmasked protein text; weights from the published validation file (5,587 pairs)
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 1]) as the paper; model draws default_rng([31415, 1, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms); A-pub uses the paper's extra-model draws, then C3 for its f100 line
- Negative rule: both pools: GO-closest 34% window (molecular function, simgic); anchors without an annotation in the branch draw from the full pool at random
- Coverage: 486 of 4547 training anchors without an annotation in the arm's GO branch draw full-pool random negatives
- Selected primary w (validation only): [0.4, 0.4, 0.4, 0.4, 0.4] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.8527 [0.8383, 0.8668] | 0.8783 [0.8640, 0.8921] | +0.0257 [+0.0186, +0.0331] |
| hard | 0.8061 [0.7881, 0.8240] | 0.8335 [0.8156, 0.8510] | +0.0274 [+0.0182, +0.0370] |
| easy | 0.8914 [0.8779, 0.9039] | 0.9159 [0.9040, 0.9275] | +0.0245 [+0.0181, +0.0317] |
| g1g0 | 0.6668 [0.6548, 0.6794] | 0.6774 [0.6657, 0.6890] | +0.0105 [+0.0082, +0.0130] |
| ap | 0.6710 [0.6477, 0.6949] | 0.7132 [0.6886, 0.7362] | +0.0422 [+0.0268, +0.0571] |
| rr | 0.7143 [0.6891, 0.7395] | 0.7521 [0.7262, 0.7765] | +0.0378 [+0.0216, +0.0539] |
| ndcg10 | 0.7523 [0.7432, 0.7608] | 0.7694 [0.7610, 0.7775] | +0.0171 [+0.0131, +0.0210] |
| p10 | 0.0767 [0.0717, 0.0815] | 0.0782 [0.0732, 0.0831] | +0.0015 [+0.0008, +0.0022] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | +0.0257 [+0.0186, +0.0331] | +0.0274 [+0.0182, +0.0370] | +0.0245 [+0.0181, +0.0317] | +0.0105 [+0.0082, +0.0130] | +0.0422 [+0.0268, +0.0571] | +0.0378 [+0.0216, +0.0539] | +0.0171 [+0.0131, +0.0210] | +0.0015 [+0.0008, +0.0022] |
| GZ-P | +0.0248 [+0.0160, +0.0340] | +0.0220 [+0.0097, +0.0342] | +0.0283 [+0.0201, +0.0366] | +0.0328 [+0.0267, +0.0396] | +0.0318 [+0.0148, +0.0472] | +0.0281 [+0.0106, +0.0443] | +0.0303 [+0.0249, +0.0361] | +0.0019 [+0.0011, +0.0028] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | +0.0010 [-0.0024, +0.0043] | +0.0014 [-0.0045, +0.0080] | +0.0024 [-0.0029, +0.0083] |
| hard | +0.0018 [-0.0021, +0.0057] | +0.0045 [-0.0041, +0.0137] | +0.0063 [-0.0018, +0.0146] |
| easy | +0.0006 [-0.0039, +0.0047] | -0.0018 [-0.0078, +0.0054] | -0.0012 [-0.0058, +0.0037] |
| g1g0 | +0.0028 [+0.0018, +0.0038] | -0.0156 [-0.0197, -0.0115] | -0.0127 [-0.0166, -0.0089] |
| ap | +0.0022 [-0.0050, +0.0101] | +0.0015 [-0.0089, +0.0121] | +0.0037 [-0.0049, +0.0129] |
| rr | +0.0030 [-0.0059, +0.0124] | -0.0003 [-0.0120, +0.0109] | +0.0027 [-0.0057, +0.0116] |
| ndcg10 | +0.0023 [+0.0003, +0.0045] | -0.0091 [-0.0120, -0.0062] | -0.0068 [-0.0097, -0.0037] |
| p10 | -0.0001 [-0.0006, +0.0004] | +0.0001 [-0.0007, +0.0008] | -0.0000 [-0.0007, +0.0007] |

Random-window control: pooled text 0.8513 [0.8362, 0.8657], Δ +0.0247 [+0.0176, +0.0321]; ap text 0.6695 [0.6469, 0.6919], Δ +0.0400 [+0.0262, +0.0530]; hard text 0.8015 [0.7843, 0.8190], Δ +0.0256 [+0.0161, +0.0348]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: adds; similar gain; ontology-guided negatives and the text-only level: no detectable change
- ap: adds; similar gain; ontology-guided negatives and the text-only level: no detectable change
- hard: adds; similar gain; ontology-guided negatives and the text-only level: no detectable change
