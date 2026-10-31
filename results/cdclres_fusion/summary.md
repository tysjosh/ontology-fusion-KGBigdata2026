# CDCLRES: inference-time fusion over encoders trained with ontology-guided negatives

**POST HOC: complementarity of inference-time fusion with ontology-guided training negatives; not preregistered; descriptive, uncorrected**

Framing: complementarity: does inference-time ontology fusion still add on top of encoders trained with ontology-guided negatives? Not a placement comparison.

Gate: passed = True (primary G1 target 0.6134137194792973, reproduced 0.6134141617121842, |Δ| 4.42e-07; all gates {'G1': True, 'G2': True, 'G2b': True, 'G3a': True, 'G3b': True, 'G3c': True})

Prior test exposure: trials randwin and the validation-selected MeSH arm (10 checkpoints) had a stored global 2022 AUC; all 65 protein heads had a stored global published-split test AUC. Nothing was selected on test; every test set was evaluated once per arm and cohort.

## Trials (MeSH), TREC-CT 2022

- TREC-CT 2022 test (50 patients, 35,394 pairs); weights from the 15 2021 validation patients (3,108 pairs)
- Fusion: primary: hierarchy-aware MeSH φ, validation-file global z, w ∈ {0,…,0.5} by validation macro nDCG@10 (ties → smaller w)
- Bootstrap: two-level (models × patients), B = 2000; patient draws P of default_rng([31415, 2022]) after the paper's 19-model c*; model draws default_rng([31415, 2022, 9101]): C5 (5 seed positions, shared by every 5-seed population), then C30 (pooled MeSH arms)

### Primary 2x2 (seed-paired, shared model draws)

Random-window negatives: randwin, 5 seeds; ontology-guided negatives: disease_exact_not_relevant, 5 seeds.

| metric | text, random | Δ fusion, random | text, ontology | Δ fusion, ontology | I = Δ_O − Δ_R | L = text_O − text_R | label |
|---|---|---|---|---|---|---|---|
| pooled | 0.7822 [0.7522, 0.8126] | +0.0130 [+0.0049, +0.0223] | 0.7779 [0.7471, 0.8091] | +0.0154 [+0.0086, +0.0242] | +0.0025 [-0.0059, +0.0103] | -0.0044 [-0.0135, +0.0040] | adds; similar gain; text level: no detectable change |
| hard | 0.5768 [0.5452, 0.6088] | -0.0013 [-0.0121, +0.0075] | 0.5793 [0.5468, 0.6117] | -0.0018 [-0.0146, +0.0081] | -0.0005 [-0.0054, +0.0039] | +0.0026 [-0.0105, +0.0149] |  |
| g1g0 | 0.7581 [0.7245, 0.7879] | +0.0141 [+0.0055, +0.0240] | 0.7509 [0.7177, 0.7818] | +0.0174 [+0.0098, +0.0263] | +0.0034 [-0.0052, +0.0113] | -0.0072 [-0.0176, +0.0034] |  |
| ap | 0.3181 [0.2696, 0.3690] | +0.0177 [+0.0059, +0.0331] | 0.3107 [0.2611, 0.3621] | +0.0210 [+0.0100, +0.0332] | +0.0032 [-0.0088, +0.0155] | -0.0074 [-0.0191, +0.0034] | adds; change in gain not detected; text level: no detectable change |
| ndcg10 | 0.4719 [0.4054, 0.5378] | +0.0190 [-0.0055, +0.0451] | 0.4564 [0.3881, 0.5256] | +0.0286 [+0.0039, +0.0545] | +0.0096 [-0.0108, +0.0312] | -0.0156 [-0.0409, +0.0080] |  |
| p10 | 0.3884 [0.3256, 0.4548] | +0.0124 [-0.0136, +0.0396] | 0.3836 [0.3204, 0.4488] | +0.0208 [-0.0056, +0.0464] | +0.0084 [-0.0168, +0.0324] | -0.0048 [-0.0312, +0.0200] |  |
| rr | 0.6335 [0.5484, 0.7131] | +0.0186 [-0.0320, +0.0715] | 0.5967 [0.5139, 0.6796] | +0.0297 [-0.0213, +0.0775] | +0.0111 [-0.0448, +0.0608] | -0.0368 [-0.0956, +0.0195] |  |
| r10 | 0.0849 [0.0602, 0.1119] | +0.0020 [-0.0044, +0.0088] | 0.0823 [0.0606, 0.1082] | +0.0023 [-0.0063, +0.0104] | +0.0004 [-0.0079, +0.0076] | -0.0027 [-0.0105, +0.0051] |  |

