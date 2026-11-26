# Ontology fusion for query–candidate ranking: code, protocols and analysis outputs

This repository accompanies the paper on inference-time fusion of a text-similarity score with an ontology-overlap score for ranking query–candidate pairs, in two biomedical domains:

- **Proteins**: ranking interaction partners of an anchor protein (labels from STRING, and from HuRI as a literature-independent check), with Gene Ontology biological-process (GO-BP) term overlap as the ontology score.
- **Trials**: ranking clinical trials for a patient (TREC Clinical Trials 2021 and 2022), with MeSH descriptor overlap as the ontology score.

The fused score of a pair is `(1 − w)·z(text) + w·z(φ)`, where `z` standardises a score, `φ` is the ontology similarity and the weight `w` is chosen on validation data. The text score comes from a frozen MPNet sentence encoder, either with a trained projection head or zero-shot.

What is confirmatory and what is not:

- **Confirmatory**: the analyses pre-specified in `protocols/protocol_go_ppi_fusion.md` and `protocols/protocol_trials_fusion.md`, pinned by sha256 before any confirmatory test scoring. They were not registered on a public registry (`docs/PROTOCOL_MAPPING.md` (c)).
- **Post hoc**: trial MRR and Recall@10, other zero-shot scorers (BM25, MedCPT bi-encoder and cross-encoder, S-PubMedBERT, ESM-2), ontology-only ranking, and fusion over encoders trained with ontology-guided negatives. Every post hoc output file carries `"post_hoc": true`.
- **Exploratory, before the protocols**: the 208-variant validation-only search that chose the protein fusion form (`docs/SPLITS_AND_SELECTION.md` C).

Documentation:

- `docs/PROTOCOL_MAPPING.md`: paper element → protocol hypothesis or post hoc analysis → result file and key; every amendment and deviation with its date and reason; the timing of protocol pinning relative to test scoring.
- `docs/SPLITS_AND_SELECTION.md`: how every cohort split was built, with counts, and the decision sequence of the 208-variant search.

## Repository layout

| Path | Content |
|---|---|
| `go_ppi_domain/`, `trials_domain/` | domain code: data splitting, ontology indices (GO, MeSH), negative selection, and the confirmatory fusion/metric/bootstrap module `fusion_confirm.py` of each domain |
| `go_ppi_fusion/` | the 208-variant search library (φ variants, fusion forms, test-file guard) |
| `contrastive_learning/`, `run_phase1_embedding_evaluation.py` | projection-head training and text scoring library (only the modules the pipelines import) |
| `scripts/go_ppi_fusion_confirm/`, `scripts/trials_fusion_confirm/` | confirmatory pipelines: build inputs, pins, gate-2 reproduction, training, scoring, analysis |
| `scripts/go_ppi_fusion_best/` | the validation-only search, test-plan freeze and single test scoring |
| `scripts/trials_rank_extra/` | post hoc trial MRR and Recall@10 |
| `scripts/m3_baselines/` | post hoc zero-shot scorers |
| `scripts/ontology_only/` | post hoc ontology-only ranking |
| `scripts/cdclres_fusion/` | post hoc fusion over encoders trained with ontology-guided negatives |
| `scripts/camera_ready/` | reviewer-requested post hoc sensitivity and cost analyses (Experiments 15–19) |
| `scripts/evaluate_publication_fusion.py`, `scripts/run_learning_curve_point.py` | shared text scoring and the training runner |
| `config/` | the two pinned training configurations |
| `protocols/` | both protocols with their §9 amendments, the pinned trials text (`pinned/`), all pins revisions (`pins/`), and the study reports cited by the protocols (`supporting/`) |
| `results/` | analysis outputs (JSON, Markdown, CSV) for every number in the paper; no score arrays |
| `data_manifests/` | split manifests (counts and topic ids, no text) |
| `figures/` | figure scripts and `fig_data.csv` |

## Environment

```bash
python3.13 -m venv .venv
.venv/bin/pip install -r requirements.txt
export PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false
```

Scoring and analysis run on CPU. The confirmatory training and scoring ran on one remote NVIDIA L40S GPU host; its exact environment (Python, torch, numpy, BLAS, MPNet snapshot revision) is recorded in the `environment` block of each pins file, and `scripts/trials_fusion_confirm/requirements-remote.txt` lists the remote packages. `requirements.txt` pins the versions used for the post hoc analyses and for checking this bundle (Python 3.13.5).

All commands below run from the repository root. Runners that write a result refuse to overwrite an existing run unless `--rerun-reason "<text>"` is given. The confirmatory training, scoring and pins scripts (`score.py`, `train.py`, `make_pins.py` in `scripts/*_fusion_confirm/`) also require `export HF_HUB_OFFLINE=1`, and the MPNet snapshot in the local Hugging Face cache when they encode text. `scripts/cdclres_fusion/score_*.py` and `scripts/m3_baselines/setup_inputs.py` read the per-pair archive or the raw data at start-up and exit with a missing-file error without them.

