# S-PubMedBert-MS-MARCO, zero-shot — goppi_disjoint

**POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected**

- Domain: proteins (GO/PPI); ontology: GO biological process (exact pruned term Jaccard φ = X)
- Fusion: AZ-X: per-anchor z, w ∈ {0,…,1} by validation global pooled AUC (ties → smaller w)
- Bootstrap: query-level (anchors), B = 2000, the paper's seeds and draw positions
- Score: cosine
- Model `pritamdeka/S-PubMedBert-MS-MARCO` @ `96786c7024f95c5aac7f2b9a18086c7b97b23036`
- Command: `PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 .venv/bin/python scripts/m3_baselines/goppi_run.py --baseline spubmedbert`
- Seeds: bootstrap rng {"A": [31415, 1], "Bclean": [31415, 2], "huri": [31415, 3]}, B = 2000
- Queries: 4942

## Metrics (test, mean over queries; Δ = fused − text, 95% CI)

| metric | text only | fused | Δ [95% CI] | p | n | CI excludes 0 | text − MPNet zero-shot [95% CI] | Δ − Δ(MPNet) [95% CI] |
|---|---|---|---|---|---|---|---|---|
| pooled AUC | 0.8390 | 0.8632 | +0.0241 [+0.0199, +0.0284] | 0.0010 | 2691 | yes | -0.0100 [-0.0162, -0.0036] | +0.0021 [-0.0010, +0.0050] |
| hard AUC (2 vs 1) | 0.7848 | 0.8131 | +0.0283 [+0.0223, +0.0344] | 0.0010 | 2669 | yes | -0.0152 [-0.0232, -0.0073] | +0.0034 [-0.0014, +0.0080] |
| easy AUC (2 vs 0) | 0.8884 | 0.9090 | +0.0206 [+0.0169, +0.0248] | 0.0010 | 2691 | yes | -0.0072 [-0.0134, -0.0004] | +0.0024 [-0.0005, +0.0054] |
| weak-vs-none AUC (1 vs 0) | 0.7148 | 0.7212 | +0.0065 [+0.0053, +0.0077] | 0.0010 | 4887 | yes | +0.0064 [+0.0021, +0.0108] | -0.0018 [-0.0027, -0.0008] |
| AP | 0.6644 | 0.7006 | +0.0362 [+0.0272, +0.0454] | 0.0010 | 2691 | yes | -0.0080 [-0.0168, +0.0008] | +0.0008 [-0.0056, +0.0074] |
| MRR | 0.7113 | 0.7425 | +0.0312 [+0.0212, +0.0412] | 0.0010 | 2691 | yes | -0.0033 [-0.0127, +0.0062] | -0.0027 [-0.0109, +0.0050] |
| nDCG@10 | 0.7819 | 0.7937 | +0.0118 [+0.0097, +0.0140] | 0.0010 | 4909 | yes | +0.0042 [+0.0010, +0.0077] | -0.0019 [-0.0036, -0.0003] |
| P@10 | 0.0804 | 0.0824 | +0.0020 [+0.0016, +0.0025] | 0.0010 | 4942 | yes | -0.0012 [-0.0019, -0.0004] | +0.0003 [-0.0002, +0.0007] |

MPNet zero-shot reference on the same queries and draws: pooled AUC text 0.8490, Δ +0.0221 [+0.0183, +0.0259]; hard AUC (2 vs 1) text 0.8000, Δ +0.0249 [+0.0197, +0.0302]; AP text 0.6724, Δ +0.0354 [+0.0269, +0.0442]; nDCG@10 text 0.7777, Δ +0.0137 [+0.0117, +0.0159]

## Reading rule and strength tier (fixed before running)

- pooled AUC: **survives**
- AP: **survives**
- hard AUC (2 vs 1): **survives**
- Strength tier: **not stronger** (trained MPNet head text pooled AUC reference 0.8620)

## Selected fusion weights (validation only)

- B/fold_0: {"AZ-X": 0.4, "AZ-S": 0.0, "GZ-P": 0.5}
- B/fold_1: {"AZ-X": 0.4, "AZ-S": 0.0, "GZ-P": 0.5}
- B/fold_2: {"AZ-X": 0.5, "AZ-S": 0.0, "GZ-P": 0.5}
- B/fold_3: {"AZ-X": 0.5, "AZ-S": 0.0, "GZ-P": 0.5}
- B/fold_4: {"AZ-X": 0.5, "AZ-S": 0.1, "GZ-P": 0.4}

## Controls (Δ, 95% CI)

- AZ-S: pooled AUC +0.0002 [-0.0001, +0.0005]; hard AUC (2 vs 1) +0.0001 [-0.0003, +0.0006]; AP -0.0004 [-0.0014, +0.0005]
- AZX-GZP: pooled AUC -0.0045 [-0.0081, -0.0009]; hard AUC (2 vs 1) -0.0002 [-0.0055, +0.0050]; AP +0.0023 [-0.0055, +0.0101]
- GZ-P: pooled AUC +0.0286 [+0.0242, +0.0332]; hard AUC (2 vs 1) +0.0285 [+0.0227, +0.0347]; AP +0.0339 [+0.0253, +0.0425]
- X-S: pooled AUC +0.0240 [+0.0197, +0.0283]; hard AUC (2 vs 1) +0.0282 [+0.0221, +0.0342]; AP +0.0366 [+0.0275, +0.0459]

## Checks

- Smoke (integrity only, validation subset): {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}
- embeddings proteins: device check {"device": "mps", "n": 64, "min_cosine": 0.9999998807907104, "pass": true}, encoder {"max_seq_length": 350, "pooling": "sentence-transformers modules (mean)", "normalised": false}
- Reruns: []
