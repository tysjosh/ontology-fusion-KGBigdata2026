# S-PubMedBert-MS-MARCO, zero-shot — trec2022

**POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected**

- Domain: trials; ontology: MeSH (hierarchy-aware overlap φ)
- Fusion: validation-file global z, w ∈ {0,…,0.5} by validation nDCG@10 (ties → smaller w)
- Bootstrap: query-level (patients), B = 2000, the paper's seeds and draw positions
- Score: cosine
- Model `pritamdeka/S-PubMedBert-MS-MARCO` @ `96786c7024f95c5aac7f2b9a18086c7b97b23036`
- Command: `PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 .venv/bin/python scripts/m3_baselines/trials_run.py --baseline spubmedbert`
- Seeds: bootstrap rng {"2022": [31415, 2022], "2021": [31415, 2021]}, B = 2000
- Queries: 50

## Metrics (test, mean over queries; Δ = fused − text, 95% CI)

| metric | text only | fused | Δ [95% CI] | p | n | CI excludes 0 | text − MPNet zero-shot [95% CI] | Δ − Δ(MPNet) [95% CI] |
|---|---|---|---|---|---|---|---|---|
| pooled AUC | 0.7345 | 0.7669 | +0.0324 [+0.0191, +0.0470] | 0.0010 | 50 | yes | -0.0607 [-0.0817, -0.0399] | +0.0205 [+0.0101, +0.0313] |
| hard AUC (2 vs 1) | 0.5157 | 0.5220 | +0.0063 [-0.0151, +0.0274] | 0.5287 | 50 | no | -0.0371 [-0.0673, -0.0092] | +0.0040 [-0.0142, +0.0210] |
| weak-vs-none AUC (1 vs 0) | 0.7662 | 0.7893 | +0.0231 [+0.0083, +0.0390] | 0.0020 | 50 | yes | -0.0332 [-0.0506, -0.0162] | +0.0158 [+0.0053, +0.0276] |
| AP | 0.2829 | 0.3061 | +0.0232 [-0.0023, +0.0470] | 0.0710 | 50 | no | -0.0826 [-0.1161, -0.0530] | +0.0121 [-0.0117, +0.0337] |
| nDCG@10 | 0.4444 | 0.4282 | -0.0162 [-0.0785, +0.0432] | 0.6387 | 50 | no | -0.1063 [-0.1714, -0.0418] | -0.0085 [-0.0785, +0.0590] |
| P@10 | 0.3720 | 0.3660 | -0.0060 [-0.0680, +0.0520] | 0.8686 | 50 | no | -0.0940 [-0.1580, -0.0340] | +0.0180 [-0.0540, +0.0900] |
| MRR | 0.5671 | 0.5108 | -0.0563 [-0.1685, +0.0518] | 0.3088 | 50 | no | -0.1116 [-0.2280, +0.0045] | -0.0936 [-0.2234, +0.0352] |
| Recall@10 | 0.0703 | 0.0708 | +0.0005 [-0.0213, +0.0187] | 0.9165 | 50 | no | -0.0300 [-0.0497, -0.0096] | +0.0032 [-0.0258, +0.0274] |

MPNet zero-shot reference on the same queries and draws: pooled AUC text 0.7952, Δ +0.0119 [+0.0057, +0.0188]; hard AUC (2 vs 1) text 0.5528, Δ +0.0023 [-0.0111, +0.0140]; AP text 0.3655, Δ +0.0111 [+0.0020, +0.0202]; nDCG@10 text 0.5507, Δ -0.0076 [-0.0338, +0.0178]

## Reading rule and strength tier (fixed before running)

- pooled AUC: **survives**
- AP: **inconclusive**
- Strength tier: **not stronger** (trained MPNet head text pooled AUC reference 0.7814)

## Selected fusion weights (validation only)

- 2022/all: {"primary": 0.4, "C1_exact": 0.4, "C2_shuffled": 0.1, "C3ii_hier_w02": 0.2, "C3ii_exact_w02": 0.2, "sens_within_patient_z": 0.0}

## Controls (Δ, 95% CI)

- C1_exact: pooled AUC +0.0223 [+0.0104, +0.0366]; hard AUC (2 vs 1) +0.0073 [-0.0113, +0.0257]; AP +0.0093 [-0.0154, +0.0325]
- C2_shuffled: pooled AUC -0.0007 [-0.0037, +0.0023]; hard AUC (2 vs 1) -0.0002 [-0.0037, +0.0028]; AP -0.0038 [-0.0094, +0.0013]
- C3ii_hier_w02: pooled AUC +0.0205 [+0.0137, +0.0277]; hard AUC (2 vs 1) +0.0058 [-0.0040, +0.0156]; AP +0.0247 [+0.0126, +0.0378]
- C3ii_exact_w02: pooled AUC +0.0151 [+0.0089, +0.0224]; hard AUC (2 vs 1) +0.0021 [-0.0077, +0.0115]; AP +0.0176 [+0.0065, +0.0293]
- sens_within_patient_z: pooled AUC +0.0000 [+0.0000, +0.0000]; hard AUC (2 vs 1) +0.0000 [+0.0000, +0.0000]; AP +0.0000 [+0.0000, +0.0000]
- hier_minus_C2: pooled AUC +0.0331 [+0.0201, +0.0474]; hard AUC (2 vs 1) +0.0065 [-0.0134, +0.0266]; AP +0.0270 [+0.0042, +0.0494]
- C3i_hier_minus_exact: pooled AUC +0.0101 [+0.0033, +0.0181]; hard AUC (2 vs 1) -0.0010 [-0.0087, +0.0071]; AP +0.0139 [+0.0048, +0.0246]
- C3ii_hier_minus_exact_w02: pooled AUC +0.0054 [+0.0026, +0.0088]; hard AUC (2 vs 1) +0.0037 [-0.0001, +0.0080]; AP +0.0071 [+0.0024, +0.0128]

## Checks

- Smoke (integrity only, validation subset): {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}
- embeddings topics: device check {"device": "mps", "n": 64, "min_cosine": 0.9999998211860657, "pass": true}, encoder {"max_seq_length": 350, "pooling": "sentence-transformers modules (mean)", "normalised": false}
- embeddings trials: device check {"device": "mps", "n": 64, "min_cosine": 0.9999998807907104, "pass": true}, encoder {"max_seq_length": 350, "pooling": "sentence-transformers modules (mean)", "normalised": false}
- Reruns: []
