# Protocol-to-paper mapping, deviations and timing

This document links every table, figure and headline claim of the paper to the protocol hypothesis or post hoc analysis it comes from (a), lists every deviation from the written protocols and every post hoc analysis with its date and reason (b), and states when the protocols were written and pinned relative to confirmatory test scoring (c).

Protocols: `protocols/protocol_go_ppi_fusion.md` (proteins, "GO protocol") and `protocols/protocol_trials_fusion.md` (trials, "trials protocol"). Both files carry the heading "Preregistration"; in this repository the word means a protocol written and pinned before confirmatory scoring, not a public registration (see (c)).

Abbreviations: AZ-X, the primary protein fusion (per-anchor z of text and of exact overlap of pruned GO-BP terms); GZ-P, the pre-declared secondary protein fusion (global z with simGIC); φ, the ontology similarity; w, the fusion weight; Bclean, the protein-disjoint replication population (`docs/SPLITS_AND_SELECTION.md` A.3); C1–C5, the named controls of each protocol; H1–H3, co-primary hypotheses (H1z–H3z for the zero-shot encoder); S1–S5, uncorrected secondary metrics.

Status labels: **confirmatory** = co-primary hypothesis with Holm correction; **pre-declared secondary** = named in the protocol, uncorrected; **descriptive** = named in the protocol as descriptive, no test; **post hoc** = added after the confirmatory analysis; **exploratory, pre-protocol** = computed before the protocol was written.

## (a) Paper element → source

Paper labels are the LaTeX labels of the submitted source. Result keys are JSON paths inside the named file; `<c>` stands for a cohort key and `<m>` for a metric key (`pooled`, `hard`, `easy`, `g1g0`, `ap`, `rr`, `ndcg10`, `p10`; trials add `r10` in the post hoc files).

### Proteins

