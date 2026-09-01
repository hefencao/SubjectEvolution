"""Independent raw-only assessor for the frozen static-preconditioned natural mediation panel."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from natural_contract import PAIR_SPECS, RESULT_ROOT, assemble_panel, assess_pair, canonical_sha256


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser=argparse.ArgumentParser()
    parser.add_argument("--result-root",type=Path,default=RESULT_ROOT)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    root=args.result_root.resolve()
    pairs=[]
    raw_manifest=[]
    for spec in PAIR_SPECS:
        pair_id=str(spec["pair_id"]); pair_dir=root/f"pair_{pair_id}"
        if not pair_dir.is_dir(): raise RuntimeError(f"missing final pair: {pair_id}")
        for condition in ("intact","source_recall_match_neural_cut"):
            path=pair_dir/condition/"arm_report.json"
            if not path.is_file(): raise RuntimeError(f"missing arm report: {path}")
            raw_manifest.append({"path":str(path),"sha256":file_sha256(path)})
        intact=json.loads((pair_dir/"intact"/"arm_report.json").read_text(encoding="utf-8"))
        cut=json.loads((pair_dir/"source_recall_match_neural_cut"/"arm_report.json").read_text(encoding="utf-8"))
        pairs.append(assess_pair(intact,cut))
    panel=assemble_panel(pairs)
    unsigned={**panel,"raw_arm_manifest":raw_manifest,"independent_raw_only_assessment":True}
    report={**unsigned,"canonical_sha256":canonical_sha256(unsigned)}
    output=(args.output or (root/"panel_report.json")).resolve()
    if output.exists(): raise FileExistsError("single-use panel assessment output already exists")
    output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"output":str(output),"canonical_sha256":report["canonical_sha256"]}))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
