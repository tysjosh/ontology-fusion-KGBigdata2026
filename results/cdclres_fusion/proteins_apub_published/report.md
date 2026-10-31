# proteins · apub · published

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: published protein-disjoint split test (1,396 anchors, 22,341 pairs), unmasked protein text; weights from the published validation file (5,587 pairs)
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 1]) as the paper; model draws default_rng([31415, 1, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms); A-pub uses the paper's extra-model draws, then C3 for its f100 line
- Negative rule: reference only: 15 published unmasked InfoNCE heads, five training fractions (f10-f100 x s13/s21/s42), uniform random negatives; stored arrays, arms AZ-X and GZ-P
- Selected primary w (validation only): [0.4, 0.5, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.4, 0.3, 0.3, 0.4, 0.4, 0.4] (share w = 0: 0.00; 15 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.8463 [0.8313, 0.8612] | 0.8734 [0.8597, 0.8869] | +0.0271 [+0.0200, +0.0344] |
| hard | 0.7969 [0.7796, 0.8137] | 0.8256 [0.8083, 0.8425] | +0.0287 [+0.0190, +0.0384] |
| easy | 0.8887 [0.8752, 0.9022] | 0.9138 [0.9014, 0.9257] | +0.0251 [+0.0191, +0.0319] |
| g1g0 | 0.6798 [0.6707, 0.6890] | 0.6882 [0.6793, 0.6972] | +0.0084 [+0.0065, +0.0105] |
| ap | 0.6641 [0.6413, 0.6859] | 0.7031 [0.6797, 0.7254] | +0.0390 [+0.0241, +0.0533] |
| rr | 0.7095 [0.6855, 0.7330] | 0.7429 [0.7185, 0.7657] | +0.0334 [+0.0179, +0.0486] |
| ndcg10 | 0.7595 [0.7516, 0.7674] | 0.7750 [0.7672, 0.7828] | +0.0155 [+0.0119, +0.0188] |
| p10 | 0.0766 [0.0716, 0.0815] | 0.0782 [0.0731, 0.0832] | +0.0016 [+0.0010, +0.0022] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| GZ-P | +0.0249 [+0.0174, +0.0331] | +0.0226 [+0.0122, +0.0330] | +0.0267 [+0.0199, +0.0344] | +0.0246 [+0.0208, +0.0289] | +0.0307 [+0.0160, +0.0453] | +0.0254 [+0.0103, +0.0406] | +0.0244 [+0.0204, +0.0285] | +0.0018 [+0.0012, +0.0025] |