## Tests

```bash
.venv/bin/python -m pytest -q -p no:cacheprovider \
  go_ppi_domain/tests/test_fusion_confirm.py trials_domain/tests/test_fusion_confirm.py go_ppi_fusion/tests/test_fusion_best.py \
  --deselect go_ppi_fusion/tests/test_fusion_best.py::test_real_validation_pruned_alignment_and_uris \
  --deselect go_ppi_fusion/tests/test_fusion_best.py::test_guard_blocks_test_in_search_mode
```

Expected: 118 passed, 2 deselected. The two deselected tests read the derived protein split files (`preprocess/go_ppi_splits/*.jsonl`), which are not redistributed; they pass once the derived inputs are rebuilt.

## Reproducing each table and figure

Values of every table are in the shipped result files listed in `docs/PROTOCOL_MAPPING.md` (a). Commands that recompute them need either nothing beyond this repository, the per-pair score archive (below), or the raw data and models.

### From this repository alone

```bash
.venv/bin/python figures/fig2_method.py      # fig:method
.venv/bin/python figures/fig3_forest.py      # fig:forest, from figures/fig_data.csv
.venv/bin/python figures/fig4_threeway.py    # fig:threeway, from figures/fig_data.csv
.venv/bin/python scripts/m3_baselines/summarize.py && .venv/bin/python scripts/m3_baselines/report.py        # other-scorer summary tables
.venv/bin/python scripts/ontology_only/summarize.py && .venv/bin/python scripts/ontology_only/report.py      # ontology-only summary
.venv/bin/python scripts/cdclres_fusion/summarize.py && .venv/bin/python scripts/cdclres_fusion/report.py    # ontology-guided-negative encoders summary
```

The summary scripts rebuild `results/*/summary.*` from the shipped per-run `analysis.json` files. Every number regenerates unchanged; the only differences from the shipped files are `created_utc` and a hand-written "Answer" paragraph at the top of `results/m3_baselines/summary.md`, which the script does not produce. Restore the shipped files afterwards with `git checkout -- results/`.

### With the per-pair score archive

Extract the archive so that its `m3_baselines/` and `cdclres_fusion/` trees sit under `results/`, and extract the confirmed trials archive to a folder `<trials>` (it contains `results/trials_fusion_confirm/scores/`).

- Tables II–III, confirmed MPNet rows, trials (full recompute of the confirmatory analysis, including the bootstrap):
  `.venv/bin/python scripts/trials_fusion_confirm/analyze.py --pins protocols/pins/trials/pins_r2.json --scores <trials>/results/trials_fusion_confirm/scores --out /tmp/analysis.json --report /tmp/report.md`
- Trial MRR and Recall@10 (Table III, marked †). The script first recomputes the six confirmatory metrics from the per-pair scores and stops unless they equal `results/trials_fusion_confirm/analysis.json`:
  `.venv/bin/python scripts/trials_rank_extra/trials_rank_extra.py <trials>/results/trials_fusion_confirm/scores`
  It writes `results/trials_rank_extra/trials_rank_extra.json` (byte-identical to the shipped file).
- Proteins, confirmed MPNet rows: `.venv/bin/python scripts/go_ppi_fusion_confirm/analyze.py --pins protocols/pins/go_ppi/pins_r3.json --scores <go_ppi scores> --out /tmp/analysis.json --report /tmp/report.md`, where `<go_ppi scores>` holds the confirmed protein score export (zero-shot and φ arrays are in the archive under `m3_baselines/_inputs/go_ppi/scores/`; the trained-model arrays are part of the confirmed protein archive available on the same terms).
- Other scorers (Tables II–III, §-rows): `scripts/m3_baselines/trials_run.py --baseline {bm25,medcpt,spubmedbert}` and `scripts/m3_baselines/goppi_run.py --baseline {bm25,medcpt,spubmedbert,esm2_150m}`; to re-encode from scratch, `scripts/m3_baselines/setup_inputs.py`, `bm25.py`, `encode.py --model <m> --domain {trials,goppi}` (downloads the models listed below).
- MedCPT cross-encoder (Table III, §-rows): `zsh scripts/m3_baselines/medcpt_ce_queue.sh` (runs with `HF_HUB_OFFLINE=1`, so download the model first) scores every judged validation and test pool pair with the cross-encoder in resumable blocks (`scripts/m3_baselines/medcpt_ce_score.py`, cache under `results/m3_baselines/cache/medcpt_ce_trials/`), then runs `scripts/m3_baselines/medcpt_ce_run.py`, which writes `results/m3_baselines/medcpt_ce_trec2022/` and `results/m3_baselines/medcpt_ce_trec2021cv/` through the unchanged `trials_run.py` design. Needs the inputs from `setup_inputs.py` and the model below.
- Ontology-only rows: `scripts/ontology_only/trials.py` and `scripts/ontology_only/proteins.py`, then the summary commands above.
- Ontology-guided-negative encoders (§-rows, last row of Table IV): `scripts/cdclres_fusion/gate.py`, `score_trials.py`, `score_proteins.py`, `analyze_trials.py`, `analyze_proteins.py` (the scoring steps need the encoder checkpoints, available on the same terms as the archive).
- Reviewer-requested post hoc analyses (Experiments 15–19): scripts are in `scripts/camera_ready/`; plans and compact outputs are in `results/camera_ready/`. The full-grid and negation analyses need the confirmed TREC per-pair scores; the timing and protein analyses need their documented input files and cached embeddings. Each script documents its inputs and command line.

