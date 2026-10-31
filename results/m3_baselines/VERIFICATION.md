# M3 baselines: verification record

**POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected.**

Machine: Apple M2, 8 GB RAM, macOS 15.3.2. Interpreter `.venv/bin/python` (CPython 3.13.5, torch 2.8.0, transformers 4.55.4, sentence-transformers 5.1.0, numpy 2.3.2, scipy 1.16.1, nltk 3.9.1). Encoders ran on MPS; scoring, fusion and bootstrap ran on CPU. Environment for every run: `PYTHONHASHSEED=0`, and for every run after setup also `TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1`.

Code: `scripts/m3_baselines/` (new folder). It imports the existing confirmatory code unchanged: `trials_domain/fusion_confirm.py`, `scripts/trials_fusion_confirm/{analyze,score}.py`, `go_ppi_domain/fusion_confirm.py`, `scripts/go_ppi_fusion_confirm/analyze.py`, `go_function/features.py` (ESM batching and pooling) and `go_ppi_domain/data_converter.py`. None of these files was edited. No paper file was edited.

## Commands, in the order run (all from `.`)

| # | UTC (2026-10-29) | Command | Outcome |
|---|---|---|---|
| 1 | 03:40 | `PYTHONHASHSEED=0 nohup .venv/bin/python scripts/m3_baselines/setup_inputs.py > results/m3_baselines/logs/setup.log 2>&1 &` | Stopped by me: the unpinned file pattern started downloading every all-mpnet-base-v2 export format (not needed). I deleted only the partial `.incomplete` blobs that this download had created, then restricted the patterns |
| 2 | 03:42 | same command | Failed copying over a read-only copy of a Hugging Face blob; fixed with a copy helper that replaces the earlier copy |
| 3 | 03:43–03:45 | same command | Done: `_inputs/setup_info.json` (trials score export copied from `/tmp/trials_tar/x/results/trials_fusion_confirm/`, protein score groups from HF `ANONYMIZED/score-archive` @ `39a9a65521933f374c84541d045092414e29501e`, 25 masked MPNet chunk files, STRING v12 human FASTA sha256 `afe5ebc2…6ee1` with 19,699 records, the two literature PDFs with sha256 checked, and pinned model snapshots) |
| 4 | 03:48–03:53 | `nohup .venv/bin/python scripts/m3_baselines/encode.py --model spubmedbert --domain goppi > results/m3_baselines/logs/encode_spubmedbert_goppi.log 2>&1 &` | Done, 15,155 protein views |
| 5 | 03:53 | `nohup zsh -c 'while kill -0 72885 …; scripts/m3_baselines/encode_queue.sh' > logs/encode_queue.log 2>&1 &` (first queue version) | MedCPT trial encode started; it slowed from about 20 s to 450 s per 1,024-text block as the machine swapped (12.5 GB swap in use, the encode process paged out). I stopped it at block 37/48 (05:09) |
| 6 | 03:54 | `.venv/bin/python scripts/m3_baselines/trials_run.py --baseline mpnet` | Crashed after the gate comparison, in report assembly (array shape bug in the contrast code). Fixed; it touches only the stored MPNet reference, not a new baseline |
| 7 | 03:55 | `.venv/bin/python scripts/m3_baselines/trials_run.py --baseline mpnet` | **Trials reproduction gate PASS** (below) |
| 8 | 03:56 | `nohup .venv/bin/python scripts/m3_baselines/trials_run.py --baseline bm25 > logs/run_bm25_trials.log 2>&1 &` | Known-item check, smoke, determinism, then the single test evaluation for `bm25_trec2022` and `bm25_trec2021cv` |
| 9 | 03:58 | `nohup .venv/bin/python scripts/m3_baselines/goppi_run.py --baseline mpnet > logs/run_mpnet_goppi_gate.log 2>&1 &` | **Protein identity check and reproduction gate PASS** (below) |
| 10 | 04:01 | `.venv/bin/python scripts/m3_baselines/goppi_run.py --baseline spubmedbert > logs/run_spubmedbert_goppi.log 2>&1` | Single test evaluation, 3 protein cohorts |
| 11 | 04:59 and 05:09 | `nohup scripts/m3_baselines/encode_queue.sh > logs/encode_queue.log 2>&1 &` | I changed `encode.py` to free the MPS cache after every batch and to run in resumable 3-block processes (`--max-blocks 3`; a fresh process per chunk returns MPS memory). Finished blocks were kept. The queue then ran, one MPS job at a time: MedCPT trials (done 05:18), ESM-2 150M timing gate (05:19, projected 1.25 h ≤ 2 h, pass), ESM-2 150M (05:21–06:28), S-PubMedBert trials (06:28–06:54), MedCPT proteins (06:54–06:56). The MedCPT trial log before 04:59 was overwritten by the restart; its first 34 blocks ran 03:54–04:46 |
| 12 | 05:20 | `.venv/bin/python scripts/m3_baselines/trials_run.py --baseline medcpt > logs/run_medcpt_trials.log 2>&1` | Single test evaluation, 2 trial cohorts |
| 13 | 06:36 | `.venv/bin/python scripts/m3_baselines/goppi_run.py --baseline esm2_150m > logs/run_esm2_150m_goppi.log 2>&1` | Single test evaluation, 3 protein cohorts |
| 14 | 07:02 | `.venv/bin/python scripts/m3_baselines/trials_run.py --baseline spubmedbert > logs/run_spubmedbert_trials.log 2>&1` | Single test evaluation, 2 trial cohorts |
| 15 | 07:02 | `.venv/bin/python scripts/m3_baselines/goppi_run.py --baseline medcpt > logs/run_medcpt_goppi.log 2>&1` | Single test evaluation, 3 protein cohorts |
| 16 | 07:03 | inline label-free check: protein BM25 sparse pair scoring vs `BM25.scores` on 5 key-ordered protein pairs (no grades read) | Identical to all printed digits |
| 17 | 07:04 | `.venv/bin/python scripts/m3_baselines/goppi_run.py --baseline bm25 > logs/run_bm25_goppi.log 2>&1` | Optional run P5 of the plan (allowed if ≥ 3 h of budget remained; about 3.5 h of the 12–18 h had been used). Single test evaluation, 3 protein cohorts |
| 18 | 07:05–07:10 | `.venv/bin/python scripts/m3_baselines/summarize.py`; `.venv/bin/python scripts/m3_baselines/sanity_report.py` | Wrote `summary.md`, `_report_consistency.json` and `sanity/report.md` |
| 19 | fix pass 1 | edited `scripts/m3_baselines/summary_answer.md` (HuRI clause and the MedCPT-vs-trained-head wording), then `.venv/bin/python scripts/m3_baselines/summarize.py > results/m3_baselines/logs/summarize_fix1.log 2>&1` | Regenerated `summary.md`. Only the answer paragraph changed (one-line diff); all 18 `report.md` still match their JSON. No run was repeated and no test set was re-evaluated |

