# MedCPT cross-encoder, zero-shot — trec2021cv

**POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected**

- Domain: trials; ontology: MeSH (hierarchy-aware overlap φ)
- Fusion: validation-file global z, w ∈ {0,…,0.5} by validation nDCG@10 (ties → smaller w)
- Bootstrap: query-level (patients), B = 2000, the paper's seeds and draw positions
- Score: cross-encoder relevance logit of [patient view, trial title. rest], max_length 512
- Model `ncbi/MedCPT-Cross-Encoder` @ `71caf65d4927987813984f54c284405a13fcca49`
- Command: `PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 .venv/bin/python scripts/m3_baselines/medcpt_ce_run.py --baseline medcpt_ce`
- Seeds: bootstrap rng {"2022": [31415, 2022], "2021": [31415, 2021]}, B = 2000
- Queries: 75

## Metrics (test, mean over queries; Δ = fused − text, 95% CI)

| metric | text only | fused | Δ [95% CI] | p | n | CI excludes 0 | text − MPNet zero-shot [95% CI] | Δ − Δ(MPNet) [95% CI] |
|---|---|---|---|---|---|---|---|---|
| pooled AUC | 0.7321 | 0.7627 | +0.0306 [+0.0192, +0.0423] | 0.0010 | 75 | yes | -0.0402 [-0.0583, -0.0234] | +0.0270 [+0.0162, +0.0391] |
| hard AUC (2 vs 1) | 0.5180 | 0.5269 | +0.0089 [-0.0004, +0.0191] | 0.0620 | 75 | no | +0.0101 [-0.0117, +0.0312] | +0.0047 [-0.0046, +0.0149] |
| weak-vs-none AUC (1 vs 0) | 0.7675 | 0.7967 | +0.0292 [+0.0143, +0.0449] | 0.0010 | 75 | yes | -0.0724 [-0.0946, -0.0505] | +0.0275 [+0.0125, +0.0433] |
| AP | 0.3584 | 0.3733 | +0.0149 [+0.0065, +0.0230] | 0.0020 | 75 | yes | -0.0239 [-0.0414, -0.0065] | +0.0128 [+0.0039, +0.0210] |
| nDCG@10 | 0.5487 | 0.5440 | -0.0047 [-0.0223, +0.0119] | 0.5747 | 75 | no | -0.0341 [-0.0773, +0.0055] | +0.0002 [-0.0191, +0.0183] |
| P@10 | 0.4147 | 0.4080 | -0.0067 [-0.0280, +0.0133] | 0.4998 | 75 | no | -0.0267 [-0.0693, +0.0147] | -0.0000 [-0.0240, +0.0240] |
| MRR | 0.6249 | 0.6201 | -0.0048 [-0.0564, +0.0456] | 0.8486 | 75 | no | -0.0553 [-0.1609, +0.0452] | -0.0028 [-0.0632, +0.0560] |
| Recall@10 | 0.0896 | 0.0898 | +0.0002 [-0.0043, +0.0050] | 0.9225 | 75 | no | -0.0039 [-0.0154, +0.0069] | +0.0002 [-0.0050, +0.0056] |

MPNet zero-shot reference on the same queries and draws: pooled AUC text 0.7723, Δ +0.0035 [+0.0016, +0.0057]; hard AUC (2 vs 1) text 0.5079, Δ +0.0042 [+0.0015, +0.0074]; AP text 0.3823, Δ +0.0021 [-0.0007, +0.0050]; nDCG@10 text 0.5828, Δ -0.0049 [-0.0143, +0.0038]

## Reading rule and strength tier (fixed before running)

- pooled AUC: **survives**
- AP: **survives**
- Strength tier: **not stronger** (trained MPNet head text pooled AUC reference 0.7698)

## Selected fusion weights (validation only)

