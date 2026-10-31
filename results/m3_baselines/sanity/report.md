# M3 baselines: sanity checks

**POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected.**

## 1. Reproduction gate (MPNet zero-shot through the new runner)

The stored MPNet zero-shot text scores were written into the new score-tree layout by the same builder used for every new baseline and passed through the same weight selection, metric and bootstrap calls.

- Trials: **PASS**. Max |diff| vs `analysis.json` zero-shot (all conditions, 6 metrics; point, p, 95/90/97.5% CI): 0.0e+00 over 864 values; MRR/Recall@10 Δ and CI vs `trials_rank_extra.json`: 0.0e+00; text and fused levels (8 metrics × 2 cohorts): 0.0e+00; 52-patient unexposed subset: 0.0e+00. Every recomputed w equals the stored zero-shot w: True.
  - Example: 2022 zero-shot text pooled AUC 0.795159 (Table III 0.795); Δ pooled +0.01188 [+0.00567, +0.01879] (stored +0.01188 [+0.00567, +0.01879]).
  - Known rounding mismatch with the paper (not a gate failure; the unrounded stored value is the reference): 2022 ap text level 0.365456 vs Table III 0.366. At 3 dp this value is 0.365.
- Proteins: **PASS**. Max |diff| vs `results/go_ppi_fusion_confirm/analysis.json` zero-shot estimates (AZ-X, AZ-S, GZ-P, X-S, AZX-GZP × 8 metrics × 3 cohorts; point, p, CIs): 0.0e+00 over 1200 values; 21 recomputed w equal the stored zero-shot w: True.
  - Example: protein-disjoint AZ-X Δ pooled +0.02206 [+0.01835, +0.02591] (stored +0.02206 [+0.01835, +0.02591]).
  - MPNet zero-shot text levels vs paper Table II (3 dp): A pooled 0.8297 (match); A ap 0.6456 (match); A ndcg10 0.7683 (match); Bclean pooled 0.8490 (match); Bclean ap 0.6724 (match); Bclean ndcg10 0.7777 (match); huri pooled 0.5803 (match); huri ap 0.3382 (match); huri ndcg10 0.4478 (match).

## 2. Protein text identity

- sha256 of every per-protein masked view is found in the stored MPNet chunks for every protein of every stored pair (missing: 0); the cosine rebuilt from those chunks matches the stored zero-shot text to max |diff| 2.4e-07 (limit 1e-6) in the published split, all 5 protein-disjoint folds and HuRI. **PASS**.

## 3. Smoke runs (integrity only, validation subset; no metric value kept)

- MPNet proteins: {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}
- bm25 (trials): {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}
- bm25 (proteins): {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}
- medcpt (trials): {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}
- medcpt (proteins): {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}
- spubmedbert (trials): {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}
- spubmedbert (proteins): {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}
- esm2_150m (proteins): {"finite": true, "length_equals_stored": true, "not_constant_within_query": true, "selected_w_in_grid": true, "pass": true}

## 4. Trials alignment and text identity

- bm25: 12 split/fold files; every (patient, trial) sequence equals the stored arrays and every record view equals the topics.jsonl / trials.jsonl view.

## 5. BM25

- Known-item check (label-free, before any patient query was scored): rank-1 rate 0.920 on 200 random trials (threshold 0.90) → **PASS**; tied share among rank-1 cases 0.0; mean share of tied scores within a query 0.548; mean zero-score fraction 0.000 (every trial view contains the field labels 'Trial' and 'Conditions', so no document scores exactly 0). Tokeniser frozen after the check.
- Index: N = 48714, vocabulary 71179, avgdl 178.9 tokens.
- Determinism: {"pass": true, "check": "BM25 2022 scored twice; validation_text and test_text byte-identical (np.array_equal and sha256 of tobytes)"}.
- Plausibility of BM25 levels (after the full run; descriptive, triggers no change): trec2022 text-only nDCG@10 0.347, P@10 0.260; trec2021cv text-only nDCG@10 0.343, P@10 0.212. Literature BM25 on the full TREC corpus (Kusa et al. 2023): BM25+ all fields 0.437 / 0.312 (2022) and 0.462 / 0.276 (2021); BM25+ criteria only 0.338 (2022) and 0.367 (2021) nDCG@10. Our values fall inside the range of these untuned BM25 variants, near the criteria-only end. The research note expected judged-pool re-ranking to sit above full-corpus numbers; it does not, which is consistent with the pool holding only documents that the 41 TREC runs already ranked high (many lexically similar to the patient), our gain coding 0/1/3 (vs 0/1/2), and a trial view that includes exclusion criteria, which Kusa et al. report lowers BM25. BM25 ranks excluded trials above eligible ones (hard AUC < 0.5), which the eligible-weighted gains penalise.

