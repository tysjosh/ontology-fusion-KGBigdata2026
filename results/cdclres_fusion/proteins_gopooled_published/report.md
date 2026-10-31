# proteins · gopooled · published

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: published protein-disjoint split test (1,396 anchors, 22,341 pairs), unmasked protein text; weights from the published validation file (5,587 pairs)
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 1]) as the paper; model draws default_rng([31415, 1, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms); A-pub uses the paper's extra-model draws, then C3 for its f100 line
- Negative rule: all 12 GO-guided rules pooled
- Selected primary w (validation only): [0.4, 0.4, 0.5, 0.4, 0.4, 0.3, 0.4, 0.4, 0.4, 0.3, 0.4, 0.3, 0.4, 0.4, 0.3, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.3, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.3, 0.4, 0.4, 0.4, 0.4, 0.4, 0.3, 0.4, 0.4, 0.3, 0.4, 0.4, 0.4, 0.3, 0.3, 0.3, 0.4, 0.4, 0.4, 0.4] (share w = 0: 0.00; 60 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.8474 [0.8336, 0.8610] | 0.8763 [0.8632, 0.8892] | +0.0288 [+0.0219, +0.0362] |
| hard | 0.8018 [0.7852, 0.8175] | 0.8320 [0.8155, 0.8476] | +0.0302 [+0.0212, +0.0392] |
| easy | 0.8850 [0.8720, 0.8972] | 0.9130 [0.9016, 0.9241] | +0.0280 [+0.0218, +0.0349] |
| g1g0 | 0.6549 [0.6466, 0.6629] | 0.6662 [0.6578, 0.6743] | +0.0112 [+0.0093, +0.0133] |
| ap | 0.6667 [0.6455, 0.6875] | 0.7112 [0.6886, 0.7327] | +0.0445 [+0.0305, +0.0582] |
| rr | 0.7129 [0.6891, 0.7349] | 0.7509 [0.7273, 0.7735] | +0.0380 [+0.0235, +0.0530] |
| ndcg10 | 0.7447 [0.7367, 0.7525] | 0.7635 [0.7556, 0.7710] | +0.0188 [+0.0154, +0.0222] |
| p10 | 0.0763 [0.0713, 0.0810] | 0.0781 [0.0731, 0.0829] | +0.0018 [+0.0013, +0.0024] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | +0.0288 [+0.0219, +0.0362] | +0.0302 [+0.0212, +0.0392] | +0.0280 [+0.0218, +0.0349] | +0.0112 [+0.0093, +0.0133] | +0.0445 [+0.0305, +0.0582] | +0.0380 [+0.0235, +0.0530] | +0.0188 [+0.0154, +0.0222] | +0.0018 [+0.0013, +0.0024] |
| GZ-P | +0.0287 [+0.0205, +0.0377] | +0.0251 [+0.0137, +0.0365] | +0.0336 [+0.0258, +0.0420] | +0.0372 [+0.0332, +0.0418] | +0.0343 [+0.0191, +0.0493] | +0.0274 [+0.0118, +0.0427] | +0.0338 [+0.0293, +0.0382] | +0.0023 [+0.0016, +0.0030] |

## Contrast with the random-window control (independent model draws, shared anchor draws (replicate difference))

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | +0.0042 [+0.0012, +0.0073] | -0.0039 [-0.0104, +0.0023] | +0.0003 [-0.0051, +0.0055] |
| hard | +0.0046 [+0.0009, +0.0085] | +0.0002 [-0.0077, +0.0075] | +0.0048 [-0.0023, +0.0115] |
| easy | +0.0041 [-0.0000, +0.0076] | -0.0082 [-0.0152, -0.0012] | -0.0041 [-0.0092, +0.0010] |
| g1g0 | +0.0035 [+0.0024, +0.0047] | -0.0275 [-0.0369, -0.0187] | -0.0239 [-0.0327, -0.0158] |
| ap | +0.0045 [-0.0021, +0.0112] | -0.0028 [-0.0131, +0.0063] | +0.0017 [-0.0081, +0.0106] |
| rr | +0.0032 [-0.0043, +0.0108] | -0.0017 [-0.0127, +0.0083] | +0.0015 [-0.0088, +0.0112] |
| ndcg10 | +0.0040 [+0.0023, +0.0056] | -0.0166 [-0.0216, -0.0115] | -0.0126 [-0.0170, -0.0081] |
| p10 | +0.0002 [-0.0002, +0.0006] | -0.0004 [-0.0011, +0.0004] | -0.0001 [-0.0008, +0.0006] |

Random-window control: pooled text 0.8513 [0.8362, 0.8657], Δ +0.0247 [+0.0176, +0.0321]; ap text 0.6695 [0.6469, 0.6919], Δ +0.0400 [+0.0262, +0.0530]; hard text 0.8015 [0.7843, 0.8190], Δ +0.0256 [+0.0161, +0.0348]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: adds; larger gain; ontology-guided negatives and the text-only level: no detectable change
- ap: adds; change in gain not detected; ontology-guided negatives and the text-only level: no detectable change
- hard: adds; larger gain; ontology-guided negatives and the text-only level: no detectable change