Selected w: random [0.1, 0.3, 0.3, 0.0, 0.2]; ontology [0.2, 0.3, 0.1, 0.2, 0.2].
Shuffled-MeSH control Δ: pooled random +0.0003 [-0.0017, +0.0030], ontology -0.0026 [-0.0098, +0.0017]; ap random -0.0016 [-0.0058, +0.0015], ontology -0.0118 [-0.0344, +0.0005]

### Secondary: pooled MeSH arms (independent model draws, shared patient draws (replicate difference))

Random-window negatives: randwin, 5 seeds; ontology-guided negatives: all 6 MeSH-guided arms, 30 models.

| metric | text, random | Δ fusion, random | text, ontology | Δ fusion, ontology | I = Δ_O − Δ_R | L = text_O − text_R | label |
|---|---|---|---|---|---|---|---|
| pooled | 0.7822 [0.7522, 0.8126] | +0.0130 [+0.0049, +0.0223] | 0.7760 [0.7465, 0.8057] | +0.0140 [+0.0079, +0.0216] | +0.0010 [-0.0063, +0.0090] | -0.0062 [-0.0164, +0.0049] | adds; similar gain; text level: no detectable change |
| ap | 0.3181 [0.2696, 0.3690] | +0.0177 [+0.0059, +0.0331] | 0.3094 [0.2611, 0.3581] | +0.0178 [+0.0086, +0.0280] | +0.0001 [-0.0105, +0.0111] | -0.0087 [-0.0217, +0.0041] | adds; similar gain; text level: no detectable change |

### Per arm (descriptive)

| arm | rule | text pooled | Δ pooled | I pooled | text AP | Δ AP | I AP | w |
|---|---|---|---|---|---|---|---|---|
| randwin | random 34% window in both lower-grade pools (ineligible, not relevant) | 0.7822 [0.7522, 0.8126] | +0.0130 [+0.0049, +0.0223] | — | 0.3181 [0.2696, 0.3690] | +0.0177 [+0.0059, +0.0331] | — | [0.1, 0.3, 0.3, 0.0, 0.2] |
| disease_exact_both | both pools: MeSH-closest 34% window (exact disease-descriptor similarity) | 0.7746 [0.7453, 0.8045] | +0.0184 [+0.0096, +0.0295] | +0.0054 [+0.0006, +0.0118] | 0.3068 [0.2576, 0.3582] | +0.0234 [+0.0102, +0.0399] | +0.0057 [-0.0017, +0.0152] | [0.1, 0.4, 0.4, 0.2, 0.2] |
| disease_exact_ineligible | ineligible pool: MeSH-closest 34% window (exact disease-descriptor similarity); other pool random 34% window | 0.7797 [0.7493, 0.8102] | +0.0136 [+0.0043, +0.0263] | +0.0006 [-0.0043, +0.0062] | 0.3132 [0.2637, 0.3638] | +0.0162 [+0.0046, +0.0325] | -0.0015 [-0.0084, +0.0048] | [0.1, 0.4, 0.3, 0.0, 0.1] |
| disease_exact_not_relevant | not-relevant pool: MeSH-closest 34% window (exact disease-descriptor similarity); other pool random 34% window | 0.7779 [0.7471, 0.8091] | +0.0154 [+0.0086, +0.0242] | +0.0025 [-0.0059, +0.0103] | 0.3107 [0.2611, 0.3621] | +0.0210 [+0.0100, +0.0332] | +0.0032 [-0.0088, +0.0155] | [0.2, 0.3, 0.1, 0.2, 0.2] |
| disease_hierarchy_both | both pools: MeSH-closest 34% window (hierarchy disease-descriptor similarity) | 0.7744 [0.7429, 0.8059] | +0.0153 [+0.0079, +0.0257] | +0.0023 [-0.0078, +0.0157] | 0.3076 [0.2600, 0.3573] | +0.0201 [+0.0095, +0.0337] | +0.0023 [-0.0119, +0.0204] | [0.1, 0.4, 0.1, 0.3, 0.1] |
| disease_hierarchy_ineligible | ineligible pool: MeSH-closest 34% window (hierarchy disease-descriptor similarity); other pool random 34% window | 0.7732 [0.7423, 0.8054] | +0.0058 [+0.0000, +0.0140] | -0.0072 [-0.0157, -0.0006] | 0.3044 [0.2560, 0.3546] | +0.0073 [+0.0000, +0.0174] | -0.0104 [-0.0243, -0.0009] | [0.0, 0.1, 0.0, 0.0, 0.2] |
| disease_hierarchy_not_relevant | not-relevant pool: MeSH-closest 34% window (hierarchy disease-descriptor similarity); other pool random 34% window | 0.7761 [0.7445, 0.8083] | +0.0154 [+0.0082, +0.0255] | +0.0025 [-0.0053, +0.0109] | 0.3136 [0.2635, 0.3646] | +0.0189 [+0.0084, +0.0309] | +0.0012 [-0.0105, +0.0139] | [0.1, 0.3, 0.1, 0.2, 0.3] |

