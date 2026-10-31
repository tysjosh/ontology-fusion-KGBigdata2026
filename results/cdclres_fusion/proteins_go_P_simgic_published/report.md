# proteins · go_P_simgic · published

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: published protein-disjoint split test (1,396 anchors, 22,341 pairs), unmasked protein text; weights from the published validation file (5,587 pairs)
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 1]) as the paper; model draws default_rng([31415, 1, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms); A-pub uses the paper's extra-model draws, then C3 for its f100 line
- Negative rule: both pools: GO-closest 34% window (biological process, simgic); anchors without an annotation in the branch draw from the full pool at random
- Coverage: 0 of 4547 training anchors without an annotation in the arm's GO branch draw full-pool random negatives
- Selected primary w (validation only): [0.4, 0.3, 0.4, 0.4, 0.3] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.8454 [0.8296, 0.8612] | 0.8746 [0.8607, 0.8884] | +0.0292 [+0.0217, +0.0377] |
| hard | 0.7997 [0.7815, 0.8183] | 0.8311 [0.8136, 0.8482] | +0.0314 [+0.0214, +0.0418] |
| easy | 0.8833 [0.8689, 0.8969] | 0.9113 [0.8990, 0.9234] | +0.0280 [+0.0210, +0.0360] |
| g1g0 | 0.6553 [0.6464, 0.6638] | 0.6665 [0.6577, 0.6749] | +0.0111 [+0.0091, +0.0133] |
| ap | 0.6685 [0.6446, 0.6922] | 0.7132 [0.6900, 0.7364] | +0.0446 [+0.0307, +0.0590] |
| rr | 0.7148 [0.6904, 0.7396] | 0.7520 [0.7272, 0.7758] | +0.0372 [+0.0223, +0.0522] |
| ndcg10 | 0.7446 [0.7364, 0.7527] | 0.7631 [0.7551, 0.7709] | +0.0185 [+0.0149, +0.0224] |
| p10 | 0.0760 [0.0711, 0.0808] | 0.0779 [0.0730, 0.0828] | +0.0018 [+0.0011, +0.0027] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | +0.0292 [+0.0217, +0.0377] | +0.0314 [+0.0214, +0.0418] | +0.0280 [+0.0210, +0.0360] | +0.0111 [+0.0091, +0.0133] | +0.0446 [+0.0307, +0.0590] | +0.0372 [+0.0223, +0.0522] | +0.0185 [+0.0149, +0.0224] | +0.0018 [+0.0011, +0.0027] |
| GZ-P | +0.0292 [+0.0203, +0.0388] | +0.0271 [+0.0149, +0.0394] | +0.0331 [+0.0243, +0.0433] | +0.0389 [+0.0323, +0.0459] | +0.0334 [+0.0156, +0.0504] | +0.0251 [+0.0066, +0.0427] | +0.0348 [+0.0293, +0.0403] | +0.0024 [+0.0015, +0.0034] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | +0.0046 [+0.0010, +0.0080] | -0.0059 [-0.0112, -0.0006] | -0.0013 [-0.0070, +0.0041] |
| hard | +0.0058 [+0.0004, +0.0110] | -0.0019 [-0.0096, +0.0057] | +0.0039 [-0.0038, +0.0115] |
| easy | +0.0041 [+0.0006, +0.0076] | -0.0099 [-0.0158, -0.0038] | -0.0058 [-0.0116, +0.0000] |
| g1g0 | +0.0034 [+0.0022, +0.0047] | -0.0271 [-0.0345, -0.0199] | -0.0237 [-0.0304, -0.0168] |
| ap | +0.0047 [-0.0037, +0.0125] | -0.0010 [-0.0096, +0.0081] | +0.0036 [-0.0027, +0.0103] |
| rr | +0.0024 [-0.0060, +0.0107] | +0.0002 [-0.0090, +0.0098] | +0.0026 [-0.0047, +0.0097] |
| ndcg10 | +0.0037 [+0.0016, +0.0059] | -0.0168 [-0.0210, -0.0124] | -0.0130 [-0.0174, -0.0085] |
| p10 | +0.0003 [-0.0003, +0.0009] | -0.0006 [-0.0014, +0.0002] | -0.0003 [-0.0013, +0.0005] |

Random-window control: pooled text 0.8513 [0.8362, 0.8657], Δ +0.0247 [+0.0176, +0.0321]; ap text 0.6695 [0.6469, 0.6919], Δ +0.0400 [+0.0262, +0.0530]; hard text 0.8015 [0.7843, 0.8190], Δ +0.0256 [+0.0161, +0.0348]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: adds; larger gain; ontology-guided negatives and the text-only level: lower
- ap: adds; change in gain not detected; ontology-guided negatives and the text-only level: no detectable change
- hard: adds; larger gain; ontology-guided negatives and the text-only level: no detectable change
