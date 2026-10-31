# Splits and selection

This document explains how every evaluation cohort was built and how the protein fusion form was chosen. Every count is taken from a file in this repository; the source is given next to each number as `file Lnnn` (line in a Markdown file) or `file` → `key` (JSON key path). Line numbers refer to the shipped copies, which have the same line numbering as the originals.

Abbreviations: GO-BP, Gene Ontology biological-process terms; φ, the ontology similarity of a query–candidate pair; w, the fusion weight in `(1 − w)·z(text) + w·z(φ)`; AUC, area under the ROC curve; AP, average precision; nDCG@10, normalised discounted cumulative gain at rank 10; CV, cross-validation; HuRI, the Human Reference Interactome (a systematic yeast-two-hybrid screen).

Grades. Proteins: 2 = STRING high-confidence interaction, 1 = weak evidence, 0 = no interaction (`data_manifests/go_ppi_splits.split_manifest.json` → `grade_mapping`). Trials: 2 = eligible, 1 = excluded (TREC label "ineligible"), 0 = not relevant (`data_manifests/trec_ct_splits.split_manifest.json` → `grade_mapping`).

## A. Proteins (GO/PPI)

### A.1 Universe and the published split (cohort A files)

| Quantity | Value | Source |
|---|---|---|
| Proteins in the universe | 15,155 | `protocols/protocol_go_ppi_fusion.md` L275 |
| Graded pairs | 572,637 | `data_manifests/go_ppi_splits.split_manifest.json` → `pairs_total`; protocol L275 |
| Split strategy | protein-disjoint: proteins are partitioned and a pair is kept only when both proteins fall in the same partition | manifest → `strategy`, `policy` |
| Split seed, validation / test fraction | 42, 0.1 / 0.2 | manifest → `seed`, `val_fraction`, `test_fraction` |
| Proteins per partition (train / validation / test) | 10,608 / 1,457 / 3,014 | manifest → `entities_per_split` |
| Proteins shared between partitions | 0 for each pair of partitions | manifest → `entity_overlap_between_splits` |
| Cross-partition pairs dropped | 261,608 | manifest → `pairs_dropped_cross_split` |
| Anchors (queries) train / validation / test | 4,948 / 697 / 1,396 | manifest → `anchors` |
| Records train / validation / test | 15,708 / 5,587 / 22,341 | manifest → `records` |
| Validation records by grade 2 / 1 / 0 | 321 / 2,479 / 2,787 | manifest → `records_by_grade.validation` |
| Test records by grade 2 / 1 / 0 | 1,165 / 10,011 / 11,165 | manifest → `records_by_grade.test` |
| Training records | grade 2 only (15,708) | manifest → `records_by_grade.train` |
| Grade-0 cap per anchor | 20 on validation, none on test | manifest → `val_no_interaction_cap`, `test_no_interaction_cap`; protocol L249 |

### A.2 Cohort A (confirmation on the published split)

- Models: 19 retrained text models, data fractions F ∈ {10, 25, 50, 75, 100} × seeds {42, 13, 21}, plus seeds {87, 123} at F 25 and 100 (`protocols/protocol_go_ppi_fusion.md` L240).
- Masked training rows per fraction: 1,571 / 3,927 / 7,854 / 11,781 / 15,708 for F 10 / 25 / 50 / 75 / 100; 321 validation positives (`protocols/pins/go_ppi/pins_r3.json` → `derived.cohortA_inputs.row_counts`, `derived.cohortA_inputs.validation_positive`; protocol L242).
- Weight selection: the published validation file (5,587 records, 697 anchors, grade 0 capped at 20); test: the published test file (22,341 records, 1,396 anchors, uncapped) (protocol L249).
- 729 of the 1,396 test anchors have a hard contrast (both a grade-2 and a grade-1 candidate) (`protocols/supporting/results_go_ppi_fusion_confirm.md` L22); 42 test anchors have no annotation after pruning, so φ is empty (`results/go_ppi_fusion_confirm/analysis.json` → `counts`).
- Exposure: every cohort-A test and validation anchor had already been scored under fusion before the protocol was written, including the primary fusion form itself. Cohort A is therefore labelled a frozen-pipeline confirmation, not an independent test (protocol L40, §0.3 L44–L62).

