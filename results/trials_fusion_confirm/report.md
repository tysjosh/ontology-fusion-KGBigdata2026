# TREC-CT MeSH fusion confirmation: report

**Headline:** MeSH fusion improves within-patient ranking, replicated: H1: replicated; H2: replicated


Pins: `results/trials_fusion_confirm/pins_r2.json` sha256 `b66823783d3967ddf23451c9de673db44d24e3f8618ddea661aad9a8acb8f335`

## Prior-exposure disclosures (§9)

- §9 A0 (2022 C2 preview): before pins revision 1, the Mac dev smoke ran the full C1-C3 and C2-state path, with the group-aware derangement, on the 15 published cohort-2022 checkpoints and zero-shot (dev settings B=200). Under §9 A1 those 15 checkpoints are not in the confirmatory population (19 retrained runs), so the trained C2_2022 input was not previewed; the zero-shot 2022 controls (deterministic, descriptive only) were.
- §9 A0 (2021 exposure): the Mac dev smoke scored the fold-1 inner-validation file of outer fold 0 under fusion (zero-shot and a 2-epoch smoke model; validation nDCG@10 curves for hierarchy, exact and shuffled φ). This exposed 13 of the 52 closed-unexposed patients: 2021_7, 2021_9, 2021_12, 2021_14, 2021_29, 2021_31, 2021_32, 2021_35, 2021_43, 2021_46, 2021_47, 2021_54, 2021_67. The preregistered `unexposed_closed` (52) is unchanged; the descriptive `unexposed_closed_minus_dev_smoke` (39) excludes them.

## Final labels (trained)

- H1: replicated
- H2: replicated

## Co-primary and zero-shot (Δ fused − text, two-level bootstrap)

| hyp | cohort | Δ [95% CI] | companion interval | Holm | positive | harm |
|---|---|---|---|---|---|---|
| H1 | 2022 | +0.0081 [+0.0038, +0.0135] p=0.0010 n=50 | 97.5% [+0.0033, +0.0144] | rejected | True | False |
| H1 | 2021 | +0.0120 [+0.0067, +0.0181] p=0.0010 n=75 | 97.5% [+0.0060, +0.0190] | rejected | True | False |
| H2 | 2022 | +0.0117 [+0.0047, +0.0200] p=0.0010 n=50 | 95.0% [+0.0047, +0.0200] | rejected | True | False |
| H2 | 2021 | +0.0125 [+0.0053, +0.0206] p=0.0010 n=75 | 95.0% [+0.0053, +0.0206] | rejected | True | False |
| H1z | 2022 | +0.0119 [+0.0057, +0.0188] p=0.0020 n=50 | 97.5% [+0.0048, +0.0199] | rejected | True | False |
| H1z | 2021 | +0.0035 [+0.0016, +0.0057] p=0.0010 n=75 | 97.5% [+0.0014, +0.0062] | rejected | True | False |
| H2z | 2022 | +0.0111 [+0.0020, +0.0202] p=0.0160 n=50 | 95.0% [+0.0020, +0.0202] | rejected | True | False |
| H2z | 2021 | +0.0021 [-0.0007, +0.0050] p=0.1369 n=75 | 95.0% [-0.0007, +0.0050] | not rejected | False | False |

## Secondary S1-S4 (uncorrected 95% CIs; S4 90% CI vs ±0.01)