| Paper element | Quantity | Protocol item | Status | Result file → key |
|---|---|---|---|---|
| Abstract, Introduction, `tab:proteins`, `fig:forest` | MPNet trained: change in pooled AUC, AP, hard AUC under AZ-X, cohort A and Bclean | GO protocol §1.1 H1, H2, H3, Holm(3) per cohort | confirmatory (A: frozen-pipeline confirmation; Bclean: replication) | `results/go_ppi_fusion_confirm/analysis.json` → `cohorts.<A|Bclean>.trained.estimates.AZ-X.<pooled|ap|hard>`; Holm: `cohorts.<c>.trained.AZ-X.holm` |
| `tab:proteins`, `fig:forest` | MPNet zero-shot: same three metrics | GO protocol §1.1 H1z–H3z | confirmatory (key secondary, own Holm) | same file → `cohorts.<c>.zeroshot.estimates.AZ-X.<m>`; `cohorts.<c>.zeroshot.AZ-X.holm` |
| `tab:proteins` | nDCG@10, easy AUC, weak-vs-none AUC, MRR, P@10 | GO protocol §1.2 S1–S5 | pre-declared secondary | same file → `cohorts.<c>.<trained|zeroshot>.estimates.AZ-X.<ndcg10|easy|g1g0|rr|p10>` |
| `tab:proteins` (HuRI rows), `sec:where` | HuRI cohort, all metrics | GO protocol §1.4 | pre-declared secondary | same file → `cohorts.huri.<trained|zeroshot>.estimates.AZ-X.<m>` |
| `tab:proteins` (Text / +GO levels) | metric levels without and with fusion | GO protocol §4 (reporting) | as the row | `results/go_ppi_fusion_confirm/report.md`; per-model levels in `analysis.json` → `cohorts.<c>.<enc>.estimates.AZ-X.<m>.per_model` |
| `tab:controls` "Shuffled annotations vs. text" | AZ-S (shuffled φ) vs text | GO protocol §1.5 C2 | confirmatory control (label gate) | `analysis.json` → `cohorts.<A|Bclean>.trained.estimates.AZ-S.<m>`; state: `cohorts.<c>.trained.AZ-X.c2` |
| `tab:controls` "Real minus shuffled" | X − S | GO protocol §1.5 C2 | confirmatory control | `analysis.json` → `cohorts.<c>.trained.estimates.X-S.<m>` |
| `tab:controls` "GO on top of text plus publication-count prior" | X − C5 | GO protocol §1.5 C5 | confirmatory control (label gate) | `analysis.json` → `cohorts.<c>.trained.estimates.X-C5.<m>`; state: `cohorts.<c>.trained.AZ-X.c5` |
| `tab:controls` "Unpruned minus pruned" | UX − X | GO protocol §1.5 C3 | pre-declared secondary | `analysis.json` → `cohorts.<c>.<enc>.estimates.C3:UX-X.<m>` |
| `tab:controls` "Hierarchy-aware minus exact", `sec:hier` | simGIC − exact (P − X) | GO protocol §1.5 C1 | pre-declared secondary (report-only) | `analysis.json` → `cohorts.<c>.<enc>.estimates.C1:P-X.<m>` |
| `tab:controls` "Masked-text models vs. earlier unmasked models" | retrained masked-text models vs the 15 published checkpoints | GO protocol §4.5 A-pub arm | descriptive | `analysis.json` → `sensitivities.A-pub (15 published checkpoints, descriptive)` |
| `tab:controls` "Positives mentioned in the text dropped" | AZ-X after dropping mention-flagged grade-2 records | GO protocol §4.5 | pre-declared sensitivity | `analysis.json` → `sensitivities.mention: drop flagged grade-2 records (A)` |
| `sec:where` degree tertiles | top − bottom STRING-degree tertile, pooled AUC, cohort A: −0.036 [−0.069, −0.009] | GO protocol §4.5 study-bias tertiles | descriptive, uncorrected | `analysis.json` → `sensitivities.study-bias tertiles A: STRING degree(anchor).top_minus_bottom.H1` |
| `tab:proteins`, `sec:where` | change per grade contrast, ±0.01 equivalence band on 90% intervals | GO protocol §1.1 H3, §1.2 S2, S3 | as the metric | `analysis.json` as above |
| `tab:proteins` §-rows BM25, MedCPT, S-PubMedBERT, ESM-2 | other zero-shot scorers with and without GO fusion | none | post hoc | `results/m3_baselines/<scorer>_goppi_<published|disjoint|huri>/analysis.json` → `metrics.<m>` (every file has `"post_hoc": true`) |
| `tab:proteins` "Ontology only" | φ alone (w = 1) | none | post hoc | `results/ontology_only/goppi_<published|disjoint|huri>/analysis.json` → `levels` |
| `tab:proteins` random-window and GO-negative rows, last row of `tab:controls`, `sec:ontoneg` | fusion over encoders trained with ontology-guided negatives | none | post hoc | `results/cdclres_fusion/summary.json` → `domains.proteins`; `results/cdclres_fusion/_analysis/proteins.json` → `cohorts.<published|huri>`, `coprimary` |
| `tab:cohorts` (protein rows) | queries / pairs per cohort | GO protocol §3 | design | `docs/SPLITS_AND_SELECTION.md` A |

### Trials