Reference (the paper's own 2022 InfoNCE f100 models (5 seeds), uniform random negatives over the whole pool; reference only): pooled text 0.7809 [0.7511, 0.8111], Δ +0.0099 [+0.0040, +0.0169]; ap text 0.3147 [0.2663, 0.3637], Δ +0.0138 [+0.0049, +0.0248]
G4 integrity: max |Δ| 7.67e-08; old seed-paired mean global-AUC difference -0.004934 recomputed -0.004934

## Proteins (GO)

- all protein cells use the GO-ordinal loss (InfoNCE + STRING-evidence ranking penalties, no GO term in the loss) and unmasked protein text
- GO arm selected on validation (secondary): go_P_ancestor
- G4 integrity (65 heads, published test global AUC): max |Δ| 2.43e-07

### Cohort: published

- published protein-disjoint split test (1,396 anchors, 22,341 pairs), unmasked protein text; weights from the published validation file (5,587 pairs)
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 1]) as the paper; model draws default_rng([31415, 1, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms); A-pub uses the paper's extra-model draws, then C3 for its f100 line

### Primary 2x2, published (independent model draws, shared anchor draws (replicate difference))

Random-window negatives: randwin, 5 seeds; ontology-guided negatives: 12 GO-guided arms pooled, 60 models.

| metric | text, random | Δ fusion, random | text, ontology | Δ fusion, ontology | I = Δ_O − Δ_R | L = text_O − text_R | label |
|---|---|---|---|---|---|---|---|
| pooled | 0.8513 [0.8362, 0.8657] | +0.0247 [+0.0176, +0.0321] | 0.8474 [0.8336, 0.8610] | +0.0288 [+0.0219, +0.0362] | +0.0042 [+0.0012, +0.0073] | -0.0039 [-0.0104, +0.0023] | adds; larger gain; text level: no detectable change |
| hard | 0.8015 [0.7843, 0.8190] | +0.0256 [+0.0161, +0.0348] | 0.8018 [0.7852, 0.8175] | +0.0302 [+0.0212, +0.0392] | +0.0046 [+0.0009, +0.0085] | +0.0002 [-0.0077, +0.0075] | adds; larger gain; text level: no detectable change |
| easy | 0.8932 [0.8788, 0.9067] | +0.0239 [+0.0173, +0.0308] | 0.8850 [0.8720, 0.8972] | +0.0280 [+0.0218, +0.0349] | +0.0041 [-0.0000, +0.0076] | -0.0082 [-0.0152, -0.0012] |  |
| g1g0 | 0.6824 [0.6706, 0.6942] | +0.0077 [+0.0059, +0.0097] | 0.6549 [0.6466, 0.6629] | +0.0112 [+0.0093, +0.0133] | +0.0035 [+0.0024, +0.0047] | -0.0275 [-0.0369, -0.0187] |  |
| ap | 0.6695 [0.6469, 0.6919] | +0.0400 [+0.0262, +0.0530] | 0.6667 [0.6455, 0.6875] | +0.0445 [+0.0305, +0.0582] | +0.0045 [-0.0021, +0.0112] | -0.0028 [-0.0131, +0.0063] | adds; change in gain not detected; text level: no detectable change |
| rr | 0.7146 [0.6906, 0.7383] | +0.0348 [+0.0201, +0.0489] | 0.7129 [0.6891, 0.7349] | +0.0380 [+0.0235, +0.0530] | +0.0032 [-0.0043, +0.0108] | -0.0017 [-0.0127, +0.0083] |  |
| ndcg10 | 0.7613 [0.7521, 0.7701] | +0.0148 [+0.0115, +0.0181] | 0.7447 [0.7367, 0.7525] | +0.0188 [+0.0154, +0.0222] | +0.0040 [+0.0023, +0.0056] | -0.0166 [-0.0216, -0.0115] |  |
| p10 | 0.0766 [0.0718, 0.0815] | +0.0016 [+0.0010, +0.0023] | 0.0763 [0.0713, 0.0810] | +0.0018 [+0.0013, +0.0024] | +0.0002 [-0.0002, +0.0006] | -0.0004 [-0.0011, +0.0004] |  |

Selected AZ-X w: random [0.3, 0.3, 0.4, 0.3, 0.4]; ontology share w = 0: 0.00 of 60.
Shuffled-GO control Δ (AZ-S): pooled random +0.0000 [+0.0000, +0.0000], ontology +0.0000 [+0.0000, +0.0000]; ap random +0.0000 [+0.0000, +0.0000], ontology +0.0000 [+0.0000, +0.0000]; hard random +0.0000 [+0.0000, +0.0000], ontology +0.0000 [+0.0000, +0.0000]

### Secondary: validation-selected GO arm, published (seed-paired, shared model draws)

Random-window negatives: randwin, 5 seeds; ontology-guided negatives: go_P_ancestor, 5 seeds.

| metric | text, random | Δ fusion, random | text, ontology | Δ fusion, ontology | I = Δ_O − Δ_R | L = text_O − text_R | label |
|---|---|---|---|---|---|---|---|
| pooled | 0.8513 [0.8362, 0.8657] | +0.0247 [+0.0176, +0.0321] | 0.8470 [0.8317, 0.8617] | +0.0281 [+0.0210, +0.0358] | +0.0034 [-0.0001, +0.0068] | -0.0042 [-0.0101, +0.0020] | adds; similar gain; text level: no detectable change |
| ap | 0.6695 [0.6469, 0.6919] | +0.0400 [+0.0262, +0.0530] | 0.6676 [0.6440, 0.6910] | +0.0449 [+0.0306, +0.0594] | +0.0049 [-0.0039, +0.0132] | -0.0020 [-0.0112, +0.0070] | adds; change in gain not detected; text level: no detectable change |
| hard | 0.8015 [0.7843, 0.8190] | +0.0256 [+0.0161, +0.0348] | 0.8005 [0.7818, 0.8184] | +0.0294 [+0.0195, +0.0390] | +0.0038 [-0.0009, +0.0086] | -0.0011 [-0.0099, +0.0078] | adds; similar gain; text level: no detectable change |

#### Per arm, published (descriptive)

| arm | rule | unannotated share | text pooled | Δ pooled | I pooled | text hard | Δ hard | I hard |
|---|---|---|---|---|---|---|---|---|
| randwin | random 34% window in both pools | — | 0.8513 [0.8362, 0.8657] | +0.0247 [+0.0176, +0.0321] | — | 0.8015 [0.7843, 0.8190] | +0.0256 [+0.0161, +0.0348] | — |
| go_P_exact | both pools: GO-closest 34% window (biological process, exact); anchors without an annotation in the branch draw from the full pool at random | 0.000 | 0.8469 [0.8324, 0.8610] | +0.0315 [+0.0237, +0.0395] | +0.0069 [+0.0026, +0.0112] | 0.8004 [0.7824, 0.8180] | +0.0332 [+0.0229, +0.0435] | +0.0076 [+0.0020, +0.0134] |
| go_P_ancestor | both pools: GO-closest 34% window (biological process, ancestor); anchors without an annotation in the branch draw from the full pool at random | 0.000 | 0.8470 [0.8317, 0.8617] | +0.0281 [+0.0210, +0.0358] | +0.0034 [-0.0001, +0.0068] | 0.8005 [0.7818, 0.8184] | +0.0294 [+0.0195, +0.0390] | +0.0038 [-0.0009, +0.0086] |
| go_P_simgic | both pools: GO-closest 34% window (biological process, simgic); anchors without an annotation in the branch draw from the full pool at random | 0.000 | 0.8454 [0.8296, 0.8612] | +0.0292 [+0.0217, +0.0377] | +0.0046 [+0.0010, +0.0080] | 0.7997 [0.7815, 0.8183] | +0.0314 [+0.0214, +0.0418] | +0.0058 [+0.0004, +0.0110] |
| go_F_exact | both pools: GO-closest 34% window (molecular function, exact); anchors without an annotation in the branch draw from the full pool at random | 0.107 | 0.8529 [0.8381, 0.8670] | +0.0278 [+0.0200, +0.0357] | +0.0031 [-0.0008, +0.0070] | 0.8104 [0.7933, 0.8273] | +0.0284 [+0.0186, +0.0383] | +0.0028 [-0.0023, +0.0080] |
| go_F_ancestor | both pools: GO-closest 34% window (molecular function, ancestor); anchors without an annotation in the branch draw from the full pool at random | 0.107 | 0.8496 [0.8351, 0.8636] | +0.0274 [+0.0201, +0.0352] | +0.0027 [-0.0008, +0.0062] | 0.8020 [0.7844, 0.8193] | +0.0281 [+0.0183, +0.0379] | +0.0025 [-0.0016, +0.0069] |
| go_F_simgic | both pools: GO-closest 34% window (molecular function, simgic); anchors without an annotation in the branch draw from the full pool at random | 0.107 | 0.8527 [0.8383, 0.8668] | +0.0257 [+0.0186, +0.0331] | +0.0010 [-0.0024, +0.0043] | 0.8061 [0.7881, 0.8240] | +0.0274 [+0.0182, +0.0370] | +0.0018 [-0.0021, +0.0057] |
| go_C_exact | both pools: GO-closest 34% window (cellular component, exact); anchors without an annotation in the branch draw from the full pool at random | 0.005 | 0.8449 [0.8303, 0.8592] | +0.0284 [+0.0206, +0.0364] | +0.0037 [+0.0007, +0.0068] | 0.8003 [0.7825, 0.8174] | +0.0291 [+0.0191, +0.0391] | +0.0035 [-0.0016, +0.0083] |
| go_C_ancestor | both pools: GO-closest 34% window (cellular component, ancestor); anchors without an annotation in the branch draw from the full pool at random | 0.005 | 0.8458 [0.8312, 0.8603] | +0.0300 [+0.0224, +0.0383] | +0.0053 [+0.0022, +0.0087] | 0.7983 [0.7801, 0.8150] | +0.0329 [+0.0226, +0.0439] | +0.0073 [+0.0017, +0.0125] |
| go_C_simgic | both pools: GO-closest 34% window (cellular component, simgic); anchors without an annotation in the branch draw from the full pool at random | 0.005 | 0.8462 [0.8318, 0.8608] | +0.0297 [+0.0220, +0.0375] | +0.0050 [+0.0008, +0.0095] | 0.8011 [0.7836, 0.8180] | +0.0300 [+0.0201, +0.0395] | +0.0044 [-0.0008, +0.0097] |
| go_A_exact | both pools: GO-closest 34% window (all three branches, exact); anchors without an annotation in the branch draw from the full pool at random | 0.000 | 0.8450 [0.8295, 0.8596] | +0.0293 [+0.0221, +0.0375] | +0.0047 [+0.0014, +0.0080] | 0.8004 [0.7821, 0.8183] | +0.0304 [+0.0207, +0.0408] | +0.0048 [+0.0001, +0.0098] |
| go_A_ancestor | both pools: GO-closest 34% window (all three branches, ancestor); anchors without an annotation in the branch draw from the full pool at random | 0.000 | 0.8470 [0.8324, 0.8611] | +0.0287 [+0.0212, +0.0371] | +0.0041 [+0.0006, +0.0074] | 0.8029 [0.7852, 0.8201] | +0.0299 [+0.0206, +0.0401] | +0.0043 [-0.0006, +0.0088] |
| go_A_simgic | both pools: GO-closest 34% window (all three branches, simgic); anchors without an annotation in the branch draw from the full pool at random | 0.000 | 0.8455 [0.8297, 0.8605] | +0.0303 [+0.0224, +0.0383] | +0.0056 [+0.0022, +0.0093] | 0.7996 [0.7812, 0.8179] | +0.0319 [+0.0216, +0.0423] | +0.0063 [+0.0013, +0.0113] |

Reference (15 published unmasked InfoNCE heads, five training fractions; summary only): pooled text 0.8463 [0.8313, 0.8612], Δ +0.0271 [+0.0200, +0.0344]; ap text 0.6641 [0.6413, 0.6859], Δ +0.0390 [+0.0241, +0.0533]; hard text 0.7969 [0.7796, 0.8137], Δ +0.0287 [+0.0190, +0.0384]
Reference f100 only (f100_s42, f100_s13, f100_s21): pooled text 0.8597 [0.8449, 0.8738], Δ +0.0238 [+0.0161, +0.0317]; ap text 0.6823 [0.6588, 0.7056], Δ +0.0310 [+0.0150, +0.0474]; hard text 0.8128 [0.7933, 0.8316], Δ +0.0238 [+0.0132, +0.0344]

### Cohort: huri

- HuRI cohort (independent binary-screen interactions among test-partition proteins), unmasked text; weights from the published validation file
- Fusion: primary AZ-X: exact pruned GO-BP term Jaccard φ, z within each anchor, w ∈ {0,0.1,…,1} by validation global pooled AUC (ties → smaller w); controls AZ-S (shuffled φ), X − S, GZ-P (global z, validation nDCG@10)
- Bootstrap: two-level (models × anchors), B = 2000; anchor draws of fc.Draws([31415, 3]) as the paper; model draws default_rng([31415, 3, 9101]): C5 (5 seed positions, every 5-seed population), then C60 (pooled GO arms)

### Primary 2x2, huri (independent model draws, shared anchor draws (replicate difference))

Random-window negatives: randwin, 5 seeds; ontology-guided negatives: 12 GO-guided arms pooled, 60 models.

| metric | text, random | Δ fusion, random | text, ontology | Δ fusion, ontology | I = Δ_O − Δ_R | L = text_O − text_R | label |
|---|---|---|---|---|---|---|---|
| pooled | 0.5701 [0.5542, 0.5869] | +0.0007 [-0.0025, +0.0045] | 0.5643 [0.5500, 0.5792] | +0.0000 [-0.0031, +0.0035] | -0.0007 [-0.0022, +0.0010] | -0.0059 [-0.0130, +0.0019] | inconclusive; text level: no detectable change |
| hard | 0.4390 [0.4088, 0.4687] | -0.0028 [-0.0112, +0.0061] | 0.4574 [0.4311, 0.4841] | -0.0077 [-0.0160, +0.0010] | -0.0049 [-0.0097, +0.0008] | +0.0184 [+0.0044, +0.0322] | inconclusive; text level: raise |
| easy | 0.5839 [0.5676, 0.6010] | +0.0014 [-0.0018, +0.0052] | 0.5756 [0.5612, 0.5909] | +0.0012 [-0.0020, +0.0046] | -0.0002 [-0.0018, +0.0015] | -0.0083 [-0.0158, -0.0001] |  |
| g1g0 | 0.6658 [0.6447, 0.6857] | +0.0077 [+0.0031, +0.0130] | 0.6410 [0.6241, 0.6585] | +0.0108 [+0.0058, +0.0164] | +0.0031 [+0.0005, +0.0058] | -0.0248 [-0.0375, -0.0120] |  |
| ap | 0.3359 [0.3189, 0.3552] | +0.0000 [-0.0055, +0.0057] | 0.3314 [0.3165, 0.3478] | -0.0014 [-0.0067, +0.0040] | -0.0014 [-0.0043, +0.0015] | -0.0045 [-0.0131, +0.0039] | inconclusive; text level: no detectable change |
| rr | 0.4094 [0.3874, 0.4341] | -0.0014 [-0.0116, +0.0089] | 0.4058 [0.3857, 0.4270] | -0.0016 [-0.0113, +0.0079] | -0.0001 [-0.0065, +0.0063] | -0.0037 [-0.0143, +0.0065] |  |
| ndcg10 | 0.4362 [0.4205, 0.4529] | +0.0029 [-0.0013, +0.0074] | 0.4275 [0.4135, 0.4422] | +0.0031 [-0.0011, +0.0077] | +0.0002 [-0.0020, +0.0023] | -0.0087 [-0.0160, -0.0015] |  |
| p10 | 0.1554 [0.1458, 0.1647] | +0.0007 [-0.0009, +0.0024] | 0.1536 [0.1445, 0.1625] | +0.0003 [-0.0008, +0.0015] | -0.0004 [-0.0016, +0.0008] | -0.0018 [-0.0053, +0.0014] |  |

Selected AZ-X w: random [0.3, 0.3, 0.4, 0.3, 0.4]; ontology share w = 0: 0.00 of 60.
Shuffled-GO control Δ (AZ-S): pooled random +0.0000 [+0.0000, +0.0000], ontology +0.0000 [+0.0000, +0.0000]; ap random +0.0000 [+0.0000, +0.0000], ontology +0.0000 [+0.0000, +0.0000]; hard random +0.0000 [+0.0000, +0.0000], ontology +0.0000 [+0.0000, +0.0000]

### Secondary: validation-selected GO arm, huri (seed-paired, shared model draws)

Random-window negatives: randwin, 5 seeds; ontology-guided negatives: go_P_ancestor, 5 seeds.

| metric | text, random | Δ fusion, random | text, ontology | Δ fusion, ontology | I = Δ_O − Δ_R | L = text_O − text_R | label |
|---|---|---|---|---|---|---|---|
| pooled | 0.5701 [0.5542, 0.5869] | +0.0007 [-0.0025, +0.0045] | 0.5668 [0.5505, 0.5838] | -0.0001 [-0.0036, +0.0041] | -0.0008 [-0.0022, +0.0006] | -0.0034 [-0.0111, +0.0048] | inconclusive; text level: no detectable change |
| ap | 0.3359 [0.3189, 0.3552] | +0.0000 [-0.0055, +0.0057] | 0.3326 [0.3166, 0.3506] | -0.0012 [-0.0072, +0.0049] | -0.0012 [-0.0051, +0.0025] | -0.0032 [-0.0109, +0.0046] | inconclusive; text level: no detectable change |
| hard | 0.4390 [0.4088, 0.4687] | -0.0028 [-0.0112, +0.0061] | 0.4611 [0.4328, 0.4909] | -0.0086 [-0.0198, +0.0012] | -0.0058 [-0.0124, -0.0002] | +0.0221 [+0.0066, +0.0371] | inconclusive; text level: raise |

#### Per arm, huri (descriptive)

| arm | rule | unannotated share | text pooled | Δ pooled | I pooled | text hard | Δ hard | I hard |
|---|---|---|---|---|---|---|---|---|
| randwin | random 34% window in both pools | — | 0.5701 [0.5542, 0.5869] | +0.0007 [-0.0025, +0.0045] | — | 0.4390 [0.4088, 0.4687] | -0.0028 [-0.0112, +0.0061] | — |
| go_P_exact | both pools: GO-closest 34% window (biological process, exact); anchors without an annotation in the branch draw from the full pool at random | 0.000 | 0.5572 [0.5396, 0.5756] | +0.0000 [-0.0035, +0.0040] | -0.0007 [-0.0024, +0.0010] | 0.4420 [0.4122, 0.4747] | -0.0086 [-0.0196, +0.0026] | -0.0058 [-0.0128, +0.0011] |
| go_P_ancestor | both pools: GO-closest 34% window (biological process, ancestor); anchors without an annotation in the branch draw from the full pool at random | 0.000 | 0.5668 [0.5505, 0.5838] | -0.0001 [-0.0036, +0.0041] | -0.0008 [-0.0022, +0.0006] | 0.4611 [0.4328, 0.4909] | -0.0086 [-0.0198, +0.0012] | -0.0058 [-0.0124, -0.0002] |
| go_P_simgic | both pools: GO-closest 34% window (biological process, simgic); anchors without an annotation in the branch draw from the full pool at random | 0.000 | 0.5665 [0.5508, 0.5833] | +0.0002 [-0.0031, +0.0039] | -0.0005 [-0.0019, +0.0010] | 0.4563 [0.4264, 0.4866] | -0.0069 [-0.0164, +0.0026] | -0.0041 [-0.0098, +0.0013] |
| go_F_exact | both pools: GO-closest 34% window (molecular function, exact); anchors without an annotation in the branch draw from the full pool at random | 0.107 | 0.5643 [0.5478, 0.5822] | -0.0006 [-0.0039, +0.0030] | -0.0014 [-0.0029, +0.0002] | 0.4557 [0.4267, 0.4854] | -0.0087 [-0.0186, +0.0012] | -0.0059 [-0.0127, +0.0006] |
| go_F_ancestor | both pools: GO-closest 34% window (molecular function, ancestor); anchors without an annotation in the branch draw from the full pool at random | 0.107 | 0.5739 [0.5578, 0.5904] | -0.0005 [-0.0039, +0.0034] | -0.0013 [-0.0028, +0.0002] | 0.4617 [0.4310, 0.4932] | -0.0080 [-0.0182, +0.0028] | -0.0052 [-0.0118, +0.0007] |
| go_F_simgic | both pools: GO-closest 34% window (molecular function, simgic); anchors without an annotation in the branch draw from the full pool at random | 0.107 | 0.5710 [0.5549, 0.5875] | -0.0002 [-0.0035, +0.0039] | -0.0009 [-0.0021, +0.0003] | 0.4542 [0.4224, 0.4869] | -0.0066 [-0.0172, +0.0042] | -0.0037 [-0.0105, +0.0022] |
| go_C_exact | both pools: GO-closest 34% window (cellular component, exact); anchors without an annotation in the branch draw from the full pool at random | 0.005 | 0.5601 [0.5445, 0.5764] | +0.0006 [-0.0029, +0.0046] | -0.0001 [-0.0015, +0.0012] | 0.4551 [0.4237, 0.4878] | -0.0074 [-0.0162, +0.0017] | -0.0046 [-0.0108, +0.0010] |
| go_C_ancestor | both pools: GO-closest 34% window (cellular component, ancestor); anchors without an annotation in the branch draw from the full pool at random | 0.005 | 0.5602 [0.5439, 0.5774] | +0.0000 [-0.0035, +0.0041] | -0.0007 [-0.0020, +0.0008] | 0.4604 [0.4312, 0.4898] | -0.0068 [-0.0162, +0.0034] | -0.0040 [-0.0087, +0.0008] |
| go_C_simgic | both pools: GO-closest 34% window (cellular component, simgic); anchors without an annotation in the branch draw from the full pool at random | 0.005 | 0.5624 [0.5472, 0.5793] | -0.0002 [-0.0035, +0.0037] | -0.0009 [-0.0025, +0.0007] | 0.4610 [0.4314, 0.4913] | -0.0064 [-0.0165, +0.0041] | -0.0035 [-0.0088, +0.0019] |
| go_A_exact | both pools: GO-closest 34% window (all three branches, exact); anchors without an annotation in the branch draw from the full pool at random | 0.000 | 0.5621 [0.5461, 0.5790] | +0.0002 [-0.0031, +0.0040] | -0.0005 [-0.0018, +0.0009] | 0.4596 [0.4302, 0.4915] | -0.0096 [-0.0185, -0.0006] | -0.0067 [-0.0120, -0.0016] |
| go_A_ancestor | both pools: GO-closest 34% window (all three branches, ancestor); anchors without an annotation in the branch draw from the full pool at random | 0.000 | 0.5634 [0.5472, 0.5808] | +0.0007 [-0.0026, +0.0047] | -0.0000 [-0.0015, +0.0015] | 0.4645 [0.4335, 0.4970] | -0.0056 [-0.0139, +0.0036] | -0.0027 [-0.0080, +0.0023] |
| go_A_simgic | both pools: GO-closest 34% window (all three branches, simgic); anchors without an annotation in the branch draw from the full pool at random | 0.000 | 0.5633 [0.5475, 0.5800] | +0.0001 [-0.0036, +0.0042] | -0.0007 [-0.0024, +0.0009] | 0.4574 [0.4275, 0.4884] | -0.0091 [-0.0196, +0.0011] | -0.0063 [-0.0127, -0.0004] |

## Skipped items

- Trials, TREC-CT 2021 cross-validation cohort: not leak-free: 60 of its 75 test patients are the decomposition models' training patients and the other 15 their validation patients
- Trials, MeSH soft-sampling folds (clinical-trial/mesh_soft_sampling/folds_3): different training data per fold, only seed 42 evaluated, development-only; not part of the clean contrast
- Proteins, protein-disjoint replication cohort: not leak-free: 4,541 of its 4,942 anchors are training-partition proteins of the published split
- Proteins, GO-ordinal heads scored on masked protein text: the heads were trained on unmasked text; masked input would change their input distribution and confound the cells
- checkpoint_epoch_14.pt of every run: not the validation-selected checkpoint; best_checkpoint.pt is used everywhere
- Folders of an unrelated study (orca/, ordinal/, oscar/): out of scope
- A-pub reference on HuRI: no stored unmasked HuRI arrays for the 15 published heads; the A-pub reference is published split only (summary only, not a paper row)

Negative-rule coverage: GO arms give anchors without an annotation in their branch full-pool random negatives (MF 486/4547, CC 25/4547, BP and all-branch 0); 2 of the 60 trials training patients have no MeSH disease descriptor and take the control rule.
