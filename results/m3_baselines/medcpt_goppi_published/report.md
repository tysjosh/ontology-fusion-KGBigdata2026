# MedCPT article encoder, zero-shot — goppi_published

**POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected**

- Domain: proteins (GO/PPI); ontology: GO biological process (exact pruned term Jaccard φ = X)
- Fusion: AZ-X: per-anchor z, w ∈ {0,…,1} by validation global pooled AUC (ties → smaller w)
- Bootstrap: query-level (anchors), B = 2000, the paper's seeds and draw positions
- Score: dot product of [CLS] vectors
- Model `ncbi/MedCPT-Article-Encoder` @ `d05a736da4bb84ee4057b7f7999485be6ed85465`
- Command: `PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 .venv/bin/python scripts/m3_baselines/goppi_run.py --baseline medcpt`
- Seeds: bootstrap rng {"A": [31415, 1], "Bclean": [31415, 2], "huri": [31415, 3]}, B = 2000
- Queries: 1396

## Metrics (test, mean over queries; Δ = fused − text, 95% CI)

| metric | text only | fused | Δ [95% CI] | p | n | CI excludes 0 | text − MPNet zero-shot [95% CI] | Δ − Δ(MPNet) [95% CI] |
|---|---|---|---|---|---|---|---|---|
| pooled AUC | 0.8420 | 0.8720 | +0.0299 [+0.0212, +0.0391] | 0.0010 | 735 | yes | +0.0123 [+0.0004, +0.0256] | +0.0004 [-0.0064, +0.0078] |
| hard AUC (2 vs 1) | 0.7838 | 0.8191 | +0.0353 [+0.0236, +0.0478] | 0.0010 | 729 | yes | +0.0085 [-0.0073, +0.0245] | +0.0001 [-0.0107, +0.0115] |
| easy AUC (2 vs 0) | 0.8920 | 0.9146 | +0.0226 [+0.0151, +0.0305] | 0.0010 | 735 | yes | +0.0149 [+0.0026, +0.0277] | -0.0004 [-0.0069, +0.0065] |
| weak-vs-none AUC (1 vs 0) | 0.7006 | 0.7076 | +0.0070 [+0.0046, +0.0094] | 0.0010 | 1381 | yes | -0.0002 [-0.0080, +0.0078] | +0.0020 [+0.0001, +0.0039] |
| AP | 0.6567 | 0.6977 | +0.0410 [+0.0227, +0.0596] | 0.0010 | 735 | yes | +0.0111 [-0.0051, +0.0281] | -0.0066 [-0.0203, +0.0077] |
| MRR | 0.6998 | 0.7365 | +0.0367 [+0.0154, +0.0575] | 0.0010 | 735 | yes | +0.0079 [-0.0101, +0.0263] | -0.0059 [-0.0222, +0.0100] |
| nDCG@10 | 0.7704 | 0.7835 | +0.0131 [+0.0087, +0.0176] | 0.0010 | 1387 | yes | +0.0021 [-0.0046, +0.0090] | -0.0017 [-0.0047, +0.0017] |
| P@10 | 0.0767 | 0.0782 | +0.0015 [+0.0006, +0.0024] | 0.0010 | 1396 | yes | +0.0020 [+0.0006, +0.0036] | -0.0005 [-0.0014, +0.0005] |

MPNet zero-shot reference on the same queries and draws: pooled AUC text 0.8297, Δ +0.0295 [+0.0214, +0.0376]; hard AUC (2 vs 1) text 0.7753, Δ +0.0352 [+0.0242, +0.0464]; AP text 0.6456, Δ +0.0476 [+0.0319, +0.0640]; nDCG@10 text 0.7683, Δ +0.0148 [+0.0111, +0.0185]

## Reading rule and strength tier (fixed before running)

- pooled AUC: **survives**
- AP: **survives**
- hard AUC (2 vs 1): **survives**
- Strength tier: **stronger than every existing text model** (trained MPNet head text pooled AUC reference 0.8410)

## Selected fusion weights (validation only)

- A/all: {"AZ-X": 0.5, "AZ-S": 0.0, "GZ-P": 0.3}

## Controls (Δ, 95% CI)

- AZ-S: pooled AUC +0.0000 [+0.0000, +0.0000]; hard AUC (2 vs 1) +0.0000 [+0.0000, +0.0000]; AP +0.0000 [+0.0000, +0.0000]
- AZX-GZP: pooled AUC +0.0084 [+0.0024, +0.0146]; hard AUC (2 vs 1) +0.0125 [+0.0032, +0.0215]; AP +0.0129 [-0.0025, +0.0281]
- GZ-P: pooled AUC +0.0215 [+0.0151, +0.0284]; hard AUC (2 vs 1) +0.0229 [+0.0137, +0.0326]; AP +0.0281 [+0.0150, +0.0413]
- X-S: pooled AUC +0.0299 [+0.0212, +0.0391]; hard AUC (2 vs 1) +0.0353 [+0.0236, +0.0478]; AP +0.0410 [+0.0227, +0.0596]

## Checks

- Smoke (integrity only, validation subset): {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}
- embeddings proteins: device check {"device": "mps", "n": 64, "min_cosine": 0.9999998211860657, "pass": true}, encoder {"max_length": 512, "pooling": "[CLS] of last hidden state", "input": "[title, rest] pair"}
- Reruns: []