### A.3 Cohort B and Bclean (replication, protein-disjoint CV)

- Folds: 5-fold protein-disjoint CV over all 15,155 proteins, fold seed 2027 (`pins_r3.json` → `derived.cv.n_folds`, `derived.cv.fold_seed`; protocol L275–L278).
- Identical-view groups: proteins whose masked text bodies are identical are kept in one fold; 14 groups covering 31 proteins, largest 4 (`pins_r3.json` → `derived.cv.group_counts`; protocol L276).
- Per outer fold k: test = fold k, inner validation = fold (k + 1) mod 5, train = the other three folds; a pair is kept only if both proteins are in the same partition (protocol L278).
- Records per fold (`pins_r3.json` → `derived.cv.fold_records.fold_k.{train,validation,test}`, summed over grades): train / validation / test = 10,991 / 22,736 / 24,294 (fold 0), 11,203 / 22,848 / 22,736 (fold 1), 11,811 / 22,151 / 22,848 (fold 2), 11,719 / 22,600 / 22,151 (fold 3), 10,802 / 24,294 / 22,600 (fold 4). Fold 0 test by grade 2 / 1 / 0: 1,359 / 11,008 / 11,927.
- Cross-partition pairs dropped per fold: 322,590 / 320,331 / 318,970 / 318,163 / 322,302 (`pins_r3.json` → `derived.cv.dropped_pairs`).
- Models: 15 = 5 folds × seeds {13, 21, 42}. All five folds complete (`results/go_ppi_fusion_confirm/analysis.json` → `counts`).
- Test anchors over all folds (all_B): 7,041 (`analysis.json` → `counts`).
- **Excluded proteins.** `exposed` = every protein in the published validation or test file, 1,457 + 3,014 = 4,471 proteins; `exposed_closed` = 4,481 after closing over identical-view groups (`pins_r3.json` → `derived.cv.exposure.exposed`, `derived.cv.exposure.exposed_closed`, list lengths; protocol L283).
- **Bclean** (the replication population) = cohort-B test anchors outside `exposed_closed`: 4,942 anchors, of which 2,669 have a hard contrast (pre-pinning floor 2,400); all_B has 3,834 hard-defined anchors; anchor-list sha256 `e8911581…` (`pins_r3.json` → `derived.bclean.{n_anchors,hard_defined,all_B_hard_defined,sha256}`; `results_go_ppi_fusion_confirm.md` L23).
- Bclean test records whose partner is an exposed protein: 23,758 (`pins_r3.json` → `derived.bclean_records_with_exposed_partner`). The anchor is never exposed; only the partner may be.
- Bclean test pairs: 80,507, the number of test records over the five folds whose anchor is in the Bclean list; all 4,942 Bclean anchors occur in the test arrays (computed from the per-pair archive, `m3_baselines/_inputs/go_ppi/scores/B/fold_k/phis_test.npz` → `anchors`; equals paper Table I).
- Rejected replication option: "unused raw-STRING proteins" is infeasible, because the test partition has 0 anchor-eligible proteins that are not already anchors, and the 3,735 unused STRING genes have no BP annotation after the guards (`protocols/protocol_go_ppi_fusion.md` L273; `protocols/supporting/findings_go_ppi_fusion.md` L221).

### A.4 HuRI cohort (literature-independent labels)

- Universe: the 3,014 test-partition proteins of the published split, which no cohort-A model saw in training (protocol L287).
- Anchors: 768 test-partition proteins with at least one HuRI partner in the partition (pre-pinning expectation 769 ± 5) (`pins_r3.json` → `derived.huri.counts.anchors`; protocol L289).
- Grade 2: 2,850 directed HuRI pairs (expected 2,860) (`derived.huri.counts.grade2_directed_pairs`; protocol L290).
- Grade 0: 12,776 non-partners matched to each positive on HuRI-degree decile × BP-closure-size decile, up to 20 per anchor; 2,584 draws had no match and were skipped (`derived.huri.counts.grade0`, `unmatched_grade0_draws`; protocol L291).
- Grade 1: 1,302 STRING weak-evidence partners among HuRI-observed proteins (2,924 without that restriction, a sensitivity); hard-defined anchors 395 (415 unrestricted) (`derived.huri.counts.grade1_counts`, `hard_defined_anchors`).
- 63 HuRI positives are also STRING grade 2 (`derived.huri.counts.huri_positives_that_are_string_grade2`).
- Test pairs: 2,850 + 1,302 + 12,776 = 16,928 (paper Table I).
- No weight is fit on HuRI: each cohort-A model is scored with its cohort-A validation-selected w (protocol L295).

