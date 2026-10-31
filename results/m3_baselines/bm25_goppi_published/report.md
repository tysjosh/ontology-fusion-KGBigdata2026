# Okapi BM25 (k1 0.9, b 0.4) on protein views — goppi_published

**POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected**

- Domain: proteins (GO/PPI); ontology: GO biological process (exact pruned term Jaccard φ = X)
- Fusion: AZ-X: per-anchor z, w ∈ {0,…,1} by validation global pooled AUC (ties → smaller w)
- Bootstrap: query-level (anchors), B = 2000, the paper's seeds and draw positions
- Score: BM25 (query = anchor view, document = partner view; IDF and avgdl over the 15,155 per-protein views)
- Command: `PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 .venv/bin/python scripts/m3_baselines/goppi_run.py --baseline bm25`
- Seeds: bootstrap rng {"A": [31415, 1], "Bclean": [31415, 2], "huri": [31415, 3]}, B = 2000
- Queries: 1396

## Metrics (test, mean over queries; Δ = fused − text, 95% CI)

| metric | text only | fused | Δ [95% CI] | p | n | CI excludes 0 | text − MPNet zero-shot [95% CI] | Δ − Δ(MPNet) [95% CI] |
|---|---|---|---|---|---|---|---|---|
| pooled AUC | 0.8254 | 0.8643 | +0.0389 [+0.0284, +0.0496] | 0.0010 | 735 | yes | -0.0043 [-0.0178, +0.0098] | +0.0094 [+0.0015, +0.0175] |
| hard AUC (2 vs 1) | 0.7766 | 0.8193 | +0.0426 [+0.0294, +0.0556] | 0.0010 | 729 | yes | +0.0013 [-0.0155, +0.0185] | +0.0074 [-0.0026, +0.0183] |
| easy AUC (2 vs 0) | 0.8667 | 0.9025 | +0.0357 [+0.0259, +0.0458] | 0.0010 | 735 | yes | -0.0104 [-0.0245, +0.0049] | +0.0128 [+0.0042, +0.0215] |
| weak-vs-none AUC (1 vs 0) | 0.6588 | 0.6684 | +0.0095 [+0.0071, +0.0119] | 0.0010 | 1381 | yes | -0.0419 [-0.0513, -0.0326] | +0.0045 [+0.0024, +0.0067] |
| AP | 0.6401 | 0.6977 | +0.0576 [+0.0383, +0.0756] | 0.0010 | 735 | yes | -0.0055 [-0.0236, +0.0134] | +0.0100 [-0.0043, +0.0246] |
| MRR | 0.6898 | 0.7408 | +0.0511 [+0.0298, +0.0703] | 0.0010 | 735 | yes | -0.0022 [-0.0213, +0.0172] | +0.0085 [-0.0073, +0.0243] |
| nDCG@10 | 0.7442 | 0.7634 | +0.0192 [+0.0146, +0.0235] | 0.0010 | 1387 | yes | -0.0241 [-0.0316, -0.0165] | +0.0044 [+0.0010, +0.0078] |
| P@10 | 0.0746 | 0.0766 | +0.0020 [+0.0012, +0.0029] | 0.0010 | 1396 | yes | -0.0001 [-0.0016, +0.0015] | +0.0000 [-0.0007, +0.0008] |

MPNet zero-shot reference on the same queries and draws: pooled AUC text 0.8297, Δ +0.0295 [+0.0214, +0.0376]; hard AUC (2 vs 1) text 0.7753, Δ +0.0352 [+0.0242, +0.0464]; AP text 0.6456, Δ +0.0476 [+0.0319, +0.0640]; nDCG@10 text 0.7683, Δ +0.0148 [+0.0111, +0.0185]

## Reading rule and strength tier (fixed before running)

- pooled AUC: **survives**
- AP: **survives**
- hard AUC (2 vs 1): **survives**
- Strength tier: **not stronger** (trained MPNet head text pooled AUC reference 0.8410)

## Selected fusion weights (validation only)

- A/all: {"AZ-X": 0.5, "AZ-S": 0.0, "GZ-P": 0.4}

## Controls (Δ, 95% CI)

- AZ-S: pooled AUC +0.0000 [+0.0000, +0.0000]; hard AUC (2 vs 1) +0.0000 [+0.0000, +0.0000]; AP +0.0000 [+0.0000, +0.0000]
- AZX-GZP: pooled AUC +0.0027 [-0.0041, +0.0094]; hard AUC (2 vs 1) +0.0096 [+0.0001, +0.0191]; AP +0.0130 [-0.0023, +0.0268]
- GZ-P: pooled AUC +0.0363 [+0.0256, +0.0466]; hard AUC (2 vs 1) +0.0331 [+0.0199, +0.0458]; AP +0.0445 [+0.0295, +0.0596]
- X-S: pooled AUC +0.0389 [+0.0284, +0.0496]; hard AUC (2 vs 1) +0.0426 [+0.0294, +0.0556]; AP +0.0576 [+0.0383, +0.0756]

## Checks

- Smoke (integrity only, validation subset): {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}
- embeddings proteins: device check null, encoder null
- Reruns: []
