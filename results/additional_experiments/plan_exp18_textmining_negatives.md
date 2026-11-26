# Experiment 18: negatives linked only by non-experimental STRING evidence (plan, fixed before running)

Status: POST HOC, reviewer-requested (R1); descriptive, no multiplicity correction.
Written before any result of this experiment was computed.

## Question
Grade-0 candidates have no STRING link in any channel. Is the easy-contrast gain from GO
fusion mainly separating pairs the literature mentions together from pairs it never does?

## Design
- Cohort: protein published split, test file (1,396 anchors), masked text, pruned GO-BP
  annotations, exactly as in the paper.
- For every anchor, keep its grade-2 and grade-1 candidates unchanged and replace its
  grade-0 candidates by the same number of proteins that STRING links to the anchor with
  experimental score 0 and a database or text-mining score above 0 ("linked-only" negatives).
- Pool restricted to proteins with a masked text view whose embedding is in the
  confirmatory masked encodes, so no new text is encoded; the anchor itself and its
  grade-2 and grade-1 partners are excluded.
- Sampling: uniform without replacement, seed "camera18|<anchor>" per anchor.
- Models: the 19 trained published-split encoders and zero-shot MPNet; fusion arm AZ-X
  (exact GO overlap, within-anchor z) with each model's stored validation-selected weight.
  Validation files are unchanged, so nothing is refit.
- Bootstrap: cohort-A draws of the confirmatory analysis (same seed, B = 2000).

## Gates (the run stops if any fails)
1. Grade-0 records rebuilt from the masked protein file equal the stored records.
2. Text and GO overlap recomputed on the original test file equal the stored arrays.
3. The recomputed weights equal the stored validation-selected weights for all 20 models.
4. The analysis of the original test file reproduces the confirmatory cohort-A estimates.

## Read-out
Change from fusion, trained and zero-shot: easy AUC (grade 2 vs linked-only negatives),
pooled AUC, AP and nDCG@10, with 95% intervals, side by side with the original test file.
Hard AUC must be identical to the original (grades 2 and 1 unchanged).
Also: text-only and fused levels, so the difficulty of the new negatives is visible.

## Interpretation fixed in advance
- Easy-AUC gain much smaller with linked-only negatives (interval below the original
  point estimate): part of the easy-contrast gain reflects shared literature evidence.
- Similar gain: the easy-contrast gain is not explained by the no-link construction.
