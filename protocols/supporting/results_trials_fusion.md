# TREC-CT MeSH fusion confirmation: results

Preregistered protocol `protocol_trials_fusion.md` (v7 + §9 A0–A3), run once on one remote host (NVIDIA L40S; torch 2.14.1+cu130, sentence-transformers 5.1.0, Python 3.12.3) under `pins_r2.json` (sha256 `b66823783d3967ddf23451c9de673db44d24e3f8618ddea661aad9a8acb8f335`). **Verified on the Mac from the returned tarball** (sha256 `8fdf1c5ff2db34967e9d8017b015a3ccb0b62d93c6a2728e9cbacbd7725edba7`):
- the ledger has 34 passed runs in the pinned order, all on `cuda`/NVIDIA L40S, with the original cache untouched and the expected audit fields;
- the pins chain r1 → r2 is valid, with exactly the two declared A2 fields and `confirmatory_output_seen = false`;
- the transfer check (including the code check) and gate 2 r2 both passed;
- scores and analysis were produced under `pins_r2.json`;
- the point estimates recomputed independently from the per-pair scores equal `analysis.json` exactly (24 cells: H1, H2, S4 × primary, C1, C2, C3(i) × both cohorts);
- no topic in any of the 12 scored files received its own or a paraphrase partner's MeSH set;
- the 2021 test folds are disjoint, cover all 75 patients, and split no paraphrase group.

Training wall time was 62 min in total for the 34 runs (at most 162 s per run).

**Headline (preregistered rule):** MeSH fusion improves within-patient ranking, **replicated** (H1: replicated; H2: replicated). No exposure warning, no inconclusive-control suffix, no exclusions, no p/CI disagreements.

**Claim this supports:** at inference time, fusing the text score with patient–trial MeSH concept similarity improves within-patient ranking of TREC-CT trials by about 1 AUC point and 1 AP point. The gain depends on the patient's own MeSH set and replicates on new models and largely new patients. It does **not** show that the MeSH *hierarchy* adds value over exact descriptor matching.

## Co-primary (trained text models; Δ = fused − text, two-level bootstrap B = 2000)

| | 2022 confirmation (19 retrained models, 50 patients) | 2021 replication (5-fold CV, 15 models, 75 patients) |
|---|---|---|
| H1 within-patient pooled AUC | +0.0081 [+0.0038, +0.0135], p = 0.001 | +0.0120 [+0.0067, +0.0181], p = 0.001 |
| H2 AP (grade 2) | +0.0117 [+0.0047, +0.0200], p = 0.001 | +0.0125 [+0.0053, +0.0206], p = 0.001 |

All four are Holm-rejected with positive point estimates (p = 0.001 is the bootstrap floor). Pooled across cohorts (descriptive): AUC +0.0104 [+0.0069, +0.0147], AP +0.0122 [+0.0069, +0.0179].

Zero-shot MPNet (key secondary; it gets no final label): 2022 AUC +0.0119 and AP +0.0111, both positive. 2021 AUC +0.0035 [+0.0016, +0.0057] is positive. 2021 AP +0.0021 [−0.0007, +0.0050] is not significant (p = 0.14). Fusion helps the strongest text model only modestly. Most of the confirmatory effect is on top of a trained text model that is 0.07–0.13 nDCG@10 below zero-shot.

## Is the gain from patient-specific MeSH information? Yes.

The shuffled-topic control (C2) **passes** in both cohorts, for trained and zero-shot models. Giving each patient another patient's MeSH set (a group-aware derangement, so no own or paraphrase-partner set) yields no gain: trained pooled −0.0007 (2022) and −0.0028 (2021). For trained models it also *lowers* AP (−0.0068, −0.0064). Real minus shuffled is positive in both cohorts: trained pooled +0.0148 and AP +0.0189 in 2021, both p = 0.001.

## Does the ontology's structure matter? Not detectably.

