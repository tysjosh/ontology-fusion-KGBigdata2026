#!/bin/zsh
# Sequential MPS encode queue for the M3 post hoc baselines (never two MPS jobs at once).
# Label-free: only texts and sequences are read. Order follows the run plan (f.1).
# Each encode runs in short resumable chunks (--max-blocks): a fresh process per chunk returns the
# MPS memory that otherwise grows into swap on this 8 GB machine.
set -u
cd "$(dirname "$0")/../.."
export PYTHONHASHSEED=0 TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1
PY=.venv/bin/python
L=results/m3_baselines/logs
E=scripts/m3_baselines/encode.py

run() {  # run <log> <args...>: repeat until the encode finishes (exit 10 = paused, resume)
  local log=$1; shift
  while true; do
    $PY $E "$@" --max-blocks 3 >> $log 2>&1
    rc=$?
    [ $rc -eq 10 ] || return $rc
  done
}

echo "[$(date -u +%FT%TZ)] queue start"
run $L/encode_medcpt_trials.log --model medcpt --domain trials || echo "medcpt trials FAILED"
if [ -f results/m3_baselines/cache/esm2_150m_goppi/timing.json ] || $PY $E --model esm2_150m --domain goppi --timing-only > $L/esm2_150m_timing.log 2>&1; then
  if $PY -c "import json,sys; sys.exit(0 if json.load(open('results/m3_baselines/cache/esm2_150m_goppi/timing.json'))['pass'] else 3)"; then
    run $L/encode_esm2_150m_goppi.log --model esm2_150m --domain goppi || echo "esm2_150m FAILED"
  else
    echo "[$(date -u +%FT%TZ)] ESM-2 150M timing gate failed: falling back to 35M"
    run $L/encode_esm2_35m_goppi.log --model esm2_35m --domain goppi || echo "esm2_35m FAILED"
  fi
else
  echo "[$(date -u +%FT%TZ)] ESM-2 150M timing gate failed: falling back to 35M"
  run $L/encode_esm2_35m_goppi.log --model esm2_35m --domain goppi || echo "esm2_35m FAILED"
fi
run $L/encode_spubmedbert_trials.log --model spubmedbert --domain trials || echo "spubmedbert trials FAILED"
run $L/encode_medcpt_goppi.log --model medcpt --domain goppi || echo "medcpt goppi FAILED"
echo "[$(date -u +%FT%TZ)] queue done"