| Paper element | Quantity | Protocol item | Status | Result file → key |
|---|---|---|---|---|
| Abstract, Introduction, `tab:trials`, `fig:forest` | MPNet trained: change in pooled AUC and AP, 2022 and 2021 | trials protocol §1 H1, H2, Holm(2) per cohort | confirmatory (2022: frozen-pipeline confirmation; 2021: replication) | `results/trials_fusion_confirm/analysis.json` → `cohorts.<2022|2021>.trained.primary.<pooled|ap>`; Holm: `cohorts.<c>.trained_decisions.holm` |
| `tab:trials`, `fig:forest` | MPNet zero-shot: pooled AUC, AP | trials protocol §1 H1z, H2z | confirmatory (key secondary) | same file → `cohorts.<c>.zeroshot.primary.<pooled|ap>`; `cohorts.<c>.zeroshot_decisions.holm` |
| `tab:trials` | eligibility AUC (eligible vs excluded) | trials protocol §1 S4, predicted null, ±0.01 equivalence on the 90% interval | pre-declared secondary | `analysis.json` → `cohorts.<c>.<trained|zeroshot>.primary.hard`; state: `cohorts.<c>.trained_decisions.s4_state` |
| `tab:trials`, `sec:where` | relevance AUC (excluded vs not relevant) | trials protocol §1 S3 | pre-declared secondary | `analysis.json` → `cohorts.<c>.<enc>.primary.g1g0` |
| `tab:trials` | nDCG@10, P@10 | trials protocol §1 S1, S2 | pre-declared secondary | `analysis.json` → `cohorts.<c>.<enc>.primary.<ndcg10|p10>` |
| `tab:trials` MRR, Recall@10 (marked †) | reciprocal rank of the first eligible trial, share of eligible trials in the top 10 | none | **post hoc** (same scores, weights and bootstrap draws as the confirmatory analysis) | `results/trials_rank_extra/trials_rank_extra.json` → `<2022|2021>.<trained|zeroshot>.<rr|r10>` |
| `tab:controls` "Shuffled annotations vs. text" (trials rows) | C2 shuffled-topic φ | trials protocol §1 C2 | confirmatory control (label gate) | `analysis.json` → `cohorts.<c>.trained.C2_shuffled`; state: `cohorts.<c>.trained_decisions.c2_state` |
| `tab:controls` "Real minus shuffled" (TREC-CT 2021) | hierarchy − C2 | trials protocol §1 C2 | confirmatory control | `analysis.json` → `cohorts.2021.trained.hier_minus_C2` |
| `tab:controls` "Exact MeSH descriptors alone vs. text" | C1 exact-overlap φ | trials protocol §1 C1 | pre-declared secondary | `analysis.json` → `cohorts.<c>.trained.C1_exact` |
| `tab:controls` "Hierarchy-aware minus exact" (trials rows), `sec:hier` | C3 hierarchy − exact, form (i) | trials protocol §1 C3 | pre-declared secondary, "suggestive" | `analysis.json` → `cohorts.<c>.trained.C3i_hier_minus_exact` |
| Results text: 2021 gain on the 52 patients | closed-unexposed 2021 patients | trials protocol §4.4 | pre-declared sensitivity | `analysis.json` → `sensitivity_2021.unexposed_closed` |
| (reported in `report.md`) 39-patient subset | 52 minus the 13 dev-smoke patients | trials protocol §9 A0 | descriptive | `analysis.json` → `sensitivity_2021.unexposed_closed_minus_dev_smoke` |
| Results text: validation selected a zero weight for some trial models | validation-selected w per trained model under the primary rule: 8 of 19 (2022) and 4 of 15 (2021) | trials protocol §2.5 | as the analysis | `results/trials_fusion_confirm/analysis.json` → `cohorts.<c>.models.weights.*.primary`; `results/trials_fusion_confirm/scores/<2022/all|2021/fold_k>/selected_w.json`. Note: the paper text and `protocols/supporting/results_trials_fusion.md` L52 give "6 of 15" for 2021; the shipped weights give 4 of 15 |
| `tab:trials` §-rows BM25, MedCPT, S-PubMedBERT | other zero-shot scorers with and without MeSH fusion | none | post hoc | `results/m3_baselines/<scorer>_<trec2022|trec2021cv>/analysis.json` → `metrics.<m>` |
| `tab:trials` "Ontology only" | MeSH φ alone (w = 1) | none | post hoc | `results/ontology_only/<trec2022|trec2021cv>/analysis.json` → `levels` |
| `tab:trials` random-window and MeSH-negative rows, last row of `tab:controls`, `sec:ontoneg` | fusion over encoders trained with ontology-guided negatives (TREC-CT 2022 only) | none | post hoc | `results/cdclres_fusion/summary.json` → `domains.trials`; `results/cdclres_fusion/_analysis/trials_trec2022.json` → `coprimary`, `contrasts_vs_randwin` |
| `tab:cohorts` (trial rows) | patients / pairs per cohort | trials protocol §3 | design | `docs/SPLITS_AND_SELECTION.md` B |
| `tab:trials` §-rows "MedCPT cross-encoder" | MedCPT cross-encoder (zero-shot re-ranker) with and without MeSH fusion | none | post hoc (P5) | `results/m3_baselines/medcpt_ce_<trec2022|trec2021cv>/analysis.json` → `metrics.<m>`; selected weights in `scores/<2022/all|2021/fold_k>/selected_w.json` |

