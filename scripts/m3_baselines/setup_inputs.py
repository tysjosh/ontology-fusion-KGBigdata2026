#!/usr/bin/env python3
"""Step 0 (POST HOC M3 baselines): gather read-only inputs under results/m3_baselines/_inputs/.

Copies the stored trials score export (zero-shot model only) and analysis files, downloads the
protein score groups (phis + zero-shot + selected_w), the masked MPNet chunks, the STRING v12
human sequences and the pinned encoder snapshots. Never writes outside results/m3_baselines/
(except the Hugging Face cache).
"""
from __future__ import annotations

import gzip
import json
import os
import shutil
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import GOPPI_GROUPS, GOPPI_IN, INPUTS, MODELS, TRIALS_GROUPS, TRIALS_IN, sha256_file, write_json, utc  # noqa: E402

def cp(src, dst):
    """Copy a file (replacing a read-only earlier copy); data are never modified."""
    dst = Path(dst)
    if dst.exists():
        dst.chmod(0o644)
        dst.unlink()
    shutil.copyfile(src, dst)


SCORE_REPO = os.environ.get("ONTOFUSION_SCORE_REPO", "ANONYMIZED/score-archive")
TAR_SRC = Path("/tmp/trials_tar/x/results/trials_fusion_confirm")
TAR_SHA = "8fdf1c5ff2db34967e9d8017b015a3ccb0b62d93c6a2728e9cbacbd7725edba7"
TREC22_SHA = "9a0936432393181ee0cca7e8d7ae5dfe9a537d8a5dbe276038394c21d368d5e4"
STRING_FA = "https://stringdb-downloads.org/download/protein.sequences.v12.0/9606.protein.sequences.v12.0.fa.gz"


def trials():
    if not TAR_SRC.exists():
        from huggingface_hub import hf_hub_download
        import tarfile
        p = hf_hub_download(SCORE_REPO, "results/trials_fusion_confirm_return/"
                            "trials_fusion_confirm_20261011.tar.gz", repo_type="dataset")
        if sha256_file(p) != TAR_SHA:
            raise SystemExit("trials tarball sha256 mismatch")
        Path("/tmp/trials_tar/x").mkdir(parents=True, exist_ok=True)
        with tarfile.open(p) as t:
            t.extractall("/tmp/trials_tar/x")
    for g in TRIALS_GROUPS:
        d = TRIALS_IN / "scores" / g
        d.mkdir(parents=True, exist_ok=True)
        for f in ("zeroshot.npz", "selected_w.json"):
            cp(TAR_SRC / "scores" / g / f, d / f)
    for f in ("pins_r2.json", "analysis.json"):
        cp(TAR_SRC / f, TRIALS_IN / f)
    cp(TAR_SRC / "scores" / "score_manifest.json", TRIALS_IN / "scores" / "score_manifest.json")


def goppi():
    from huggingface_hub import hf_hub_download
    rev = "main"
    for g in GOPPI_GROUPS:
        d = GOPPI_IN / "scores" / g
        d.mkdir(parents=True, exist_ok=True)
        p = hf_hub_download(SCORE_REPO, f"results/go_ppi_fusion_confirm/scores/{g}/selected_w.json",
                            repo_type="dataset", revision=rev)
        cp(p, d / "selected_w.json")
        files = json.loads(Path(p).read_text())["files"]
        for f in [f"phis_{x}.npz" for x in files] + ["zeroshot.npz"]:
            p = hf_hub_download(SCORE_REPO, f"results/go_ppi_fusion_confirm/scores/{g}/{f}",
                                repo_type="dataset", revision=rev)
            cp(p, d / f)
    p = hf_hub_download(SCORE_REPO, "results/go_ppi_fusion_confirm/scores/score_manifest.json",
                        repo_type="dataset", revision=rev)
    cp(p, GOPPI_IN / "scores" / "score_manifest.json")
    from huggingface_hub import list_repo_files
    ch = [f for f in list_repo_files(SCORE_REPO, repo_type="dataset")
          if f.startswith("results/go_ppi_fusion_confirm/prepared_embeddings/go_ppi_masked/")]
    cd = GOPPI_IN / "mpnet_masked_chunks"
    cd.mkdir(parents=True, exist_ok=True)
    for f in ch:
        p = hf_hub_download(SCORE_REPO, f, repo_type="dataset", revision=rev)
        cp(p, cd / Path(f).name)
    fa = GOPPI_IN / "9606.protein.sequences.v12.0.fa.gz"
    if not fa.exists():
        urllib.request.urlretrieve(STRING_FA, fa)
    with gzip.open(fa, "rt") as fh:
        n = sum(1 for line in fh if line.startswith(">"))
    return {"string_fasta_sha256": sha256_file(fa), "string_fasta_records": n, "mpnet_chunks": len(ch)}


def literature():
    d = INPUTS / "literature"
    d.mkdir(parents=True, exist_ok=True)
    out = {}
    for src, sha in (("/tmp/trec22.pdf", TREC22_SHA), ("/tmp/kusa.pdf", None)):
        if Path(src).exists():
            got = sha256_file(src)
            if sha and got != sha:
                raise SystemExit(f"{src} sha256 mismatch")
            cp(src, d / Path(src).name)
            out[Path(src).name] = got
    return out


def models():
    from huggingface_hub import snapshot_download
    out = {}
    for k, (repo, rev) in MODELS.items():
        if k == "mpnet":   # MPNet scores are read from the stored export; no model needed
            continue
        allow = ["*.json", "*.txt", "model.safetensors"]
        if k == "spubmedbert":   # no safetensors in this repo
            allow = ["*.json", "*.txt", "pytorch_model.bin"]
        p = snapshot_download(repo, revision=rev, allow_patterns=allow)
        out[k] = {"repo": repo, "revision": rev, "path": p}
    return out


if __name__ == "__main__":
    info = {"created_utc": utc()}
    if "--models-only" not in sys.argv:
        trials()
        info["goppi"] = goppi()
        info["literature"] = literature()
    info["models"] = models()
    write_json(INPUTS / "setup_info.json", info)
    print(json.dumps(info, indent=2))