### Confirmatory pipeline from raw data

In the order of the protocols' §6: `scripts/go_ppi_fusion_confirm/build_inputs.py` (proteins) or `scripts/trials_fusion_confirm/build_cv2021.py` (trials) → `make_pins.py` → `score.py --gate-reproduce` (gate 2) → `train.py` → `score.py` → `analyze.py`. The derived inputs these steps read (under `preprocess/`, `embedding_cache/`, `dataset/`) are listed with their sha256 in the `inputs` table of each pins file; they are rebuilt from the raw data below. `figures/fig_ontologies.py` (fig:ontologies) also reads the raw ontology files.

## Per-pair scores

Per-pair score arrays are not in this repository (about 510 MB over all analyses). They are distributed as two archives:

| Archive | Content | Size | sha256 |
|---|---|---|---|
| `ontofusion_per_pair_scores.tar` | zero-shot and φ exports of both domains, post hoc scorer scores, MPNet reproduction trees, ontology-guided-negative encoder scores; `MANIFEST.sha256` lists every member | 311,890,944 bytes | `d686fb7a1d64da259a9090f6a14ab5c25f81595ee27e6f12c5a54a8f4ebadcac` |
| `trials_fusion_confirm_20261011.tar.gz` | confirmed trials run: all trained-model and zero-shot scores, selected weights, ledgers | 196,153,495 bytes | `8fdf1c5ff2db34967e9d8017b015a3ccb0b62d93c6a2728e9cbacbd7725edba7` |

During review they are available on request through the program committee; they will be released publicly after review.

## Data sources and licences

No dataset is redistributed here. Download the raw files from their sources:

| Source | Files used | Licence |
|---|---|---|
| STRING v12.0, human (taxon 9606), https://string-db.org | `9606.protein.links.detailed.v12.0.txt.gz`, `9606.protein.info.v12.0.txt.gz`, `9606.protein.aliases.v12.0.txt.gz`, `9606.protein.sequences.v12.0.fa.gz` | CC BY 4.0 |
| Gene Ontology, https://geneontology.org | `go-basic.obo`, `goa_human.gaf.gz` (GO-BP annotations) | CC BY 4.0 |
| HuRI and Lit-BM, http://www.interactome-atlas.org | `HuRI.tsv`, `Lit-BM.tsv` | CC BY 4.0 |
| MeSH 2021 descriptors, U.S. National Library of Medicine, https://www.nlm.nih.gov/mesh | `desc2021` | NLM Terms and Conditions for MeSH (free use; acknowledge NLM; state the MeSH version) |
| TREC Clinical Trials track 2021 and 2022 (NIST), https://www.trec-cds.org | topics and relevance judgments (qrels) | NIST open data licence, https://www.nist.gov/open/license |
| ClinicalTrials.gov trial documents (the TREC-CT corpus snapshot) | trial records of the judged pools | U.S. NLM public data, ClinicalTrials.gov terms and conditions |

The pins files record the sha256 of every raw file used, so a download can be checked against them (`inputs` table).

Models are downloaded from the Hugging Face Hub under their own licences, at the revisions in `scripts/m3_baselines/common.py` (`MODELS`):

- `sentence-transformers/all-mpnet-base-v2` @ `e8c3b32edf5434bc2275fc9bab85f82640a19130` (text model of the confirmatory runs)
- `ncbi/MedCPT-Query-Encoder` @ `d83a36cc6b8e3a5c5e9d9d6ba156808c1643dcbc`, `ncbi/MedCPT-Article-Encoder` @ `d05a736da4bb84ee4057b7f7999485be6ed85465`
- `ncbi/MedCPT-Cross-Encoder` @ `71caf65d4927987813984f54c284405a13fcca49` (trial re-ranker; registered in `MODELS` by `scripts/m3_baselines/medcpt_ce_score.py`)
- `pritamdeka/S-PubMedBert-MS-MARCO` @ `96786c7024f95c5aac7f2b9a18086c7b97b23036`
- `facebook/esm2_t30_150M_UR50D` @ `a695f6045e2e32885fa60af20c13cb35398ce30c`

## Licence

Code: MIT (`LICENSE`). Third-party data and models keep their own licences.

## Citation

Anonymous authors (under review).