### Figures and method

| Paper element | Content | Source |
|---|---|---|
| `fig:forest` | H1/H2 (and H1z/H2z) per cohort, 95% intervals | `figures/fig_data.csv` rows `figure = fig3` (column `pid` = value identifier, `source` = originating report line), drawn by `figures/fig3_forest.py` |
| `fig:threeway` | within-query pooled AUC per cohort and scorer: text only, fused, ontology only, with the paired 95% CI flag of each change | `figures/fig_data.csv` rows `figure = fig4`, drawn by `figures/fig4_threeway.py` |
| `fig:ontologies` | two illustrative records (GO and MeSH) | `figures/fig_ontologies.py`; needs the raw ontology files (README, Data sources) |
| `fig:method` | method diagram, no numbers | `figures/fig2_method.py` |
| Methods "208 variants" sentence, exploratory numbers quoted in the protocols' §0 | the validation-only search and earlier exploration | GO protocol §0.1, §0.1b; trials protocol §0 | exploratory, pre-protocol | `docs/SPLITS_AND_SELECTION.md` C; `results/go_ppi_fusion_best/` |

Checked against the paper source of 2026-10-30 22:40 (local time). The release finalization step re-checks this table after the parallel paper edits.

## (b) Deviations and post hoc analyses

### Amendments logged in §9 of the protocols

| Id | Date | What | Reason | Confirmatory output seen? | Pins revision |
|---|---|---|---|---|---|
| Trials A0 | 2026-10-10 | Disclosure: the development smoke run scored the inner-validation fold of outer fold 0, which is a confirmatory test fold for k = 1. This exposed 13 of the 52 closed-unexposed 2021 patients (2021_7, 9, 12, 14, 29, 31, 32, 35, 43, 46, 47, 54, 67) and previewed the 2022 C2 control on the 15 published checkpoints. The pre-specified 52-patient sensitivity is unchanged; a descriptive 39-patient subset is added. | Found in the implementation code review | No | none (before r1) |
| Trials A1 | 2026-10-10 | All 19 cohort-2022 models retrained on one GPU host, instead of 15 published (development-machine) checkpoints plus 4 new GPU runs; 34 training runs in total. | Remove the confound between training device and seed (user decision) | No | none (before r1) |
| Trials A2 | 2026-10-11 | Gate-2 reproduction tolerances: continuous leaves 1e-6 → 1e-5, new per-query rank class 1e-3. Attempt 1 failed only on float32 tier medians (≤ 1.98e-6) and one per-patient AP (2.39e-4). | Cross-machine float32 noise, no code defect | No | creates r2 |
| Trials A3 | 2026-10-11 (event); text added after the analysis | First training attempt crashed at start-up because the remote MPNet snapshot was incomplete; snapshot re-downloaded at the pinned revision, ledger restarted, crashed attempt archived; no run excluded. | Environment failure | No (event before any checkpoint) | none. The A3 paragraph was written into the protocol after the confirmatory analysis and is not in the pinned text; see (c). |
| GO A1 | 2026-10-13 | Gate-2a per-anchor float-tie exception after 5 nDCG@10 per-anchor leaves failed on float32 tie order. | Cross-machine float32 ties | No | creates r2 |
| GO A2 | 2026-10-13 | Ties on the ranked (fused) score added to the exception. **Deviation: training started under r2 at 06:55 UTC, before gate 2 had passed** (user instruction); no retrained model was scored before gate 2 passed under r3. | Float32 ties on the fused score; training does not use the gate code | No | creates r3 |

Sources: trials protocol L671–L699; GO protocol L671–L732.

### Design deviations fixed before pinning (GO protocol §10, L734–L763)

The GO protocol's §10 lists every place where the protocol departs from the earlier exploratory findings or reviews, all decided before pins revision 1. The four rows introduced by protocol v4 (2026-10-13, after the 208-variant search, before any pinning) are:

- Primary fusion: AZ-X replaces GZ-P, which becomes the pre-declared secondary (L741).
- Weight rule: per-anchor z forms select w by global pooled AUC, global z forms by nDCG@10, each with the other rule as a sensitivity (L742).
- C1 at a fixed weight uses w = 0.4, the modal exploratory AZ-X weight (L745).
- Gate 2f: the confirmatory code must reproduce the AZ-X and GZ-P test numbers on the published checkpoints (L746).

Other §10 deviation rows (replication population Bclean as primary, C2 and C5 state rules, HuRI grade-1 restriction, shuffle forbidden set, typed variant, C5 as a label gate) are in the same table. `docs/SPLITS_AND_SELECTION.md` C gives the decision sequence that led to v4.

### Post hoc analyses (none of them in either protocol)

| Id | Date | Analysis | Reason | Result files |
|---|---|---|---|---|
| P1 | 2026-10-28 | Trial MRR and Recall@10, computed from the confirmed per-pair scores with the confirmed analysis code and the same bootstrap draws; the six confirmatory metrics are recomputed first and must match `analysis.json` exactly (120 values, maximum difference 0) | Rank metrics for the trials table were not in the confirmatory output | `results/trials_rank_extra/trials_rank_extra.json` |
| P2 | 2026-10-29 (runs 03:56–07:04 UTC) | Other zero-shot scorers: BM25, MedCPT bi-encoder, S-PubMedBERT (both domains), ESM-2 150M (proteins), each with and without fusion, with the confirmed fusion, weight-selection and bootstrap code | Reviewer request for stronger text baselines | `results/m3_baselines/` |
| P3 | 2026-10-29 (summary 12:07 UTC) | Fusion over encoders trained with ontology-guided negatives (random-window, MeSH-negative and GO-negative encoders from a separate training study) | Whether fusion still adds when the ontology already chose the training negatives | `results/cdclres_fusion/` |
| P4 | 2026-10-30 (18:01 UTC) | Ontology-only ranking (φ alone, w = 1) | Whether the ontology alone can rank candidates | `results/ontology_only/` |
| P5 | 2026-10-31 (scoring 01:50–02:53 UTC, analysis 02:53 UTC) | MedCPT cross-encoder (`ncbi/MedCPT-Cross-Encoder`, input [patient, trial title and text], 512 tokens) scoring every judged TREC-CT validation and test pool pair, with and without MeSH fusion, through the unchanged other-scorer trials design (weight grid, validation nDCG@10 selection, query bootstrap, single test evaluation) | Reviewer request for a stronger trial text baseline than the bi-encoders | `results/m3_baselines/medcpt_ce_trec2022/`, `results/m3_baselines/medcpt_ce_trec2021cv/` |
| P6 (Experiment 15) | 2026-11-15 | Extend the TREC-CT fusion weight grid from 0–0.5 to 0–1.0; first reproduce all 20 pinned-grid estimates exactly | Sensitivity to the confirmatory weight-grid upper bound | `results/additional_experiments/trials_full_grid/analysis.json` |
| P7 (Experiment 16) | 2026-11-15 | Measure offline and online scoring time, including estimated MPNet encoding, for protein and trial test pairs | Reviewer request to quantify inference cost | `results/additional_experiments/timing/timing.json` |
| P8 (Experiment 17) | 2026-11-15 | Re-extract patient MeSH descriptors after removing negated mentions, then rerun the unchanged fusion analysis | Reviewer question about negation handling in trial eligibility and relevance | `results/additional_experiments/plan_exp17_negation.md`; `results/additional_experiments/trials_negation/analysis.json` |
| P9 (Experiment 18) | 2026-11-15 | Replace sampled grade-0 protein pairs with STRING pairs linked only by non-experimental evidence; retain the scoring and analysis procedure | Test whether the protein gain depends on literature-linked negatives | `results/additional_experiments/plan_exp18_textmining_negatives.md`; `results/additional_experiments/proteins_linked_negatives/analysis.json` |
| P10 (Experiment 19) | 2026-11-15 | Build a STRING-labelled cohort using the HuRI cohort construction and scoring procedure | Test whether the HuRI null is associated with its label source | `results/additional_experiments/plan_exp19_string_huri_built.md`; `results/additional_experiments/proteins_string_huri_built/analysis.json` |

