# Experiment 17: patient MeSH extraction with negation handling (plan, fixed before running)

Status: POST HOC, reviewer-requested (R1); descriptive, no multiplicity correction.
Written before any result of this experiment was computed.

## Question
Does the small eligibility gain in trials come from MeSH itself or from the patient-side
extraction, which keeps descriptors of negated conditions ("no history of diabetes")?

## What changes
Only the patient MeSH descriptor sets. A descriptor is dropped from a patient when every
one of its mentions in the narrative lies inside a negation scope. Trial descriptors, text
scores, models, splits, fusion, weight grid {0, ..., 0.5}, weight-selection rule
(validation nDCG@10, global z), shuffle mappings, bootstrap seeds and B = 2000 are unchanged.

## Negation rule (NegEx-style, fixed here)
- Sentences split on `.`, `;`, `?`, `!` and newlines; tokens as in the study's extractor.
- Pre-negation triggers: no, not, denies, denied, deny, denying, without, never, none,
  negative for, no evidence of, no history of, no signs of, no sign of, free of,
  absence of, absent, rules out, ruled out, rule out, nor.
- Post-negation triggers: was ruled out, were ruled out, is ruled out, is negative,
  was negative, were negative, unlikely, not seen, not present.
- Scope: a pre-trigger negates the next 6 tokens, and a post-trigger the previous 6,
  within the sentence, stopping at a comma or at a termination term
  (but, however, although, though, except, aside from, apart from, which, who, yet,
  still, while, whereas).
- Family history and past history are not treated as negation; this experiment
  addresses negation only.

## Gates (the run stops if any fails)
1. Re-extracting the patient descriptors with negation off reproduces the stored patient
   descriptor sets of all 125 topics exactly.
2. The span-returning extractor used for negation returns the same descriptors as the
   study's extractor for every topic.
3. Recomputing hierarchy, exact and shuffled phi with the stored patient sets and the
   stored trial sets reproduces the stored phi arrays of every group and split exactly.
4. The analysis on the stored phi arrays reproduces the confirmatory analysis exactly.

## Read-out
Change from fusion for TREC-CT 2022 and TREC-CT 2021, trained and zero-shot, primary
condition (hierarchy-credited phi, global z, validation-selected w): pooled AUC, AP,
eligibility AUC (eligible vs excluded), relevance AUC (excluded vs not relevant), nDCG@10,
with 95% two-level bootstrap intervals; side by side with the confirmatory values.
Also reported: number of patient descriptors dropped, and patients affected.

## Interpretation fixed in advance
- Eligibility gain clearly larger with negation handling (interval above the original
  point estimate): the eligibility null partly reflects the extraction.
- Eligibility gain similar or smaller: the eligibility null is not explained by negation.
