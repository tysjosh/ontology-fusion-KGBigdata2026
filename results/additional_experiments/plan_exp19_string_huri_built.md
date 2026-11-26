# Experiment 19: a STRING-labelled cohort built like the HuRI cohort (plan, fixed before running)

Status: POST HOC, reviewer-requested (R1); descriptive, no multiplicity correction.
Written before any result of this experiment was computed.

## Question
The HuRI null could come from the label source (a systematic screen) or from how the HuRI
cohort is built (screen-restricted anchors, matched negatives, near-chance text baseline).
If a cohort built the same way but labelled by STRING shows the usual fusion gain, the HuRI
null is attributable to the label source.

## Design
Run the study's HuRI cohort builder (`build_huri_rows`, same inputs, seed 2027, 20
negatives per anchor, same matching cells) with one change: grade 2 is an established
STRING interaction (experimental score >= 700) instead of a HuRI interaction.
- Universe: proteins observed in the HuRI screen, in the published test partition.
- Anchors: partition proteins with at least one STRING grade-2 partner in that universe.
- Grade 2: those STRING partners. Grade 1: STRING weak-evidence partners observed in the
  screen, excluding grade 2. Grade 0: up to 20 non-partners matched to the positives on
  HuRI screen degree and GO-BP closure size deciles, excluding the anchor, its HuRI
  partners and every protein STRING links to it.
- Scoring exactly as the HuRI cohort: the 19 trained published-split encoders and
  zero-shot MPNet, masked text, pruned GO-BP exact overlap, AZ-X fusion with each model's
  stored published-split validation weight; nothing is fit on the new cohort.
- Bootstrap: two-level, B = 2000, seed [31415, 19].

## Gates (the run stops if any fails)
1. The builder with HuRI positives reproduces the stored HuRI test file exactly.
2. Rescoring the stored HuRI test file reproduces the stored HuRI text and GO arrays.
3. The analysis of the stored HuRI cohort reproduces the confirmatory HuRI estimates.
4. Every text of the new cohort has a stored masked embedding (nothing is re-encoded).

## Read-out
Change from fusion, trained and zero-shot: pooled, hard, easy AUC, AP, nDCG@10 with 95%
intervals, next to the confirmatory HuRI and published-split values; text-only levels;
counts of anchors and pairs.

## Interpretation fixed in advance
- Clear positive pooled-AUC gain (interval above zero) in the STRING-labelled cohort:
  the HuRI null is attributable to the label source, not the cohort construction.
- Gain near zero: the construction itself suppresses the gain, and the HuRI null cannot be
  attributed to label source from this contrast.