Every post hoc result file carries `"post_hoc": true` and a label. Experiments 15–19 are descriptive reviewer-requested analyses, not protocol-confirmatory tests. The paper marks post hoc metrics with † and post hoc scorers and encoders with §.

## (c) Timing statement

Both protocols were written, committed to the project's version control and pinned by sha256 in a pins file before any confirmatory test scoring. They were not registered on a public registry before testing, so they are not a public preregistration.

Each pins revision records the sha256 of the protocol text at that time. The protocol hash in every pins revision matches the protocol file at the corresponding commit (commit ids are redacted for review).

**Proteins (GO protocol)**

| Event | Time (UTC) | Protocol sha256 |
|---|---|---|
| Protocol v4 committed | 2026-10-13T04:52:34Z | `9dc31d7a…` |
| Pins r1 (`protocols/pins/go_ppi/pins.json` → `created_utc`) | 2026-10-13T06:26:15Z | `9dc31d7a1b4a9386cb01d810babe9fcacb0c17cc16dff39c85f0d6366d733851` |
| A1 committed | 2026-10-13T06:44:56Z | `f8401e72…` |
| Pins r2 | 2026-10-13T06:46:33Z | `f8401e723f7ffb8b1e5bf067b392c5017c5c26e3d22f2d503df030372ed98114` |
| Training started (A2 deviation) | 2026-10-13T06:55Z | (under r2) |
| A2 committed | 2026-10-13T08:24:12Z | `b2e3711f…` |
| Pins r3 | 2026-10-13T13:18:22Z | `b2e3711fef5cde7840eadcab61b311a4b3da1028bd0c4ccb6098d9e2230d505d` |
| Gate 2 passed (`results/go_ppi_fusion_confirm/gate_reproduction_r3.json`) | 2026-10-13T13:23:44Z | |
| Confirmatory scores written (score manifest, in the per-pair archive) | 2026-10-13T13:24:31Z | |
| Analysis (`results/go_ppi_fusion_confirm/analysis.json` → `created_utc`) | 2026-10-13T13:39:35Z | |

The 208-variant search and the cohort-A test scoring of 10 variants with the 15 published checkpoints (2026-10-12) came before the protocol (`docs/SPLITS_AND_SELECTION.md` C). Cohort A is labelled a frozen-pipeline confirmation for this reason.

**Trials (trials protocol)**

| Event | Time (UTC) | Protocol sha256 |
|---|---|---|
| Protocol v7 with A0 committed | 2026-10-11T02:17:45Z | `5131e082…` |
| A1 committed | 2026-10-11T02:52:32Z | `97820292…` |
| Pins r1 (`protocols/pins/trials/pins.json` → `created_utc`) | 2026-10-11T13:05:02Z | `9782029243e1f0dfa7221df2d01bb69196821e882d7872bd154be7b26c862a74` |
| A2 committed | 2026-10-11T13:17:47Z | `c6b4ca60…` |
| Pins r2 | 2026-10-11T13:20:24Z | `c6b4ca60c72d5245edc328655e2b08e2ae812b28cce0de81bc7a264bcc9021f2` |
| Gate 2 passed (`results/trials_fusion_confirm/gate_reproduction_r2.json`) | 2026-10-11T13:20:56Z | |
| Confirmatory scores written (`results/trials_fusion_confirm/scores/score_manifest.json`) | 2026-10-11T14:59:29Z | |
| Analysis (`results/trials_fusion_confirm/analysis.json` → `created_utc`) | 2026-10-11T14:59:53Z | |
| A3 paragraph added to the protocol file | 2026-10-11T21:48Z (file time) | `9d4191f8…` (current file, not pinned) |

Two copies of the trials protocol ship: `protocols/pinned/protocol_trials_fusion.pins_r2.md` is the text pinned by r2 (original sha256 `c6b4ca60…`), and `protocols/protocol_trials_fusion.md` is the current file, which differs from it only by the §9 A3 paragraph (7 added lines) written after the analysis. The GO protocol file equals the r3-pinned text (original sha256 `b2e3711f…`), so one copy ships.