Read-only inspection commands (listing files, printing JSON keys, `vm_stat`, `footprint`, `df`) are omitted from the table.

## Test exposure

- Each new baseline × cohort test set was evaluated exactly once (commands 8, 10, 12, 13, 14, 15, 17). Every `run_info.json` has `"reruns": []`. The runners refuse to overwrite an existing `analysis.json` unless a rerun reason is given, and none was given.
- Before each test evaluation the only graded computations were the protocol's own validation-file weight selections and the integrity-only smoke run on a validation subset (trials: patients 2021_16, 2021_17, 2021_23 of the 2022 validation file; proteins: the first 3 cohort-A validation anchors). The smoke run kept no metric value.
- The encoders and the BM25 known-item check read no grades.
- The trials 2021 outputs carry the `pre_test_exposure` disclosure, and the 52 closed-unexposed-patient sensitivity is reported in every `*_trec2021cv` result.

## Sanity checks (details in `sanity/report.md`)

| Check | Outcome |
|---|---|
| Trials reproduction gate: stored MPNet zero-shot through the new builder and the same calls, compared with `analysis.json` (sha256 `90583a6f…`) zero-shot for every condition (point, p, 95/90/97.5% CI; 864 values), `trials_rank_extra.json` MRR/Recall@10 Δ and CI (48 values), text and fused levels for 8 metrics × 2 cohorts (32 values), and the 52-patient subset (18 values) | **PASS**, max \|diff\| = 0 for every group; every recomputed w equals the stored w. Example: 2022 text pooled AUC 0.795159 and Δ +0.01188 [+0.00567, +0.01879], identical to the stored values |
| Paper rounding | 2022 zero-shot AP text level is 0.365456 unrounded. That rounds to 0.365, while Table III prints 0.366. The gate uses the unrounded stored value, so this is not a gate failure. It is recorded in `mpnet_reproduction/trials/analysis.json` → `gate.paper_rounding_mismatches` for the paper-integration step. The orchestrator note says "0.3655 rounds half-up to 0.366", but the stored value is 0.36546, not 0.3655 |
| Protein reproduction gate: stored MPNet zero-shot vs `results/go_ppi_fusion_confirm/analysis.json` (sha256 `6bb18993…`) zero-shot estimates AZ-X, AZ-S, GZ-P, X-S, AZX-GZP × 8 metrics × 3 cohorts (1,200 values) and 21 stored weights | **PASS**, max \|diff\| = 0; weights identical. Example: protein-disjoint AZ-X Δ pooled +0.02206 [+0.01835, +0.02591] |
| Protein text identity: sha256 of every per-protein view in the masked MPNet chunks, and the rebuilt cosine vs the stored text | **PASS**: 0 missing, max \|diff\| 2.4e-7 (limit 1e-6) in A, 5 folds and HuRI |
| Trial alignment and text identity: 12 split/fold files; (patient, trial) order equals the stored arrays; record views equal the topics/trials corpus views | **PASS** (each trials run) |
| Smoke (integrity only) for every baseline and domain | **PASS** (finite, stored length, not constant within a query, selected w in the grid) |
| Device check (64 items, CPU vs MPS cosine ≥ 0.999) | **PASS** for every encoder side (min 0.99999982) |
| BM25 known-item check (200 random trials, title + conditions as query) | **PASS**: rank-1 rate 0.92 (threshold 0.90); tokeniser frozen afterwards, no fix needed |
| BM25 determinism (2022 scored twice) | **PASS**: byte-identical |
| BM25 plausibility (descriptive, after the run) | nDCG@10 0.347 (2022) and 0.343 (2021), P@10 0.260 and 0.212. This lies inside the range of Kusa et al.'s untuned full-corpus BM25+ runs (0.338 criteria only to 0.462 all fields), near the low end. It is below the research note's expectation that judged-pool re-ranking would sit above full-corpus numbers. Reasons are in `sanity/report.md`. Nothing was changed |
| ESM-2 150M timing gate and coverage | **PASS**: 15,155/15,155 sequences, 1,945 truncated at 1,022 residues, projected 1.25 h. The text-only pooled AUC of 0.63 is inside the predicted 0.50–0.65 |