- 2021/fold_0: {"primary": 0.3, "C1_exact": 0.2, "C2_shuffled": 0.1, "C3ii_hier_w02": 0.2, "C3ii_exact_w02": 0.2, "sens_within_patient_z": 0.3}
- 2021/fold_1: {"primary": 0.5, "C1_exact": 0.3, "C2_shuffled": 0.0, "C3ii_hier_w02": 0.2, "C3ii_exact_w02": 0.2, "sens_within_patient_z": 0.5}
- 2021/fold_2: {"primary": 0.1, "C1_exact": 0.1, "C2_shuffled": 0.0, "C3ii_hier_w02": 0.2, "C3ii_exact_w02": 0.2, "sens_within_patient_z": 0.0}
- 2021/fold_3: {"primary": 0.1, "C1_exact": 0.1, "C2_shuffled": 0.0, "C3ii_hier_w02": 0.2, "C3ii_exact_w02": 0.2, "sens_within_patient_z": 0.2}
- 2021/fold_4: {"primary": 0.2, "C1_exact": 0.2, "C2_shuffled": 0.1, "C3ii_hier_w02": 0.2, "C3ii_exact_w02": 0.2, "sens_within_patient_z": 0.0}

## Controls (Δ, 95% CI)

- C1_exact: pooled AUC +0.0256 [+0.0171, +0.0347]; hard AUC (2 vs 1) +0.0060 [-0.0009, +0.0135]; AP +0.0145 [+0.0085, +0.0204]
- C2_shuffled: pooled AUC -0.0012 [-0.0026, +0.0001]; hard AUC (2 vs 1) -0.0002 [-0.0007, +0.0004]; AP -0.0008 [-0.0015, -0.0001]
- C3ii_hier_w02: pooled AUC +0.0342 [+0.0245, +0.0440]; hard AUC (2 vs 1) +0.0078 [+0.0023, +0.0136]; AP +0.0183 [+0.0121, +0.0244]
- C3ii_exact_w02: pooled AUC +0.0289 [+0.0202, +0.0380]; hard AUC (2 vs 1) +0.0069 [+0.0004, +0.0134]; AP +0.0161 [+0.0093, +0.0227]
- sens_within_patient_z: pooled AUC +0.0187 [+0.0093, +0.0293]; hard AUC (2 vs 1) +0.0059 [-0.0012, +0.0137]; AP +0.0077 [-0.0003, +0.0154]
- hier_minus_C2: pooled AUC +0.0317 [+0.0203, +0.0433]; hard AUC (2 vs 1) +0.0091 [-0.0002, +0.0192]; AP +0.0157 [+0.0071, +0.0239]
- C3i_hier_minus_exact: pooled AUC +0.0049 [+0.0010, +0.0091]; hard AUC (2 vs 1) +0.0029 [-0.0010, +0.0072]; AP +0.0004 [-0.0041, +0.0042]
- C3ii_hier_minus_exact_w02: pooled AUC +0.0053 [+0.0027, +0.0082]; hard AUC (2 vs 1) +0.0008 [-0.0019, +0.0036]; AP +0.0021 [-0.0003, +0.0047]

## 52 closed-unexposed patients (descriptive, n = 52)

- pooled AUC: Δ +0.0335 [+0.0191, +0.0497]; text − MPNet -0.0382 [-0.0623, -0.0140]; Δ − Δ(MPNet) +0.0290 [+0.0149, +0.0453]
- AP: Δ +0.0127 [+0.0012, +0.0238]; text − MPNet -0.0202 [-0.0436, +0.0028]; Δ − Δ(MPNet) +0.0103 [-0.0015, +0.0217]

Pre-test exposure: trials smoke and selection use 2021 topics that are 2021-CV test patients (protocol §0 exposed_topics)

## Checks

- Smoke (integrity only, validation subset): {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}
- device: {"device": "mps", "n": 64, "max_abs_logit_diff": 0.0010603666305541992, "pearson": 0.9999999984508647, "rule": "max |cpu - mps| <= 0.05 and Pearson >= 0.9999", "pass": true}
- Reruns: []
