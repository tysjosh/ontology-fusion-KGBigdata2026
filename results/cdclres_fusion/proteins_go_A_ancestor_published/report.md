# proteins · go_A_ancestor · published

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: published protein-disjoint split test (1,396 anchors, 22,341 pairs), unmasked protein text; weights from the published validation file (5,587 pairs)
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 1]) as the paper; model draws default_rng([31415, 1, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms); A-pub uses the paper's extra-model draws, then C3 for its f100 line
- Negative rule: both pools: GO-closest 34% window (all three branches, ancestor); anchors without an annotation in the branch draw from the full pool at random
- Coverage: 0 of 4547 training anchors without an annotation in the arm's GO branch draw full-pool random negatives
- Selected primary w (validation only): [0.4, 0.4, 0.4, 0.3, 0.3] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.8470 [0.8324, 0.8611] | 0.8757 [0.8622, 0.8895] | +0.0287 [+0.0212, +0.0371] |
| hard | 0.8029 [0.7852, 0.8201] | 0.8328 [0.8151, 0.8502] | +0.0299 [+0.0206, +0.0401] |
| easy | 0.8826 [0.8683, 0.8955] | 0.9111 [0.8983, 0.9229] | +0.0285 [+0.0211, +0.0364] |
| g1g0 | 0.6488 [0.6355, 0.6626] | 0.6601 [0.6472, 0.6730] | +0.0113 [+0.0090, +0.0138] |
| ap | 0.6690 [0.6454, 0.6908] | 0.7123 [0.6883, 0.7353] | +0.0434 [+0.0296, +0.0580] |
| rr | 0.7158 [0.6908, 0.7404] | 0.7521 [0.7272, 0.7762] | +0.0363 [+0.0215, +0.0514] |
| ndcg10 | 0.7420 [0.7317, 0.7525] | 0.7604 [0.7512, 0.7696] | +0.0184 [+0.0140, +0.0229] |
| p10 | 0.0760 [0.0711, 0.0808] | 0.0780 [0.0732, 0.0829] | +0.0020 [+0.0013, +0.0029] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | +0.0287 [+0.0212, +0.0371] | +0.0299 [+0.0206, +0.0401] | +0.0285 [+0.0211, +0.0364] | +0.0113 [+0.0090, +0.0138] | +0.0434 [+0.0296, +0.0580] | +0.0363 [+0.0215, +0.0514] | +0.0184 [+0.0140, +0.0229] | +0.0020 [+0.0013, +0.0029] |
| GZ-P | +0.0301 [+0.0206, +0.0405] | +0.0244 [+0.0114, +0.0377] | +0.0371 [+0.0276, +0.0480] | +0.0404 [+0.0343, +0.0481] | +0.0346 [+0.0166, +0.0523] | +0.0269 [+0.0085, +0.0456] | +0.0356 [+0.0301, +0.0412] | +0.0024 [+0.0015, +0.0034] |

## Contrast with the random-window control (seed-paired, shared model draws)

| metric | I = Δ − Δ_random | L = text − text_random | F = fused − fused_random |
|---|---|---|---|
| pooled | +0.0041 [+0.0006, +0.0074] | -0.0043 [-0.0105, +0.0024] | -0.0002 [-0.0071, +0.0064] |
| hard | +0.0043 [-0.0006, +0.0088] | +0.0014 [-0.0072, +0.0101] | +0.0056 [-0.0034, +0.0151] |
| easy | +0.0045 [+0.0000, +0.0090] | -0.0106 [-0.0175, -0.0026] | -0.0060 [-0.0127, +0.0003] |
| g1g0 | +0.0036 [+0.0021, +0.0050] | -0.0337 [-0.0394, -0.0278] | -0.0301 [-0.0356, -0.0249] |
| ap | +0.0034 [-0.0041, +0.0110] | -0.0006 [-0.0091, +0.0085] | +0.0028 [-0.0065, +0.0119] |
| rr | +0.0015 [-0.0069, +0.0103] | +0.0012 [-0.0080, +0.0107] | +0.0027 [-0.0058, +0.0112] |
| ndcg10 | +0.0036 [+0.0008, +0.0063] | -0.0193 [-0.0239, -0.0147] | -0.0157 [-0.0195, -0.0119] |
| p10 | +0.0004 [-0.0002, +0.0010] | -0.0006 [-0.0015, +0.0003] | -0.0002 [-0.0011, +0.0006] |

Random-window control: pooled text 0.8513 [0.8362, 0.8657], Δ +0.0247 [+0.0176, +0.0321]; ap text 0.6695 [0.6469, 0.6919], Δ +0.0400 [+0.0262, +0.0530]; hard text 0.8015 [0.7843, 0.8190], Δ +0.0256 [+0.0161, +0.0348]

## Reading rule (plan §8.4, per co-primary metric)

- pooled: adds; larger gain; ontology-guided negatives and the text-only level: no detectable change
- ap: adds; similar gain; ontology-guided negatives and the text-only level: no detectable change
- hard: adds; similar gain; ontology-guided negatives and the text-only level: no detectable change