## 6. Device checks and encoder settings

- esm2_150m_goppi/proteins: `facebook/esm2_t30_150M_UR50D` @ `a695f6045e2e32885fa60af20c13cb35398ce30c`, n = 15155, device check {"device": "mps", "n": 64, "min_cosine": 0.9999998807907104, "pass": true}, encoder {"max_residues": 1022, "pooling": "mean of last hidden layer over residues (BOS/EOS/pad excluded)", "token_budget": 8192}, 1676 s
- medcpt_goppi/proteins: `ncbi/MedCPT-Article-Encoder` @ `d05a736da4bb84ee4057b7f7999485be6ed85465`, n = 15155, device check {"device": "mps", "n": 64, "min_cosine": 0.9999998211860657, "pass": true}, encoder {"max_length": 512, "pooling": "[CLS] of last hidden state", "input": "[title, rest] pair"}, 43 s
- medcpt_trials/topics: `ncbi/MedCPT-Query-Encoder` @ `d83a36cc6b8e3a5c5e9d9d6ba156808c1643dcbc`, n = 125, device check {"device": "mps", "n": 64, "min_cosine": 0.9999998211860657, "pass": true}, encoder {"max_length": 512, "pooling": "[CLS] of last hidden state", "input": "text"}, 3 s
- medcpt_trials/trials: `ncbi/MedCPT-Article-Encoder` @ `d05a736da4bb84ee4057b7f7999485be6ed85465`, n = 48714, device check {"device": "mps", "n": 64, "min_cosine": 0.9999998807907104, "pass": true}, encoder {"max_length": 512, "pooling": "[CLS] of last hidden state", "input": "[title, rest] pair"}, 33 s
- spubmedbert_goppi/proteins: `pritamdeka/S-PubMedBert-MS-MARCO` @ `96786c7024f95c5aac7f2b9a18086c7b97b23036`, n = 15155, device check {"device": "mps", "n": 64, "min_cosine": 0.9999998807907104, "pass": true}, encoder {"max_seq_length": 350, "pooling": "sentence-transformers modules (mean)", "normalised": false}, 280 s
- spubmedbert_trials/topics: `pritamdeka/S-PubMedBert-MS-MARCO` @ `96786c7024f95c5aac7f2b9a18086c7b97b23036`, n = 125, device check {"device": "mps", "n": 64, "min_cosine": 0.9999998211860657, "pass": true}, encoder {"max_seq_length": 350, "pooling": "sentence-transformers modules (mean)", "normalised": false}, 2 s
- spubmedbert_trials/trials: `pritamdeka/S-PubMedBert-MS-MARCO` @ `96786c7024f95c5aac7f2b9a18086c7b97b23036`, n = 48714, device check {"device": "mps", "n": 64, "min_cosine": 0.9999998807907104, "pass": true}, encoder {"max_seq_length": 350, "pooling": "sentence-transformers modules (mean)", "normalised": false}, 86 s
- Note: the seconds above cover only the last resumed encoding process. Encodes ran in resumable 3-block processes after memory pressure slowed the first MedCPT trial encode (see VERIFICATION.md); a resumed block uses the same model, device and inputs, so the embeddings do not depend on where a run was paused.
- ESM timing gate esm2_150m_goppi: {"model": "facebook/esm2_t30_150M_UR50D", "revision": "a695f6045e2e32885fa60af20c13cb35398ce30c", "proteins": 15155, "sequences_found": 15155, "n_truncated_1022": 1945, "sample_seconds": 59.3, "projected_hours": 1.25, "limit_hours": 2.0, "pass": true, "device": "mps"}
