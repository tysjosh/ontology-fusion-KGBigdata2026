# MedCPT article encoder, zero-shot — goppi_disjoint

**POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected**

- Domain: proteins (GO/PPI); ontology: GO biological process (exact pruned term Jaccard φ = X)
- Fusion: AZ-X: per-anchor z, w ∈ {0,…,1} by validation global pooled AUC (ties → smaller w)
- Bootstrap: query-level (anchors), B = 2000, the paper's seeds and draw positions
- Score: dot product of [CLS] vectors
- Model `ncbi/MedCPT-Article-Encoder` @ `d05a736da4bb84ee4057b7f7999485be6ed85465`
- Command: `PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 .venv/bin/python scripts/m3_baselines/goppi_run.py --baseline medcpt`
- Seeds: bootstrap rng {"A": [31415, 1], "Bclean": [31415, 2], "huri": [31415, 3]}, B = 2000
- Queries: 4942

## Metrics (test, mean over queries; Δ = fused − text, 95% CI)

| metric | text only | fused | Δ [95% CI] | p | n | CI excludes 0 | text − MPNet zero-shot [95% CI] | Δ − Δ(MPNet) [95% CI] |
|---|---|---|---|---|---|---|---|---|
| pooled AUC | 0.8549 | 0.8742 | +0.0193 [+0.0158, +0.0231] | 0.0010 | 2691 | yes | +0.0059 [+0.0003, +0.0115] | -0.0027 [-0.0055, -0.0000] |
| hard AUC (2 vs 1) | 0.8076 | 0.8304 | +0.0228 [+0.0177, +0.0285] | 0.0010 | 2669 | yes | +0.0076 [+0.0007, +0.0145] | -0.0021 [-0.0065, +0.0022] |
| easy AUC (2 vs 0) | 0.8990 | 0.9151 | +0.0161 [+0.0131, +0.0195] | 0.0010 | 2691 | yes | +0.0034 [-0.0022, +0.0091] | -0.0022 [-0.0050, +0.0006] |
| weak-vs-none AUC (1 vs 0) | 0.7026 | 0.7112 | +0.0086 [+0.0074, +0.0098] | 0.0010 | 4887 | yes | -0.0058 [-0.0098, -0.0018] | +0.0004 [-0.0007, +0.0014] |
| AP | 0.6785 | 0.7156 | +0.0371 [+0.0287, +0.0458] | 0.0010 | 2691 | yes | +0.0061 [-0.0021, +0.0147] | +0.0017 [-0.0048, +0.0084] |
| MRR | 0.7223 | 0.7547 | +0.0324 [+0.0231, +0.0422] | 0.0010 | 2691 | yes | +0.0078 [-0.0011, +0.0172] | -0.0016 [-0.0089, +0.0062] |
| nDCG@10 | 0.7762 | 0.7896 | +0.0134 [+0.0115, +0.0155] | 0.0010 | 4909 | yes | -0.0015 [-0.0048, +0.0018] | -0.0003 [-0.0019, +0.0012] |
| P@10 | 0.0822 | 0.0832 | +0.0011 [+0.0007, +0.0015] | 0.0010 | 4942 | yes | +0.0006 [-0.0001, +0.0012] | -0.0007 [-0.0011, -0.0002] |

MPNet zero-shot reference on the same queries and draws: pooled AUC text 0.8490, Δ +0.0221 [+0.0183, +0.0259]; hard AUC (2 vs 1) text 0.8000, Δ +0.0249 [+0.0197, +0.0302]; AP text 0.6724, Δ +0.0354 [+0.0269, +0.0442]; nDCG@10 text 0.7777, Δ +0.0137 [+0.0117, +0.0159]

## Reading rule and strength tier (fixed before running)

- pooled AUC: **shrinks**
- AP: **survives**
- hard AUC (2 vs 1): **survives**
- Strength tier: **stronger than MPNet zero-shot only** (trained MPNet head text pooled AUC reference 0.8620)

## Selected fusion weights (validation only)

- B/fold_0: {"AZ-X": 0.4, "AZ-S": 0.0, "GZ-P": 0.6}
- B/fold_1: {"AZ-X": 0.4, "AZ-S": 0.0, "GZ-P": 0.6}
- B/fold_2: {"AZ-X": 0.5, "AZ-S": 0.1, "GZ-P": 0.5}
- B/fold_3: {"AZ-X": 0.4, "AZ-S": 0.1, "GZ-P": 0.6}
- B/fold_4: {"AZ-X": 0.4, "AZ-S": 0.1, "GZ-P": 0.5}

## Controls (Δ, 95% CI)

- AZ-S: pooled AUC +0.0000 [-0.0005, +0.0006]; hard AUC (2 vs 1) -0.0001 [-0.0009, +0.0009]; AP +0.0009 [-0.0003, +0.0024]
- AZX-GZP: pooled AUC -0.0016 [-0.0053, +0.0018]; hard AUC (2 vs 1) +0.0026 [-0.0026, +0.0077]; AP +0.0112 [+0.0032, +0.0187]
- GZ-P: pooled AUC +0.0209 [+0.0166, +0.0256]; hard AUC (2 vs 1) +0.0202 [+0.0138, +0.0268]; AP +0.0258 [+0.0171, +0.0351]
- X-S: pooled AUC +0.0193 [+0.0157, +0.0231]; hard AUC (2 vs 1) +0.0229 [+0.0176, +0.0284]; AP +0.0361 [+0.0279, +0.0448]

## Checks

- Smoke (integrity only, validation subset): {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}
- embeddings proteins: device check {"device": "mps", "n": 64, "min_cosine": 0.9999998211860657, "pass": true}, encoder {"max_length": 512, "pooling": "[CLS] of last hidden state", "input": "[title, rest] pair"}
- Reruns: []