## report.md ↔ JSON

Every `report.md` is generated by `scripts/m3_baselines/report.py::render(analysis.json, run_info.json)`, using only those two files. `summarize.py` re-renders each one from its JSON files and compares the result byte for byte with the stored `report.md`. All 18 matched (`_report_consistency.json`): bm25 × 5 cohorts, medcpt × 5, spubmedbert × 5 and esm2_150m × 3. `summary.md` is generated from the same `analysis.json` files. The MPNet rows in `summary.md` come from `mpnet_reproduction/{trials,goppi}/analysis.json`, which equal the stored confirmatory files exactly.

## What ran and what was skipped

- Ran (planned, ranks 1–6): T1 BM25 trials; T2 MedCPT trials; T3 S-PubMedBert trials; P1 S-PubMedBert proteins; P2 ESM-2 150M proteins; P3 MedCPT proteins. P5, BM25 on protein views, also ran because enough time remained.
- Not needed: P4 ESM-2 35M, the timing fallback, because the 150M gate passed.
- Skipped by the plan, section (g):
  - node2vec or any STRING-network baseline: label leakage, and it is degenerate on the protein-disjoint cohort.
  - ESM-2 650M and ProtT5-XL: memory and time on 8 GB. The existing 650M embeddings cover only 5,968 of the 15,155 proteins.
  - SapBERT: off-design for long texts.
  - Raw PubMedBERT: no sentence tuning. S-PubMedBert covers this.
  - Trained heads on the new encoders, cross-encoders and LLM re-rankers: compute cost.
- Total wall clock: about 3.5 h (03:40–07:10 UTC), inside the 12–18 h budget. No fallback from the plan's drop list was used.

## Notes for the paper-integration step

- The `seconds` field in each `cache/*/*/info.json` covers only the last resumed encoding process. Wall clock is in the table above.
- ESM-2 loads without its pooler weights (the transformers warning). The baseline uses the mean over residues of the last hidden layer, so the pooler is unused.
- MedCPT's "stronger than every existing text model" tier on the published split compares its point level 0.8420 with the paper's printed trained-head level 0.841. The trained per-model arrays are not stored, so this comparison is descriptive. The margin is 0.001, which is below the 3-dp resolution of the printed trained level.
- HuRI labels differ by baseline and must not be summarised as "null over all baselines". Pooled AUC vanishes over BM25, MedCPT and S-PubMedBert. AP vanishes over BM25 and S-PubMedBert. The gain is inconclusive over ESM-2 150M (Δ pooled +0.006 [−0.001, +0.013], 90% CI [+0.0002, +0.012]) and for MedCPT AP. Hard AUC is harmed over BM25.
- `goppi_run.py` was edited at 07:03 UTC, after the S-PubMedBert, ESM-2 and MedCPT protein runs (commands 10, 13 and 15) and before the protein BM25 run (command 17). The code review recomputed the MedCPT published-split pair scores and the text and Δ pooled AUC under the current file. Both matched `analysis.json` exactly (max diff 0).
- Command 16, the protein BM25 sparse-vs-reference check, was run inline and has no log file. Its result is recorded only in this table.
- Protein `run_info.json` files record ties in the text scores but not in the fused scores at the selected w. The trial runs record both. Ties do not change any reported number.
