#!/bin/zsh
# MedCPT cross-encoder scoring of the TREC-CT pools (POST HOC M3, P1-2b), then the unchanged M3 trials runner.
# Scoring runs in resumable chunks: a fresh process per chunk returns MPS memory on this 8 GB machine.
set -u
cd "$(dirname "$0")/../.."
export PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1
PY=.venv/bin/python
L=results/m3_baselines/logs
mkdir -p $L
echo "[$(date -u +%FT%TZ)] queue start"
while true; do
  $PY scripts/m3_baselines/medcpt_ce_score.py --max-blocks 10 >> $L/score_medcpt_ce_trials.log 2>&1
  rc=$?
  [ $rc -eq 10 ] || break
done
if [ $rc -ne 0 ]; then echo "[$(date -u +%FT%TZ)] scoring FAILED rc=$rc"; exit $rc; fi
echo "[$(date -u +%FT%TZ)] scoring done"
$PY scripts/m3_baselines/medcpt_ce_run.py > $L/run_medcpt_ce_trials.log 2>&1
echo "[$(date -u +%FT%TZ)] runner rc=$?"