## B. Trials (TREC Clinical Trials)

### B.1 TREC-CT 2022 cohort (confirmation)

| Quantity | Value | Source |
|---|---|---|
| Policy | train and validation from 2021 topics, test = 2022 topics | `data_manifests/trec_ct_splits.split_manifest.json` → `policy` |
| Split seed, validation fraction | 42, 0.2 | manifest → `seed`, `val_fraction` |
| Patients (topics) train / validation / test | 60 / 15 / 50 | manifest → `topics` |
| Records train / validation / test | 4,408 / 3,108 / 35,394 | manifest → `records` |
| Validation by grade 2 / 1 / 0 | 1,162 / 1,046 / 900 | manifest → `records_by_grade.validation` |
| Test by grade 2 / 1 / 0 | 3,939 / 3,036 / 28,419 | manifest → `records_by_grade.test` |
| Not-relevant cap per patient | 60 on validation, none on test | manifest → `val_not_relevant_cap`, `test_not_relevant_cap` |
| Judged trials missing from the corpus | 0 | manifest → `missing_trials` |
| Models | 19 retrained (same F × seed design as proteins), all on one GPU host (§9 A1) | `protocols/protocol_trials_fusion.md` L680–L687; `protocols/pins/trials/pins_r2.json` → `cohort2022.new_runs` (19 entries) |

### B.2 TREC-CT 2021 cohort (replication, patient-disjoint CV)

- 75 patients in 5 folds of 15, fold seed 2021 (`pins_r2.json` → `cohort2021.fold_seed`, `cohort2021.n_folds`, `cohort2021.folds`).
- Paraphrase components: topics joined by a fixed list of known paraphrase pairs or by frozen-encoder cosine ≥ 0.80 are kept in one fold; 15 multi-topic components, the largest with 5 topics, under a cap of 6 (`pins_r2.json` → `cohort2021.components`, `cohort2021.cosine_threshold`, `cohort2021.max_component`; protocol L185–L208).
- Per outer fold k: test = fold k, inner validation = fold (k + 1) mod 5, train = the other three; the inner validation fold serves checkpoint selection, z statistics and w selection, and the test fold is not read before scoring (protocol L219–L224).
- Records per fold train / validation / test (`pins_r2.json` → `cohort2021.records`): 3,126 / 3,575 / 7,806 (fold 0), 3,559 / 3,130 / 6,920 (fold 1), 3,124 / 3,633 / 6,936 (fold 2), 3,407 / 2,633 / 7,646 (fold 3), 3,494 / 3,118 / 6,524 (fold 4). Test total 35,832 over 75 patients. Validation grade 0 is capped at 60 per patient (protocol L233).
- Skipped (missing) trials: 0 in every fold and partition (`pins_r2.json` → `cohort2021.skipped_missing_trials`).
- Models: 15 = 5 folds × seeds {13, 21, 42} (`pins_r2.json` → `cohort2021.seeds`).
- Fold-level manifests: `data_manifests/trials_cv2021/`.

### B.3 Exposure of 2021 patients

- 15 `exposed_topics`: the 2022 cohort's validation patients, used as the weight-validation set in the exploration (protocol L25; `pins_r2.json` → `cohort2021.exposed_topics`).
- `exposed_closed`: 23 patients, the 15 plus their 8 paraphrase partners; 52 patients are closed-unexposed (protocol L25, L207; `pins_r2.json` → `cohort2021.exposed_topics_closed`).
- The development smoke run later scored 13 of the 52 under fusion on the validation side (§9 A0; protocol L671–L678; `pins_r2.json` → `cohort2021.dev_smoke_exposed_topics`, 13 entries). The pre-specified sensitivity uses all 52; a descriptive subset drops the 13 (39 patients) (`results/trials_fusion_confirm/analysis.json` → `sensitivity_2021.unexposed_closed`, `sensitivity_2021.unexposed_closed_minus_dev_smoke`).