| metric | cohort | model | Δ [95% CI] | 90% CI | state |
|---|---|---|---|---|---|
| S1 nDCG@10 | 2022 | trained | +0.0160 [+0.0026, +0.0317] p=0.0180 n=50 | [+0.0047, +0.0282] |  |
| S1 nDCG@10 | 2022 | zeroshot | -0.0076 [-0.0338, +0.0178] p=0.5717 n=50 | [-0.0298, +0.0138] |  |
| S1 nDCG@10 | 2021 | trained | +0.0101 [-0.0093, +0.0280] p=0.2569 n=75 | [-0.0055, +0.0241] |  |
| S1 nDCG@10 | 2021 | zeroshot | -0.0049 [-0.0143, +0.0038] p=0.2889 n=75 | [-0.0127, +0.0026] |  |
| S2 P@10 | 2022 | trained | +0.0107 [-0.0023, +0.0244] p=0.1049 n=50 | [-0.0001, +0.0221] |  |
| S2 P@10 | 2022 | zeroshot | -0.0240 [-0.0540, +0.0060] p=0.1179 n=50 | [-0.0500, +0.0000] |  |
| S2 P@10 | 2021 | trained | +0.0129 [-0.0085, +0.0333] p=0.2249 n=75 | [-0.0044, +0.0302] |  |
| S2 P@10 | 2021 | zeroshot | -0.0067 [-0.0213, +0.0093] p=0.4248 n=75 | [-0.0187, +0.0067] |  |
| S3 AUC 1 vs 0 | 2022 | trained | +0.0089 [+0.0045, +0.0146] p=0.0010 n=50 | [+0.0051, +0.0133] |  |
| S3 AUC 1 vs 0 | 2022 | zeroshot | +0.0073 [-0.0009, +0.0147] p=0.0790 n=50 | [+0.0006, +0.0136] |  |
| S3 AUC 1 vs 0 | 2021 | trained | +0.0117 [+0.0061, +0.0184] p=0.0010 n=75 | [+0.0070, +0.0171] |  |
| S3 AUC 1 vs 0 | 2021 | zeroshot | +0.0018 [+0.0008, +0.0028] p=0.0010 n=75 | [+0.0009, +0.0026] |  |
| S4 hard AUC (2 vs 1) | 2022 | trained | +0.0014 [-0.0047, +0.0069] p=0.5797 n=50 | [-0.0032, +0.0061] | equivalent |
| S4 hard AUC (2 vs 1) | 2022 | zeroshot | +0.0023 [-0.0111, +0.0140] p=0.6727 n=50 | [-0.0087, +0.0122] | inconclusive |
| S4 hard AUC (2 vs 1) | 2021 | trained | +0.0072 [+0.0018, +0.0132] p=0.0150 n=75 | [+0.0027, +0.0120] | inconclusive |
| S4 hard AUC (2 vs 1) | 2021 | zeroshot | +0.0042 [+0.0015, +0.0074] p=0.0020 n=75 | [+0.0018, +0.0069] | equivalent |

## Controls C1-C3 (pooled AUC and AP)

