from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
REVIEW_PATH=Path(__file__).with_name("review.json")

def _sha(path: Path)->str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def _canonical(payload: dict)->str:
    body=dict(payload); body.pop("review_canonical_sha256",None)
    return hashlib.sha256(json.dumps(body,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()

def audit()->dict:
    review=json.loads(REVIEW_PATH.read_text(encoding="utf-8"))
    for rel, expected in review["source_contract"]["source_shas"].items():
        assert _sha(ROOT/rel)==expected, rel
    mediator=(ROOT/"src/se/runtime/entity_targeted_movement.py").read_text(encoding="utf-8")
    sim=(ROOT/"src/se/runtime/sim.py").read_text(encoding="utf-8")
    intents=(ROOT/"src/se/intents.py").read_text(encoding="utf-8")
    assert "replace(intents, direction_x=out_x, direction_y=out_y)" in mediator
    assert "_, mediated, plan = mediate_current_observed_entity_targeted_move_social(" in mediator
    assert "return mediated" in mediator
    assert "resolutions = mediate_simulation_current_observed_entity_targeted_move_social(self, active, info, intents, resolutions, stats)" in sim
    assert "ent.vx[movers] = intents.direction_x[movable_rows] * speed" in sim
    assert "ent.vy[movers] = intents.direction_y[movable_rows] * speed" in sim
    assert "if candidate_action != int(policy_intents.action[position]):" in intents
    assert _canonical(review)==review["review_canonical_sha256"]
    return review

def main()->None:
    p=argparse.ArgumentParser(); p.add_argument("--check",action="store_true"); p.parse_args()
    r=audit(); print(json.dumps({"classification":r["classification"],"review_canonical_sha256":r["review_canonical_sha256"],"simulation_runs":0,"simulation_step_calls":0},ensure_ascii=False))
if __name__=="__main__": main()
