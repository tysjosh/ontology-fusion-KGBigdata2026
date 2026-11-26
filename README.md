# Ontology-fusion experiments

This repository contains code for training and evaluating text-plus-ontology ranking on protein interactions (Gene Ontology) and clinical trials (MeSH), including the confirmatory runs and post hoc experiments.

## Set up

Use Python 3.13 from the repository root:

```bash
python3.13 -m venv .venv
.venv/bin/pip install -r requirements.txt
export PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false
```

Training requires CUDA. Scoring and analysis run on CPU. The repository does not include raw datasets, model checkpoints, or large per-pair score arrays. The confirmatory score archives and cached model inputs must be available at the paths used by the commands below. `scripts/m3_baselines/setup_inputs.py` prepares the inputs for the M3 baseline experiments.

All commands below are run from the repository root. Confirmatory scoring and training require the pinned model snapshots to be cached and `HF_HUB_OFFLINE=1`. M3 and ontology-only result runners accept `--rerun-reason "<reason>"` when repeating an existing evaluation; runners with `--out` need a fresh output path.

## Confirmatory experiments

The pinned settings are in `protocols/pins/go_ppi/pins_r3.json` and `protocols/pins/trials/pins_r2.json`. To reproduce the confirmatory analyses from existing score arrays:

```bash
.venv/bin/python scripts/go_ppi_fusion_confirm/analyze.py \
  --pins protocols/pins/go_ppi/pins_r3.json \
  --scores <go_ppi_scores_dir> \
  --out /tmp/go_ppi_analysis.json --report /tmp/go_ppi_report.md

.venv/bin/python scripts/trials_fusion_confirm/analyze.py \
  --pins protocols/pins/trials/pins_r2.json \
  --scores <trials_dir>/results/trials_fusion_confirm/scores \
  --out /tmp/trials_analysis.json --report /tmp/trials_report.md
```

To repeat the pinned training and scoring runs, first pass the gate-reproduction check, then train, score, and analyze:

```bash
export HF_HUB_OFFLINE=1
GO_PINS=protocols/pins/go_ppi/pins_r3.json
.venv/bin/python scripts/go_ppi_fusion_confirm/score.py \
  --pins "$GO_PINS" --gate-reproduce --out /tmp/go_ppi_gate.json
.venv/bin/python scripts/go_ppi_fusion_confirm/train.py --pins "$GO_PINS" --cohort A --device cuda
.venv/bin/python scripts/go_ppi_fusion_confirm/train.py --pins "$GO_PINS" --cohort B --device cuda
.venv/bin/python scripts/go_ppi_fusion_confirm/score.py \
  --pins "$GO_PINS" --ledger results/go_ppi_fusion_confirm/run_ledger.json \
  --out results/go_ppi_fusion_confirm/scores
.venv/bin/python scripts/go_ppi_fusion_confirm/analyze.py \
  --pins "$GO_PINS" --scores results/go_ppi_fusion_confirm/scores \
  --out /tmp/go_ppi_analysis.json --report /tmp/go_ppi_report.md
```

```bash
TRIAL_PINS=protocols/pins/trials/pins_r2.json
.venv/bin/python scripts/trials_fusion_confirm/score.py \
  --pins "$TRIAL_PINS" --gate-reproduce --out /tmp/trials_gate.json
.venv/bin/python scripts/trials_fusion_confirm/train.py --pins "$TRIAL_PINS" --cohort 2022 --device cuda
.venv/bin/python scripts/trials_fusion_confirm/train.py --pins "$TRIAL_PINS" --cohort 2021 --device cuda
.venv/bin/python scripts/trials_fusion_confirm/score.py \
  --pins "$TRIAL_PINS" --ledger results/trials_fusion_confirm/run_ledger.json \
  --out results/trials_fusion_confirm/scores
.venv/bin/python scripts/trials_fusion_confirm/analyze.py \
  --pins "$TRIAL_PINS" --scores results/trials_fusion_confirm/scores \
  --out /tmp/trials_analysis.json --report /tmp/trials_report.md
```

If derived inputs are missing, build the protein inputs with `scripts/go_ppi_fusion_confirm/build_inputs.py` and the 2021 trial folds with:

```bash
.venv/bin/python scripts/trials_fusion_confirm/build_cv2021.py \
  --out preprocess/trials_fusion_confirm/cv2021
```

Use `scripts/go_ppi_fusion_confirm/encode.py --help` for the required protein input files and output location before encoding. Do not regenerate the pinned files for a reproduction run.

## Other experiments

### GO/PPI fusion search

These scripts run the validation-only search, freeze the test plan, and score it once:

```bash
CUDA_VISIBLE_DEVICES="" .venv/bin/python scripts/go_ppi_fusion_best/run_search.py
CUDA_VISIBLE_DEVICES="" .venv/bin/python scripts/go_ppi_fusion_best/freeze_test_plan.py
CUDA_VISIBLE_DEVICES="" .venv/bin/python scripts/go_ppi_fusion_best/score_test.py
```