**Anonymized copies.** For double-blind review, the shipped protocols, pins files, supporting reports and result files had identity strings replaced in place (user and host names, absolute paths, account names, branch names, commit ids, internal note paths). Line counts are unchanged, so cited line numbers stay valid, but the sha256 of a shipped copy no longer equals the pinned value. The original sha256 of each shipped protocol and pins file:

| Shipped file | Original sha256 |
|---|---|
| `protocols/protocol_go_ppi_fusion.md` | `b2e3711fef5cde7840eadcab61b311a4b3da1028bd0c4ccb6098d9e2230d505d` |
| `protocols/protocol_trials_fusion.md` | `9d4191f8447aaf30cd4a6da7344f0b06e681a0f3afa234f0b629a43a6826071f` |
| `protocols/pinned/protocol_trials_fusion.pins_r2.md` | `c6b4ca60c72d5245edc328655e2b08e2ae812b28cce0de81bc7a264bcc9021f2` |
| `protocols/pins/go_ppi/pins.json` | `b584d708921150c87a2c691670d050b884e750bf69b6c1f39fae5e89a67cc4a7` |
| `protocols/pins/go_ppi/pins_r2.json` | `7c461d70a59cceb1c48ef8978a3c0774b178b72949ba02fdb060294a6f3e86fd` |
| `protocols/pins/go_ppi/pins_r3.json` | `965e56f4bb062eba0346c6b9b2809248023ea34adc7a855d732235aeee7c2630` |
| `protocols/pins/trials/pins.json` | `04bcf1a5d57c3ec1777eb76b9438732c78d52a5ee8fb7c9a5d705cae64fe0fa2` |
| `protocols/pins/trials/pins_r2.json` | `b66823783d3967ddf23451c9de673db44d24e3f8618ddea661aad9a8acb8f335` |

The non-anonymized originals can be provided after review.

### Code integrity against the pins

The pins files record the sha256 of every code file used by the confirmatory runs (`code` table). Comparing the shipped files with those values (`protocols/pins/go_ppi/pins_r3.json` and `protocols/pins/trials/pins_r2.json`, 137 entries over both domains):

- 78 entries: shipped file identical to the pinned file.
- Changed, path constant only (the protocol path moved from the internal notes folder to `protocols/`): `go_ppi_domain/fusion_confirm.py`, `trials_domain/fusion_confirm.py` (both domains' pins), `scripts/trials_fusion_confirm/dump_code_hashes.py`.
- Changed, internal-note path in a comment or an unused constant replaced by `<internal-notes>/`: `go_ppi_domain/withholding_constants.py`, `scripts/run_learning_curve_point.py` (both domains), `scripts/trials_fusion_confirm/requirements-remote.txt` (both domains).
- Changed, package re-exports removed: `contrastive_learning/__init__.py` (both domains). The pinned version eagerly re-exported modules that the pipelines never call; the shipped version imports nothing, and every pipeline imports its modules directly.
- Pinned but not shipped (48 entries), because no shipped entry point uses them: `contrastive_learning/{__main__,career_graph,career_graph_builder,cli,contrastive_classification_model,data_adapter,data_splitter,evaluator,fine_tuning_trainer,monitoring_integration,ontology_skill_matcher,pipeline,pipeline_config,training_mode_detector,training_strategy,two_phase_metrics,two_phase_orchestrator,two_phase_trainer,view_generator}.py` (both domains), `go_ppi_domain/withholding_targets.py`, `scripts/go_independent_signal_diagnosis.py`, `trials_domain/{concept_extractor,criterion_pilot,data_converter,label_budget}.py` (both domains where listed).

The post hoc runners are not in the pins. They import the pinned fusion, weight-selection and bootstrap code unchanged; their own path constants were made relative to the repository root (`scripts/m3_baselines/common.py`, `scripts/ontology_only/common.py`, `scripts/cdclres_fusion/common.py`, `scripts/trials_rank_extra/trials_rank_extra.py`). The ESM-2 batching and mean-pooling functions used by `scripts/m3_baselines/encode.py` were copied unchanged into `scripts/m3_baselines/esm_embed.py`; the library they came from is not shipped.