| control | cohort | model | pooled Δ | AP Δ | C2 state |
|---|---|---|---|---|---|
| C1_exact | 2022 | trained | +0.0096 [+0.0020, +0.0184] p=0.0200 n=50 | +0.0103 [-0.0030, +0.0242] p=0.1239 n=50 |  |
| C1_exact | 2022 | zeroshot | +0.0086 [-0.0031, +0.0224] p=0.1489 n=50 | -0.0195 [-0.0376, -0.0029] p=0.0190 n=50 |  |
| C1_exact | 2021 | trained | +0.0142 [+0.0085, +0.0201] p=0.0010 n=75 | +0.0158 [+0.0073, +0.0253] p=0.0010 n=75 |  |
| C1_exact | 2021 | zeroshot | +0.0032 [+0.0014, +0.0054] p=0.0010 n=75 | +0.0030 [-0.0012, +0.0073] p=0.1519 n=75 |  |
| C2_shuffled | 2022 | trained | -0.0007 [-0.0034, +0.0022] p=0.5817 n=50 | -0.0068 [-0.0139, -0.0011] p=0.0130 n=50 | pass |
| C2_shuffled | 2022 | zeroshot | -0.0006 [-0.0028, +0.0017] p=0.6087 n=50 | -0.0039 [-0.0099, +0.0008] p=0.1179 n=50 | pass |
| C2_shuffled | 2021 | trained | -0.0028 [-0.0063, -0.0004] p=0.0200 n=75 | -0.0064 [-0.0135, -0.0012] p=0.0100 n=75 | pass |
| C2_shuffled | 2021 | zeroshot | -0.0000 [-0.0006, +0.0007] p=0.9315 n=75 | -0.0000 [-0.0006, +0.0007] p=0.8886 n=75 | pass |
| hier_minus_C2 | 2022 | trained | +0.0088 [+0.0040, +0.0139] p=0.0020 n=50 | +0.0185 [+0.0094, +0.0294] p=0.0010 n=50 |  |
| hier_minus_C2 | 2022 | zeroshot | +0.0125 [+0.0067, +0.0191] p=0.0010 n=50 | +0.0150 [+0.0055, +0.0241] p=0.0030 n=50 |  |
| hier_minus_C2 | 2021 | trained | +0.0148 [+0.0092, +0.0211] p=0.0010 n=75 | +0.0189 [+0.0090, +0.0313] p=0.0010 n=75 |  |
| hier_minus_C2 | 2021 | zeroshot | +0.0035 [+0.0015, +0.0059] p=0.0010 n=75 | +0.0022 [-0.0006, +0.0050] p=0.1169 n=75 |  |
| C3i_hier_minus_exact | 2022 | trained | -0.0014 [-0.0083, +0.0045] p=0.6887 n=50 | +0.0013 [-0.0100, +0.0119] p=0.7426 n=50 |  |
| C3i_hier_minus_exact | 2022 | zeroshot | +0.0033 [-0.0042, +0.0098] p=0.3538 n=50 | +0.0306 [+0.0164, +0.0470] p=0.0010 n=50 |  |
| C3i_hier_minus_exact | 2021 | trained | -0.0022 [-0.0056, +0.0020] p=0.2719 n=75 | -0.0033 [-0.0076, +0.0004] p=0.0860 n=75 |  |
| C3i_hier_minus_exact | 2021 | zeroshot | +0.0003 [-0.0003, +0.0009] p=0.3178 n=75 | -0.0009 [-0.0033, +0.0013] p=0.4428 n=75 |  |
| C3ii_hier_minus_exact_w02 | 2022 | trained | +0.0052 [+0.0024, +0.0084] p=0.0010 n=50 | +0.0050 [-0.0001, +0.0107] p=0.0550 n=50 |  |
| C3ii_hier_minus_exact_w02 | 2022 | zeroshot | +0.0031 [+0.0008, +0.0058] p=0.0060 n=50 | +0.0064 [+0.0012, +0.0123] p=0.0150 n=50 |  |
| C3ii_hier_minus_exact_w02 | 2021 | trained | +0.0004 [-0.0010, +0.0021] p=0.6357 n=75 | +0.0002 [-0.0026, +0.0032] p=0.9235 n=75 |  |
| C3ii_hier_minus_exact_w02 | 2021 | zeroshot | -0.0002 [-0.0013, +0.0010] p=0.7106 n=75 | -0.0026 [-0.0056, +0.0003] p=0.0760 n=75 |  |

C3 is labelled suggestive whatever the outcome. Zero-shot controls are descriptive.

## Sensitivities

