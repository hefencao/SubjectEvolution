"""Contract for v0.454 exact matched-entry downstream composition review."""
from pathlib import Path
import hashlib,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ATTR=HERE/"attribution.json"
AUDIT=HERE/"source_audit.json"

def _json(p): return json.loads(Path(p).read_text())
def file_sha256(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def canonical_sha256(v): return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()

def verify():
 a=_json(ATTR); s=_json(AUDIT)
 assert all(x["exact"] for x in a["formal_digest_exact"].values()) and len(a["formal_digest_exact"])==8
 assert a["generations"]["3"]["axis_combinations"]=={"----":1794,"--F-":218,"R---":30,"R-F-":2,"RL-U":4}
 assert a["generations"]["3"]["query_axis_combinations"]=={"----":71,"--F-":6,"R---":1}
 assert a["final"]["marginals"]=={"query":78,"reader":36,"locus":4,"fact":220,"future":4,"downstream":0,"joint":0}
 assert a["final"]["query_axis_score_distribution"]=={"0":71,"1":7}
 assert abs(a["final"]["fixed_marginal_rlu_fact"]["p_zero_overlap"]-0.6345000257493687)<1e-15
 assert [x["fact_failure_class"] for x in a["final"]["near_misses"] if x["score"]==3]==["NO_MODULATION_GATE","NO_FACT_CAUSAL_ROOT","SEPARATED_WITHOUT_CURRENT_TICK_CAUSAL_PATH","NO_FACT_CAUSAL_ROOT"]
 assert s["attribution_file_sha256"]==file_sha256(ATTR) and s["attribution_canonical_sha256"]==canonical_sha256(a)
 u=dict(s); got=u.pop("summary_sha256"); assert got==canonical_sha256(u)
 life=(ROOT/"src/se/subject_vm/lifecycle.py").read_text(); fp=(ROOT/"src/se/subject_vm/feedback_plasticity.py").read_text()
 for token in ["_draw(seed, 91)","_draw(seed, 601)","_draw(seed, 117)","_draw(seed, 61)","_draw(seed, 102, namespace=namespace)","_MUTATION_NAMESPACE_FEEDBACK_PLASTICITY"]: assert token in life
 assert "if int(storage.edge_delay[row, edge]) != 0:" in fp
 assert s["candidate_verdicts"]["generic_structural_node_gene_linkage_and_recombination_evolvability_design_review"]=="ADMIT_DESIGN_REVIEW_ONLY"
 assert s["next_gate"]["shared_runtime_change_admitted_now"] is s["next_gate"]["recombination_admitted_now"] is s["next_gate"]["latent_ownership_admitted_now"] is False
 return True