- **C1, exact-descriptor φ alone** gives about the same gain as hierarchy: trained pooled +0.0096 (2022) and +0.0142 (2021), against +0.0081 and +0.0120 for hierarchy.
- **C3(i), hierarchy − exact, each with its own selected w (primary form):** trained pooled −0.0014 [−0.0083, +0.0045] in 2022 and −0.0022 [−0.0056, +0.0020] in 2021. AP is +0.0013 and −0.0033, all not significant.
- **C3(ii), both at w = 0.2:** trained pooled +0.0052 [+0.0024, +0.0084] in 2022, which reproduces the exploratory +0.005, but +0.0004 [−0.0010, +0.0021] in 2021, so it does not replicate.
- The one descriptive exception is zero-shot 2022 AP, where exact matching hurts (−0.0195) and hierarchy helps (C3(i) +0.0306). It does not recur in 2021.

C3 was preregistered as suggestive whatever the outcome. The supportable statement is "MeSH concept annotations help", not "the MeSH hierarchy helps".

## Where the gain shows up

- **Topical separation:** S3 (ineligible vs not-relevant, grade 1 vs 0), trained, is +0.0089 (2022) and +0.0117 (2021), both p = 0.001.
- **Top of the ranking (uncorrected):** S1 nDCG@10, trained, is +0.0160 [+0.0026, +0.0317] in 2022 and +0.0101 [−0.0093, +0.0280] in 2021 (not significant). Zero-shot is −0.0076 and −0.0049 (not significant). S2 P@10 is not significant anywhere. The gain is spread over the judged pool and does not reliably improve the top 10.
- **Eligibility (S4, eligible vs ineligible, predicted null, ±0.01 equivalence on 90% CI):** trained 2022 is *equivalent* (+0.0014). Trained 2021 is *inconclusive* (+0.0072, 90% CI [+0.0027, +0.0120]). Zero-shot is inconclusive in 2022 and equivalent in 2021. No eligibility claim is made.

## Robustness and prior exposure

- **Sensitivities:** within-patient z, excluding the topics without condition descriptors, and fraction-stratified checkpoint resampling all leave H1/H2 positive with similar size (trained pooled +0.0081 to +0.0123).
- **Exposure (2021, trained):** `unexposed_closed` (preregistered, 52 patients) gives pooled +0.0119 [+0.0057, +0.0191] and AP +0.0115 [+0.0030, +0.0216]. The A0 subset that also excludes the dev-smoke patients (39, descriptive) gives pooled +0.0148 and AP +0.0140. `unexposed60` gives +0.0120 and +0.0131. The replication is not driven by previously exposed patients or their paraphrases.
- **Weight selection:** validation chose w = 0 for 8 of 19 cohort-2022 models and 6 of 15 CV models, which forces Δ = 0 for those models. The averages include them, as preregistered.

## Limits (from protocol §8, unchanged)

- **Synthetic patients:** all 125 are TREC vignettes, and there is no real cohort.
- **Possible pooling bias:** judged pools come from participant systems, some of which may have used MeSH or condition matching. Both cohorts share this.
- **Cohort 2022 confirms rather than independently tests:** its 50 patients and validation file were already analysed. Under A1 every 2022 model is new. The 2021 CV is the replication with new models and mostly new patients.
- **Topical relevance only:** fusion is an inference-time scoring rule. Nothing here supports a claim about training with the ontology, or about eligibility.

## Run record

- **A1:** all 19 cohort-2022 checkpoints were retrained on the one host. The 15 published checkpoints were used only by gate 2.
- **A2:** gate 2 attempt 1 failed on float32 noise only (tier medians ≤ 2e-6, one per-patient AP 2.4e-4). The tolerance was revised before any training, and attempt 2 passed: `selected_weight` exact for all 15, zero-shot 0.7952, exploratory +0.0126.
- **A3:** the first training attempt crashed at start-up because the MPNet snapshot was incomplete. The attempt was archived and the ledger restarted. All 34 runs then passed gate 3.