The search, test-plan, and test-scoring scripts use fixed paths under `results/go_ppi_fusion_best/`, refuse to overwrite existing runs, and already have checked outputs. The two sensitivity scripts below write to fixed paths and overwrite their existing checked outputs, so copy those files first if you need to rerun them.

Additional protein sensitivity runs:

```bash
CUDA_VISIBLE_DEVICES="" .venv/bin/python scripts/go_ppi_fusion_best/reproduce_published.py
CUDA_VISIBLE_DEVICES="" .venv/bin/python scripts/go_ppi_fusion_best/fold_sensitivity_sizematched.py
```

### Trial ranking metrics

```bash
.venv/bin/python scripts/trials_rank_extra/trials_rank_extra.py \
  <trials_dir>/results/trials_fusion_confirm/scores
```

### Text baselines

Prepare the baseline inputs, then run the requested baseline names:

```bash
unset HF_HUB_OFFLINE
.venv/bin/python scripts/m3_baselines/setup_inputs.py

# Encode only the models and domains you plan to run.
for model in medcpt spubmedbert; do
  for domain in trials goppi; do
    .venv/bin/python scripts/m3_baselines/encode.py --model "$model" --domain "$domain"
  done
done
.venv/bin/python scripts/m3_baselines/encode.py --model esm2_150m --domain goppi

for baseline in bm25 medcpt spubmedbert; do
  .venv/bin/python scripts/m3_baselines/trials_run.py --baseline "$baseline"
done
for baseline in bm25 medcpt spubmedbert esm2_150m; do
  .venv/bin/python scripts/m3_baselines/goppi_run.py --baseline "$baseline"
done
```

Cache the MedCPT cross-encoder, then run its resumable scoring queue and analysis:

```bash
unset HF_HUB_OFFLINE
.venv/bin/python -c 'from huggingface_hub import snapshot_download; snapshot_download("ncbi/MedCPT-Cross-Encoder", revision="71caf65d4927987813984f54c284405a13fcca49")'
export HF_HUB_OFFLINE=1
zsh scripts/m3_baselines/medcpt_ce_queue.sh
.venv/bin/python scripts/m3_baselines/medcpt_ce_run.py
```

### Ontology-only and ontology-guided-negative runs

```bash
.venv/bin/python scripts/ontology_only/trials.py
.venv/bin/python scripts/ontology_only/proteins.py
.venv/bin/python scripts/ontology_only/summarize.py
.venv/bin/python scripts/ontology_only/report.py

unset HF_HUB_OFFLINE
.venv/bin/python scripts/cdclres_fusion/setup_inputs.py
.venv/bin/python scripts/cdclres_fusion/gate.py
.venv/bin/python scripts/cdclres_fusion/score_trials.py
.venv/bin/python scripts/cdclres_fusion/score_proteins.py
.venv/bin/python scripts/cdclres_fusion/analyze_trials.py
.venv/bin/python scripts/cdclres_fusion/analyze_proteins.py
.venv/bin/python scripts/cdclres_fusion/summarize.py
.venv/bin/python scripts/cdclres_fusion/report.py
```

Add `--rerun-reason "<reason>"` to ontology-only or M3 runner commands when their result files already exist.

### Reviewer-requested experiments 15–19

Use a fresh output directory for each run. The scripts need the study inputs and caches described in their module docstrings.

```bash
# 15: full TREC fusion weight grid
.venv/bin/python scripts/additional_experiments/trials_full_grid.py \
  --scores results/additional_experiments/_inputs/trials_confirm/results/trials_fusion_confirm/scores \
  --pins results/m3_baselines/_inputs/trials/pins_r2.json \
  --confirmatory results/additional_experiments/_inputs/trials_confirm/results/trials_fusion_confirm/analysis.json \
  --out /tmp/ontology-fusion-exp15

# 16: scoring and encoding time
HF_HUB_OFFLINE=1 .venv/bin/python scripts/additional_experiments/timing.py \
  --out /tmp/ontology-fusion-exp16

# 17: trial MeSH negation handling
.venv/bin/python scripts/additional_experiments/trials_negation.py \
  --scores results/additional_experiments/_inputs/trials_confirm/results/trials_fusion_confirm/scores \
  --pins results/m3_baselines/_inputs/trials/pins_r2.json \
  --confirmatory results/additional_experiments/_inputs/trials_confirm/results/trials_fusion_confirm/analysis.json \
  --out /tmp/ontology-fusion-exp17

# 18: literature-linked protein negatives
.venv/bin/python scripts/additional_experiments/proteins_linked_negatives.py \
  --out /tmp/ontology-fusion-exp18

# 19: STRING cohort built like HuRI
.venv/bin/python scripts/additional_experiments/proteins_string_huri_built.py \
  --out /tmp/ontology-fusion-exp19
```
