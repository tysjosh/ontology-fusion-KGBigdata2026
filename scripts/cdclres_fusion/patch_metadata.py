#!/usr/bin/env python3
"""Metadata-only correction of already written results; recomputes no metric and reads no test data.

Applies (1) the corrected negative-rule text of _inputs/arm_rules.json (the two 'both'-scope MeSH arms
were described with a spurious "other pool random 34% window" clause) to every analysis.json that
embeds it, (2) the member checkpoint list (sha256, best epoch, validation loss) to every run_info.json,
and (3) re-renders each report.md from its analysis.json. Every numeric field is checked unchanged.

POST HOC: complementarity of inference-time fusion with ontology-guided training negatives.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import (GO_ARMS, INPUTS, OUT, TRIALS_MESH_ARMS, checkpoint_records, read_json, utc,  # noqa: E402
                    write_json)
import report  # noqa: E402
import setup_inputs  # noqa: E402


def numbers(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from numbers(v, f"{path}/{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from numbers(v, f"{path}/{i}")
    elif isinstance(o, (int, float)) and not isinstance(o, bool):
        yield path, o


def main():
    rules = setup_inputs.arm_rules()
    old = read_json(INPUTS / "arm_rules.json")
    write_json(INPUTS / "arm_rules.json", rules)
    changed = {d: [a for a in rules[d] if rules[d][a] != old[d][a]] for d in rules}
    log = {"utc": utc(), "arm_rules_changed": changed, "files": []}
    targets = [OUT / "_analysis" / "trials_trec2022.json", OUT / "_analysis" / "proteins.json"] + \
        sorted(OUT.glob("*_*_*/analysis.json"))
    for p in targets:
        a = read_json(p)
        before = dict(numbers(a))
        dom = a["domain"]
        if "arm_rules" in a:
            a["arm_rules"] = rules[dom]
        if "population" in a:
            pop = a["population"]
            name = a["block"].get("arm") or pop
            if dom == "proteins" and pop == "goselected":
                name = read_json(INPUTS / "go_arm_selection.json")["selected"]
            if name in rules[dom]:
                a["rule"] = rules[dom][name]
        if dict(numbers(a)) != before:
            raise SystemExit(f"{p}: a numeric field would change")
        write_json(p, a)
        if p.name == "analysis.json":
            (p.parent / "report.md").write_text(report.render(a), encoding="utf-8")
            ri = read_json(p.parent / "run_info.json")
            pop = a["population"]
            if dom == "trials":
                members = {"meshpooled": TRIALS_MESH_ARMS, "paperf100": []}.get(pop, [pop])
            else:
                members = {"gopooled": GO_ARMS, "apub": [],
                           "goselected": [read_json(INPUTS / "go_arm_selection.json")["selected"]]}.get(pop, [pop])
            ri["checkpoints"] = checkpoint_records(dom, members)
            ri.setdefault("metadata_patches", []).append({"utc": log["utc"], "script": "patch_metadata.py",
                                                         "what": "rule text and checkpoint list; no metric recomputed"})
            write_json(p.parent / "run_info.json", ri)
        log["files"].append(str(p.relative_to(OUT)))
    write_json(OUT / "_logs" / "patch_metadata.json", log)
    print(json.dumps({"arm_rules_changed": changed, "n_files": len(log["files"])}))


if __name__ == "__main__":
    main()