- 2022 trained within-patient z: pooled +0.0089 [+0.0045, +0.0141] p=0.0010 n=50; AP +0.0121 [+0.0045, +0.0210] p=0.0020 n=50
- 2022 zeroshot within-patient z: pooled +0.0085 [+0.0050, +0.0122] p=0.0010 n=50; AP +0.0097 [+0.0025, +0.0169] p=0.0080 n=50
- 2022 exclude_no_condition_signal_trained: pooled +0.0086 [+0.0039, +0.0143] p=0.0010 n=45; AP +0.0124 [+0.0053, +0.0221] p=0.0010 n=45
- 2022 exclude_no_condition_signal_zeroshot: pooled +0.0129 [+0.0056, +0.0198] p=0.0010 n=45; AP +0.0114 [+0.0017, +0.0210] p=0.0300 n=45
- 2022 fraction_stratified_trained: pooled +0.0081 [+0.0039, +0.0139] p=0.0010 n=50; AP +0.0117 [+0.0050, +0.0206] p=0.0010 n=50
- 2021 trained within-patient z: pooled +0.0111 [+0.0045, +0.0184] p=0.0030 n=75; AP +0.0100 [+0.0008, +0.0195] p=0.0360 n=75
- 2021 zeroshot within-patient z: pooled +0.0033 [+0.0013, +0.0056] p=0.0010 n=75; AP +0.0016 [-0.0025, +0.0057] p=0.4088 n=75
- 2021 exclude_no_condition_signal_trained: pooled +0.0123 [+0.0071, +0.0183] p=0.0010 n=73; AP +0.0128 [+0.0058, +0.0209] p=0.0020 n=73
- 2021 exclude_no_condition_signal_zeroshot: pooled +0.0036 [+0.0017, +0.0060] p=0.0010 n=73; AP +0.0022 [-0.0008, +0.0050] p=0.1249 n=73
- 2021 unexposed_closed (trained, n=52): pooled +0.0119 [+0.0057, +0.0191] p=0.0010 n=52; AP +0.0115 [+0.0030, +0.0216] p=0.0110 n=52; Holm ['H1', 'H2']
- 2021 unexposed_closed (zeroshot, n=52): pooled +0.0045 [+0.0019, +0.0077] p=0.0010 n=52; AP +0.0025 [-0.0014, +0.0062] p=0.2059 n=52; Holm ['H1z', 'H2z']
- 2021 unexposed_closed_minus_dev_smoke (trained, n=39): pooled +0.0148 [+0.0066, +0.0256] p=0.0010 n=39; AP +0.0140 [+0.0028, +0.0270] p=0.0110 n=39
- 2021 unexposed_closed_minus_dev_smoke (zeroshot, n=39): pooled +0.0060 [+0.0026, +0.0100] p=0.0010 n=39; AP +0.0033 [-0.0021, +0.0084] p=0.2199 n=39
- 2021 unexposed60 (trained, n=60): pooled +0.0120 [+0.0064, +0.0196] p=0.0010 n=60; AP +0.0131 [+0.0055, +0.0224] p=0.0020 n=60
- 2021 unexposed60 (zeroshot, n=60): pooled +0.0042 [+0.0020, +0.0072] p=0.0010 n=60; AP +0.0024 [-0.0010, +0.0061] p=0.1599 n=60
- 2021 exposed15 (trained, n=15): pooled +0.0117 [-0.0002, +0.0233] p=0.0630 n=15; AP +0.0102 [-0.0045, +0.0226] p=0.1589 n=15
- 2021 exposed15 (zeroshot, n=15): pooled +0.0006 [+0.0000, +0.0015] p=0.0710 n=15; AP +0.0011 [-0.0001, +0.0032] p=0.2519 n=15
- 2021 partner8 (trained, n=8): pooled +0.0131 [+0.0042, +0.0246] p=0.0010 n=8; AP +0.0234 [+0.0101, +0.0396] p=0.0010 n=8
- 2021 partner8 (zeroshot, n=8): pooled +0.0023 [+0.0000, +0.0067] p=0.1929 n=8; AP +0.0020 [+0.0000, +0.0048] p=0.1929 n=8

## Pooled (descriptive)

- trained pooled: +0.0104 [+0.0069, +0.0147] (n=[50, 75])
- trained ap: +0.0122 [+0.0069, +0.0179] (n=[50, 75])
- zeroshot pooled: +0.0069 [+0.0041, +0.0098] (n=[50, 75])
- zeroshot ap: +0.0057 [+0.0018, +0.0098] (n=[50, 75])

## p / CI disagreements

- none

## Exclusions

- none
