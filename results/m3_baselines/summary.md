# M3 stronger text baselines: summary

**POST HOC: reviewer-requested baseline comparison, not preregistered; descriptive, uncorrected.** None of these runs is part of the preregistered confirmatory analysis. Every test set was evaluated once per baseline × cohort, after validation-only weight selection.

Δ = fused − text-only on the same baseline (95% bootstrap CI, query-level resampling, B = 2000, the paper's seeds). Text − MPNet = baseline text-only level minus MPNet zero-shot text-only level (paired, same draws). Δ − Δ(MPNet) = fusion gain over the baseline minus fusion gain over MPNet zero-shot. w = validation-selected fusion weight (primary arm; trials: MeSH hierarchy φ, one w per fold for 2021; proteins: AZ-X, one w per fold for the protein-disjoint cohort, HuRI uses the published-split validation w).
## Answer: does the fusion gain survive, shrink or vanish over a stronger baseline?

The gain does not vanish anywhere it existed with MPNet: over every new baseline, Δ pooled AUC has a 95% CI above zero in both TREC-CT cohorts and both STRING protein cohorts. Only one baseline ranks better than zero-shot MPNet, MedCPT on proteins (text pooled AUC +0.012 [+0.0004, +0.026] on the published split and +0.006 [+0.0003, +0.012] on the protein-disjoint split; both margins are small, and the published-split level 0.842 is 0.001 above the trained head's printed 3-dp level 0.841, a descriptive comparison only because per-model trained arrays are not stored). Over MedCPT the GO gain survives on the published split (Δ pooled +0.030 [+0.021, +0.039], same size as over MPNet) and shrinks slightly on the protein-disjoint split (Δ pooled +0.019 [+0.016, +0.023] against +0.022 over MPNet; difference −0.003 [−0.006, −0.00001]), while Δ AP survives on both. On TREC-CT none of BM25, MedCPT or S-PubMedBert beats zero-shot MPNet inside the judged pools (pooled AUC 0.62–0.74 against 0.795 and 0.772), and the MeSH gain over each of them is larger than over MPNet (e.g. MedCPT 2022 Δ pooled +0.041 [+0.027, +0.056]), so the trials results cannot show survival over a stronger baseline. On HuRI, whose labels do not come from the literature, no baseline is stronger than MPNet, and the GO gain over each is: vanishes on pooled AUC over BM25, MedCPT and S-PubMedBert and on AP over BM25 and S-PubMedBert; inconclusive over ESM-2 150M (Δ pooled +0.006 [−0.001, +0.013], 90% CI [+0.0002, +0.012], above zero but crossing the +0.01 bound; Δ nDCG@10 +0.010 [+0.001, +0.019]) and for MedCPT AP (Δ −0.005 [−0.012, +0.002]); and harms hard AUC over protein-view BM25 (Δ −0.017 [−0.028, −0.006]).


## All baselines × cohorts (pooled AUC, AP, nDCG@10)

| baseline | cohort | pooled text | pooled fused | Δ pooled [95% CI] | excl. 0 | AP text | AP fused | Δ AP [95% CI] | excl. 0 | nDCG@10 text | nDCG@10 fused | Δ nDCG@10 [95% CI] | excl. 0 | w | text − MPNet pooled [95% CI] | Δ − Δ(MPNet) pooled [95% CI] | reading rule | strength tier |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MPNet zero-shot (existing) | TREC-CT 2022 | 0.795 | 0.807 | +0.012 [+0.006, +0.019] | yes | 0.365 | 0.377 | +0.011 [+0.002, +0.020] | yes | 0.551 | 0.543 | -0.008 [-0.034, +0.018] | no | 0.2 | — | — | — | reference |
| BM25 | TREC-CT 2022 | 0.625 | 0.707 | +0.082 [+0.059, +0.108] | yes | 0.210 | 0.258 | +0.047 [+0.024, +0.073] | yes | 0.347 | 0.376 | +0.029 [-0.025, +0.082] | no | 0.4 | -0.170 [-0.206, -0.136] | +0.070 [+0.050, +0.093] | pooled survives, ap survives | not stronger |
| MedCPT | TREC-CT 2022 | 0.737 | 0.778 | +0.041 [+0.027, +0.056] | yes | 0.277 | 0.312 | +0.034 [+0.014, +0.058] | yes | 0.412 | 0.426 | +0.014 [-0.034, +0.066] | no | 0.4 | -0.058 [-0.087, -0.031] | +0.029 [+0.019, +0.041] | pooled survives, ap survives | not stronger |
| S-PubMedBert | TREC-CT 2022 | 0.734 | 0.767 | +0.032 [+0.019, +0.047] | yes | 0.283 | 0.306 | +0.023 [-0.002, +0.047] | no | 0.444 | 0.428 | -0.016 [-0.078, +0.043] | no | 0.4 | -0.061 [-0.082, -0.040] | +0.021 [+0.010, +0.031] | pooled survives, ap inconclusive | not stronger |
| MPNet zero-shot (existing) | TREC-CT 2021 (5-fold CV) | 0.772 | 0.776 | +0.004 [+0.002, +0.006] | yes | 0.382 | 0.384 | +0.002 [-0.001, +0.005] | no | 0.583 | 0.578 | -0.005 [-0.014, +0.004] | no | 0.0/0.0/0.0/0.1/0.2 | — | — | — | reference |
| BM25 | TREC-CT 2021 (5-fold CV) | 0.616 | 0.693 | +0.076 [+0.060, +0.092] | yes | 0.232 | 0.287 | +0.055 [+0.040, +0.072] | yes | 0.343 | 0.429 | +0.086 [+0.050, +0.123] | yes | 0.2/0.5/0.5/0.5/0.4 | -0.156 [-0.181, -0.132] | +0.073 [+0.057, +0.088] | pooled survives, ap survives | not stronger |
| MedCPT | TREC-CT 2021 (5-fold CV) | 0.711 | 0.745 | +0.034 [+0.023, +0.046] | yes | 0.287 | 0.324 | +0.037 [+0.023, +0.054] | yes | 0.406 | 0.443 | +0.037 [+0.005, +0.071] | yes | 0.1/0.5/0.3/0.5/0.4 | -0.061 [-0.081, -0.044] | +0.031 [+0.020, +0.042] | pooled survives, ap survives | not stronger |
| S-PubMedBert | TREC-CT 2021 (5-fold CV) | 0.718 | 0.749 | +0.031 [+0.022, +0.040] | yes | 0.307 | 0.334 | +0.027 [+0.015, +0.040] | yes | 0.491 | 0.505 | +0.014 [-0.021, +0.053] | no | 0.5/0.4/0.2/0.2/0.3 | -0.054 [-0.071, -0.039] | +0.027 [+0.018, +0.036] | pooled survives, ap survives | not stronger |
| MPNet zero-shot (existing) | Proteins, published split | 0.830 | 0.859 | +0.030 [+0.021, +0.038] | yes | 0.646 | 0.693 | +0.048 [+0.032, +0.064] | yes | 0.768 | 0.783 | +0.015 [+0.011, +0.018] | yes | 0.4 | — | — | — | reference |
| BM25 | Proteins, published split | 0.825 | 0.864 | +0.039 [+0.028, +0.050] | yes | 0.640 | 0.698 | +0.058 [+0.038, +0.076] | yes | 0.744 | 0.763 | +0.019 [+0.015, +0.024] | yes | 0.5 | -0.004 [-0.018, +0.010] | +0.009 [+0.002, +0.018] | pooled survives, ap survives, hard survives | not stronger |
| MedCPT | Proteins, published split | 0.842 | 0.872 | +0.030 [+0.021, +0.039] | yes | 0.657 | 0.698 | +0.041 [+0.023, +0.060] | yes | 0.770 | 0.783 | +0.013 [+0.009, +0.018] | yes | 0.5 | +0.012 [+0.000, +0.026] | +0.000 [-0.006, +0.008] | pooled survives, ap survives, hard survives | stronger than every existing text model |
| S-PubMedBert | Proteins, published split | 0.827 | 0.861 | +0.035 [+0.026, +0.044] | yes | 0.635 | 0.688 | +0.053 [+0.036, +0.070] | yes | 0.773 | 0.788 | +0.014 [+0.011, +0.018] | yes | 0.4 | -0.003 [-0.015, +0.009] | +0.005 [-0.001, +0.012] | pooled survives, ap survives, hard survives | not stronger |
| ESM-2 150M | Proteins, published split | 0.632 | 0.798 | +0.166 [+0.147, +0.186] | yes | 0.389 | 0.620 | +0.231 [+0.204, +0.257] | yes | 0.645 | 0.722 | +0.077 [+0.070, +0.085] | yes | 0.9 | -0.198 [-0.222, -0.174] | +0.137 [+0.118, +0.156] | pooled survives, ap survives, hard survives | not stronger |
| MPNet zero-shot (existing) | Proteins, protein-disjoint | 0.849 | 0.871 | +0.022 [+0.018, +0.026] | yes | 0.672 | 0.708 | +0.035 [+0.027, +0.044] | yes | 0.778 | 0.791 | +0.014 [+0.012, +0.016] | yes | 0.4/0.5/0.5/0.5/0.4 | — | — | — | reference |
| BM25 | Proteins, protein-disjoint | 0.832 | 0.857 | +0.026 [+0.021, +0.030] | yes | 0.666 | 0.701 | +0.035 [+0.026, +0.043] | yes | 0.757 | 0.773 | +0.016 [+0.014, +0.018] | yes | 0.5/0.5/0.5/0.5/0.6 | -0.017 [-0.024, -0.011] | +0.004 [+0.000, +0.007] | pooled survives, ap survives, hard survives | not stronger |
| MedCPT | Proteins, protein-disjoint | 0.855 | 0.874 | +0.019 [+0.016, +0.023] | yes | 0.678 | 0.716 | +0.037 [+0.029, +0.046] | yes | 0.776 | 0.790 | +0.013 [+0.011, +0.015] | yes | 0.4/0.4/0.5/0.4/0.4 | +0.006 [+0.000, +0.012] | -0.003 [-0.006, -0.000] | pooled shrinks, ap survives, hard survives | stronger than MPNet zero-shot only |
| S-PubMedBert | Proteins, protein-disjoint | 0.839 | 0.863 | +0.024 [+0.020, +0.028] | yes | 0.664 | 0.701 | +0.036 [+0.027, +0.045] | yes | 0.782 | 0.794 | +0.012 [+0.010, +0.014] | yes | 0.4/0.4/0.5/0.5/0.5 | -0.010 [-0.016, -0.004] | +0.002 [-0.001, +0.005] | pooled survives, ap survives, hard survives | not stronger |
| ESM-2 150M | Proteins, protein-disjoint | 0.628 | 0.776 | +0.148 [+0.138, +0.158] | yes | 0.393 | 0.615 | +0.222 [+0.208, +0.237] | yes | 0.643 | 0.714 | +0.070 [+0.066, +0.075] | yes | 0.8/0.8/0.8/1.0/0.9 | -0.221 [-0.233, -0.208] | +0.126 [+0.116, +0.136] | pooled survives, ap survives, hard survives | not stronger |
| MPNet zero-shot (existing) | Proteins, HuRI | 0.580 | 0.580 | -0.001 [-0.004, +0.003] | no | 0.338 | 0.337 | -0.001 [-0.008, +0.006] | no | 0.448 | 0.447 | -0.001 [-0.006, +0.004] | no | 0.4 | — | — | — | reference |
| BM25 | Proteins, HuRI | 0.564 | 0.562 | -0.001 [-0.005, +0.002] | no | 0.326 | 0.324 | -0.002 [-0.008, +0.005] | no | 0.419 | 0.420 | +0.002 [-0.004, +0.007] | no | 0.5 | -0.017 [-0.034, +0.002] | -0.001 [-0.003, +0.002] | pooled vanishes, ap vanishes, hard harms | not stronger |
| MedCPT | Proteins, HuRI | 0.589 | 0.587 | -0.003 [-0.006, +0.001] | no | 0.349 | 0.345 | -0.005 [-0.012, +0.002] | no | 0.458 | 0.456 | -0.002 [-0.008, +0.004] | no | 0.5 | +0.009 [-0.005, +0.023] | -0.002 [-0.005, +0.001] | pooled vanishes, ap inconclusive, hard inconclusive | not stronger |
| S-PubMedBert | Proteins, HuRI | 0.584 | 0.584 | -0.000 [-0.003, +0.003] | no | 0.343 | 0.340 | -0.003 [-0.011, +0.004] | no | 0.457 | 0.455 | -0.002 [-0.007, +0.004] | no | 0.4 | +0.004 [-0.012, +0.019] | +0.000 [-0.002, +0.003] | pooled vanishes, ap vanishes, hard inconclusive | not stronger |
| ESM-2 150M | Proteins, HuRI | 0.561 | 0.566 | +0.006 [-0.001, +0.013] | no | 0.326 | 0.329 | +0.002 [-0.007, +0.013] | no | 0.422 | 0.431 | +0.010 [+0.001, +0.019] | yes | 0.9 | -0.020 [-0.042, +0.004] | +0.006 [+0.001, +0.012] | pooled inconclusive, ap inconclusive, hard inconclusive | not stronger |

MPNet zero-shot rows are recomputed through the same pipeline and match the stored confirmatory results exactly (max |diff| 0 over every compared value; see `sanity/report.md`). Their sources: 
- TREC-CT 2022: trials `analysis.json` cohorts/2022/zeroshot/primary; levels `trials_rank_extra.json` 2022/zeroshot
- TREC-CT 2021 (5-fold CV): trials `analysis.json` cohorts/2021/zeroshot/primary; levels `trials_rank_extra.json` 2021/zeroshot
- Proteins, published split: `results/go_ppi_fusion_confirm/analysis.json` cohorts/A/zeroshot/estimates/AZ-X
- Proteins, protein-disjoint: `results/go_ppi_fusion_confirm/analysis.json` cohorts/Bclean/zeroshot/estimates/AZ-X
- Proteins, HuRI: `results/go_ppi_fusion_confirm/analysis.json` cohorts/huri/zeroshot/estimates/AZ-X

## Further metrics (Δ fused − text [95% CI]; text-only level in parentheses)

### Trials

| baseline | cohort | hard AUC (2 vs 1) | weak-vs-none AUC (1 vs 0) | P@10 | MRR | Recall@10 |
|---|---|---|---|---|---|---|
| MPNet zero-shot (existing) | TREC-CT 2022 | +0.002 [-0.011, +0.014] (0.553) | +0.007 [-0.001, +0.015] (0.799) | -0.024 [-0.054, +0.006] (0.466) | +0.037 [-0.038, +0.114] (0.679) | -0.003 [-0.013, +0.008] (0.100) |
| BM25 | TREC-CT 2022 | +0.029 [+0.006, +0.053] (0.460) | +0.057 [+0.032, +0.082] (0.691) | +0.036 [-0.014, +0.084] (0.260) | -0.052 [-0.148, +0.038] (0.524) | +0.012 [-0.006, +0.033] (0.044) |
| MedCPT | TREC-CT 2022 | +0.014 [-0.009, +0.037] (0.496) | +0.026 [+0.009, +0.045] (0.779) | +0.012 [-0.030, +0.056] (0.344) | +0.033 [-0.071, +0.140] (0.516) | +0.013 [+0.002, +0.027] (0.058) |
| S-PubMedBert | TREC-CT 2022 | +0.006 [-0.015, +0.027] (0.516) | +0.023 [+0.008, +0.039] (0.766) | -0.006 [-0.068, +0.052] (0.372) | -0.056 [-0.169, +0.052] (0.567) | +0.000 [-0.021, +0.019] (0.070) |
| MPNet zero-shot (existing) | TREC-CT 2021 (5-fold CV) | +0.004 [+0.001, +0.007] (0.508) | +0.002 [+0.001, +0.003] (0.840) | -0.007 [-0.021, +0.009] (0.441) | -0.002 [-0.034, +0.028] (0.680) | +0.000 [-0.003, +0.004] (0.093) |
| BM25 | TREC-CT 2021 (5-fold CV) | +0.041 [+0.028, +0.055] (0.415) | +0.044 [+0.029, +0.061] (0.743) | +0.077 [+0.041, +0.113] (0.212) | +0.045 [-0.039, +0.130] (0.441) | +0.019 [+0.009, +0.032] (0.039) |
| MedCPT | TREC-CT 2021 (5-fold CV) | +0.023 [+0.013, +0.034] (0.455) | +0.017 [+0.006, +0.028] (0.800) | +0.033 [-0.000, +0.069] (0.277) | +0.037 [-0.038, +0.111] (0.445) | +0.016 [+0.002, +0.034] (0.054) |
| S-PubMedBert | TREC-CT 2021 (5-fold CV) | +0.025 [+0.016, +0.035] (0.465) | +0.013 [+0.005, +0.021] (0.808) | +0.028 [-0.004, +0.064] (0.353) | -0.015 [-0.081, +0.056] (0.591) | +0.008 [-0.001, +0.019] (0.067) |

### Proteins

| baseline | cohort | hard AUC (2 vs 1) | easy AUC (2 vs 0) | weak-vs-none AUC (1 vs 0) | MRR | P@10 |
|---|---|---|---|---|---|---|
| MPNet zero-shot (existing) | Proteins, published split | +0.035 [+0.024, +0.046] (0.775) | +0.023 [+0.016, +0.030] (0.877) | +0.005 [+0.003, +0.007] (0.701) | +0.043 [+0.026, +0.060] (0.692) | +0.002 [+0.001, +0.003] (0.075) |
| BM25 | Proteins, published split | +0.043 [+0.029, +0.056] (0.777) | +0.036 [+0.026, +0.046] (0.867) | +0.010 [+0.007, +0.012] (0.659) | +0.051 [+0.030, +0.070] (0.690) | +0.002 [+0.001, +0.003] (0.075) |
| MedCPT | Proteins, published split | +0.035 [+0.024, +0.048] (0.784) | +0.023 [+0.015, +0.030] (0.892) | +0.007 [+0.005, +0.009] (0.701) | +0.037 [+0.015, +0.058] (0.700) | +0.002 [+0.001, +0.002] (0.077) |
| S-PubMedBert | Proteins, published split | +0.044 [+0.033, +0.057] (0.760) | +0.026 [+0.018, +0.033] (0.884) | +0.004 [+0.002, +0.006] (0.715) | +0.047 [+0.029, +0.066] (0.687) | +0.002 [+0.001, +0.003] (0.076) |
| ESM-2 150M | Proteins, published split | +0.170 [+0.148, +0.194] (0.589) | +0.161 [+0.143, +0.180] (0.671) | +0.030 [+0.026, +0.034] (0.601) | +0.242 [+0.211, +0.272] (0.430) | +0.011 [+0.009, +0.013] (0.061) |
| MPNet zero-shot (existing) | Proteins, protein-disjoint | +0.025 [+0.020, +0.030] (0.800) | +0.018 [+0.015, +0.022] (0.896) | +0.008 [+0.007, +0.009] (0.708) | +0.034 [+0.025, +0.044] (0.715) | +0.002 [+0.001, +0.002] (0.082) |
| BM25 | Proteins, protein-disjoint | +0.028 [+0.022, +0.034] (0.786) | +0.024 [+0.020, +0.028] (0.873) | +0.011 [+0.010, +0.013] (0.671) | +0.033 [+0.024, +0.043] (0.709) | +0.002 [+0.002, +0.003] (0.079) |
| MedCPT | Proteins, protein-disjoint | +0.023 [+0.018, +0.029] (0.808) | +0.016 [+0.013, +0.020] (0.899) | +0.009 [+0.007, +0.010] (0.703) | +0.032 [+0.023, +0.042] (0.722) | +0.001 [+0.001, +0.001] (0.082) |
| S-PubMedBert | Proteins, protein-disjoint | +0.028 [+0.022, +0.034] (0.785) | +0.021 [+0.017, +0.025] (0.888) | +0.006 [+0.005, +0.008] (0.715) | +0.031 [+0.021, +0.041] (0.711) | +0.002 [+0.002, +0.003] (0.080) |
| ESM-2 150M | Proteins, protein-disjoint | +0.156 [+0.145, +0.168] (0.585) | +0.142 [+0.131, +0.152] (0.667) | +0.017 [+0.014, +0.021] (0.602) | +0.222 [+0.207, +0.238] (0.446) | +0.011 [+0.010, +0.012] (0.064) |
| MPNet zero-shot (existing) | Proteins, HuRI | -0.009 [-0.020, +0.002] (0.430) | +0.001 [-0.003, +0.005] (0.596) | +0.003 [-0.001, +0.008] (0.691) | -0.001 [-0.013, +0.011] (0.410) | -0.001 [-0.003, +0.001] (0.160) |
| BM25 | Proteins, HuRI | -0.017 [-0.028, -0.006] (0.483) | +0.001 [-0.003, +0.004] (0.574) | +0.010 [+0.004, +0.017] (0.631) | -0.002 [-0.015, +0.010] (0.398) | +0.000 [-0.001, +0.002] (0.150) |
| MedCPT | Proteins, HuRI | -0.006 [-0.017, +0.005] (0.444) | -0.002 [-0.006, +0.002] (0.605) | +0.003 [-0.002, +0.009] (0.688) | -0.008 [-0.021, +0.006] (0.428) | +0.000 [-0.002, +0.002] (0.162) |
| S-PubMedBert | Proteins, HuRI | -0.006 [-0.017, +0.005] (0.430) | +0.001 [-0.003, +0.004] (0.600) | +0.006 [+0.001, +0.011] (0.692) | -0.010 [-0.023, +0.003] (0.426) | +0.000 [-0.002, +0.002] (0.160) |
| ESM-2 150M | Proteins, HuRI | -0.013 [-0.028, +0.003] (0.462) | +0.008 [+0.002, +0.015] (0.570) | +0.024 [+0.015, +0.033] (0.614) | -0.003 [-0.019, +0.013] (0.412) | +0.002 [-0.000, +0.005] (0.155) |

### TREC-CT 2021: 52 closed-unexposed patients (descriptive)

| baseline | Δ pooled [95% CI] | Δ AP [95% CI] | Δ − Δ(MPNet) pooled [95% CI] |
|---|---|---|---|
| MPNet zero-shot (existing) | +0.005 [+0.002, +0.008] | +0.002 [-0.001, +0.006] | — |
| BM25 | +0.083 [+0.063, +0.103] | +0.052 [+0.036, +0.071] | +0.078 [+0.059, +0.099] |
| MedCPT | +0.040 [+0.026, +0.055] | +0.035 [+0.021, +0.050] | +0.035 [+0.022, +0.050] |
| S-PubMedBert | +0.032 [+0.021, +0.042] | +0.023 [+0.010, +0.037] | +0.027 [+0.017, +0.038] |

## Shuffled-ontology controls (Δ pooled AUC [95% CI])

| baseline | cohort | shuffled control | real − shuffled |
|---|---|---|---|
| BM25 | TREC-CT 2022 | +0.002 [-0.003, +0.007] | +0.080 [+0.057, +0.105] |
| BM25 | TREC-CT 2021 (5-fold CV) | -0.006 [-0.012, -0.000] | +0.082 [+0.065, +0.100] |
| BM25 | Proteins, published split | +0.000 [+0.000, +0.000] | +0.039 [+0.028, +0.050] |
| BM25 | Proteins, protein-disjoint | +0.000 [-0.000, +0.001] | +0.025 [+0.021, +0.030] |
| BM25 | Proteins, HuRI | +0.000 [+0.000, +0.000] | -0.001 [-0.005, +0.002] |
| MedCPT | TREC-CT 2022 | -0.012 [-0.022, -0.003] | +0.053 [+0.040, +0.068] |
| MedCPT | TREC-CT 2021 (5-fold CV) | -0.003 [-0.007, -0.001] | +0.037 [+0.027, +0.049] |
| MedCPT | Proteins, published split | +0.000 [+0.000, +0.000] | +0.030 [+0.021, +0.039] |
| MedCPT | Proteins, protein-disjoint | +0.000 [-0.000, +0.001] | +0.019 [+0.016, +0.023] |
| MedCPT | Proteins, HuRI | +0.000 [+0.000, +0.000] | -0.003 [-0.006, +0.001] |
| S-PubMedBert | TREC-CT 2022 | -0.001 [-0.004, +0.002] | +0.033 [+0.020, +0.047] |
| S-PubMedBert | TREC-CT 2021 (5-fold CV) | -0.000 [-0.001, +0.001] | +0.031 [+0.022, +0.040] |
| S-PubMedBert | Proteins, published split | +0.000 [+0.000, +0.000] | +0.035 [+0.026, +0.044] |
| S-PubMedBert | Proteins, protein-disjoint | +0.000 [-0.000, +0.000] | +0.024 [+0.020, +0.028] |
| S-PubMedBert | Proteins, HuRI | +0.000 [+0.000, +0.000] | -0.000 [-0.003, +0.003] |
| ESM-2 150M | Proteins, published split | +0.000 [+0.000, +0.000] | +0.166 [+0.147, +0.186] |
| ESM-2 150M | Proteins, protein-disjoint | +0.001 [-0.001, +0.002] | +0.147 [+0.137, +0.158] |
| ESM-2 150M | Proteins, HuRI | +0.000 [+0.000, +0.000] | +0.006 [-0.001, +0.013] |
