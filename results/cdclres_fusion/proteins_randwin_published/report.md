# proteins · randwin · published

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

- Cohort: published protein-disjoint split test (1,396 anchors, 22,341 pairs), unmasked protein text; weights from the published validation file (5,587 pairs)
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 1]) as the paper; model draws default_rng([31415, 1, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms); A-pub uses the paper's extra-model draws, then C3 for its f100 line
- Negative rule: random 34% window in both pools
- Selected primary w (validation only): [0.3, 0.3, 0.4, 0.3, 0.4] (share w = 0: 0.00; 5 models)

## Levels and fusion gain (95% CI)

| metric | text only | fused | Δ fused − text |
|---|---|---|---|
| pooled | 0.8513 [0.8362, 0.8657] | 0.8759 [0.8624, 0.8898] | +0.0247 [+0.0176, +0.0321] |
| hard | 0.8015 [0.7843, 0.8190] | 0.8272 [0.8098, 0.8441] | +0.0256 [+0.0161, +0.0348] |
| easy | 0.8932 [0.8788, 0.9067] | 0.9171 [0.9047, 0.9290] | +0.0239 [+0.0173, +0.0308] |
| g1g0 | 0.6824 [0.6706, 0.6942] | 0.6901 [0.6785, 0.7008] | +0.0077 [+0.0059, +0.0097] |
| ap | 0.6695 [0.6469, 0.6919] | 0.7095 [0.6859, 0.7326] | +0.0400 [+0.0262, +0.0530] |
| rr | 0.7146 [0.6906, 0.7383] | 0.7494 [0.7250, 0.7743] | +0.0348 [+0.0201, +0.0489] |
| ndcg10 | 0.7613 [0.7521, 0.7701] | 0.7761 [0.7676, 0.7843] | +0.0148 [+0.0115, +0.0181] |
| p10 | 0.0766 [0.0718, 0.0815] | 0.0782 [0.0734, 0.0831] | +0.0016 [+0.0010, +0.0023] |

## Controls (Δ, 95% CI)

| control | pooled | hard | easy | g1g0 | ap | rr | ndcg10 | p10 |
|---|---|---|---|---|---|---|---|---|
| AZ-S | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| X-S | +0.0247 [+0.0176, +0.0321] | +0.0256 [+0.0161, +0.0348] | +0.0239 [+0.0173, +0.0308] | +0.0077 [+0.0059, +0.0097] | +0.0400 [+0.0262, +0.0530] | +0.0348 [+0.0201, +0.0489] | +0.0148 [+0.0115, +0.0181] | +0.0016 [+0.0010, +0.0023] |
| GZ-P | +0.0253 [+0.0164, +0.0348] | +0.0226 [+0.0110, +0.0345] | +0.0286 [+0.0199, +0.0381] | +0.0255 [+0.0196, +0.0315] | +0.0310 [+0.0159, +0.0461] | +0.0251 [+0.0082, +0.0408] | +0.0257 [+0.0206, +0.0311] | +0.0018 [+0.0010, +0.0029] |
