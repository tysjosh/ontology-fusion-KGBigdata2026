# Ontology-fusion experiments

Code and checked analysis outputs for ontology-guided ranking experiments on protein interactions and clinical trials. Experiments 15–19 are post hoc reviewer-requested analyses.

## Setup

Use Python 3.13 from the repository root:

```bash
python3.13 -m venv .venv
.venv/bin/pip install -r requirements.txt
export PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1
```

The scripts use existing study inputs, score arrays, model checkpoints, and cached embeddings; these are not included in the repository. Place them at the paths referenced by each script. In particular, Experiments 15 and 17 need the confirmed TREC score bundle under `results/camera_ready/_inputs/trials_confirm/`; Experiments 16, 18, and 19 need the protein/trial data and cached model inputs described in their script docstrings.

## Run Experiments 15–19

Run commands from the repository root. Use a new output directory each time; the checked results are under `results/camera_ready/`.

**15 — Full TREC weight grid**

```bash
.venv/bin/python scripts/camera_ready/trials_full_grid.py \
  --scores results/camera_ready/_inputs/trials_confirm/results/trials_fusion_confirm/scores \
  --pins results/m3_baselines/_inputs/trials/pins_r2.json \
  --confirmatory results/camera_ready/_inputs/trials_confirm/results/trials_fusion_confirm/analysis.json \
  --out /tmp/ontology-fusion-exp15
```

**16 — Scoring and encoding time**

```bash
.venv/bin/python scripts/camera_ready/timing.py \
  --out /tmp/ontology-fusion-exp16
```

**17 — Trial MeSH negation handling**

```bash
.venv/bin/python scripts/camera_ready/trials_negation.py \
  --scores results/camera_ready/_inputs/trials_confirm/results/trials_fusion_confirm/scores \
  --pins results/m3_baselines/_inputs/trials/pins_r2.json \
  --confirmatory results/camera_ready/_inputs/trials_confirm/results/trials_fusion_confirm/analysis.json \
  --out /tmp/ontology-fusion-exp17
```

**18 — Literature-linked protein negatives**

```bash
.venv/bin/python scripts/camera_ready/proteins_linked_negatives.py \
  --out /tmp/ontology-fusion-exp18
```

**19 — STRING cohort built like HuRI**

```bash
.venv/bin/python scripts/camera_ready/proteins_string_huri_built.py \
  --out /tmp/ontology-fusion-exp19
```