## C. The 208-variant validation-only search that chose the protein fusion form

The search was exploratory and ran before either protocol existed. It used the 15 published (unmasked-text) protein checkpoints, not the retrained confirmatory models. The decision sequence:

1. **Reproduction gate (before the search).** The search code reproduced the published fusion: 15/15 selected weights equal under both weight rules, and 251,820 published test leaves bit-identical (`protocols/supporting/results_go_ppi_fusion_best.md` L197; `results/go_ppi_fusion_best/reproduction.json`).
2. **Search (validation only).** 208 variants (`results/go_ppi_fusion_best/search_log.jsonl`, 208 lines; `results/go_ppi_fusion_best/finalists.json` → `n_variants_logged`) were scored with the 15 checkpoints held fixed, on the published validation split only (697 anchors, 5,587 records; file sha256 in `finalists.json` → `validation`), with anchor-grouped 5-fold cross-fitting, fold seed 20261012. A code guard blocked every test file during the search (`results_go_ppi_fusion_best.md` L186; `protocols/protocol_go_ppi_fusion.md` L24; the guard is `go_ppi_fusion/guard.py`). Stages (L187–L195): (0) the published form; (1) a 31-φ screen over BP/MF/CC × simGIC, ancestor, exact and IC-direct overlap, Resnik, is_a-only and multi-aspect, each on unpruned and pruned annotations; (2) inner selection metric and grid step; (3) missing-φ handling × weight scope; (4) rank, reciprocal-rank, per-anchor z and coverage forms; (5) two-φ linear forms; (6) logistic, pairwise and gradient-boosted stackers.
3. **Selection rule, then freeze.** Criterion: mean over the 15 checkpoints of the mean cross-fitted change in hard AUC, pooled AUC, AP and nDCG@10. Three slots: F1 best overall; F2 best whose GO inputs are all leak-pruned; F3 best with at most one tuned parameter and no learned model; ties go to fewer parameters, then log order (`finalists.json` → `rule`). Frozen at 2026-10-12 22:02:20 local time (`finalists.json` → `frozen_at`).
4. **Pre-test plan and amendment (validation only).** `test_plan.json` (frozen 2026-10-12 22:21:47) fixed 10 test variants and a winner. A fold-sensitivity check on validation only (protein-disjoint and size-matched fit sets; `results_go_ppi_fusion_best.md` §5 L117–L136; `results/go_ppi_fusion_best/fold_sensitivity_sizematched.json`) showed that the learned stackers' cross-fitting lead came from partners shared across folds. The amendment `test_plan_amendment.json` (2026-10-12 22:24:19, before test scoring; sha256 `efe265f5…`, protocol L647) re-declared the winner as F3_P, the per-anchor z fusion of exact pruned BP-term overlap (later named AZ-X) (`results_go_ppi_fusion_best.md` L134).
5. **Test scored once.** 2026-10-12 22:28:46: 10 variants on the published test file with the 15 published checkpoints (`results/go_ppi_fusion_best/test_results.json` → `created_at`; sha256 `4cb540ab…`; protocol L25–L29).
6. **Protocol v4.** The GO protocol then made AZ-X the primary fusion and the earlier primary (GZ-P, global z fusion with simGIC) the pre-declared secondary (protocol L3; §10 rows "primary fusion" L741, "weight rule" L742, "C1 fixed w" L745, "gate 2f" L746). The search never read test data, but AZ-X was adopted as primary after its cohort-A test result was known. This is why cohort A is labelled a frozen-pipeline confirmation (protocol L40), and Bclean, whose anchors and models the search never touched (protocol §0.3, L54–L57), is the replication.
7. **Pinned before any confirmatory scoring.** Pins revision 1 of the GO protocol was written 2026-10-13T06:26:15Z, before any retrained model was scored (`protocols/pins/go_ppi/pins.json` → `created_utc`); see `docs/PROTOCOL_MAPPING.md` (c) for the full timeline.

Known weakness: the validation cross-fitting ranked fusion forms usefully but did not predict test magnitudes (validation caps grade 0 at 20 per anchor while test is uncapped, and the anchor-grouped folds shared partners) (`results_go_ppi_fusion_best.md` L136, L217).
