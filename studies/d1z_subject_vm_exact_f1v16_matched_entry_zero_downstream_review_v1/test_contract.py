import importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location("c",HERE/"contract.py"); C=importlib.util.module_from_spec(s); s.loader.exec_module(C)

def test_exact_frozen_179_replay_and_axis_decomposition(): assert C.verify()
def test_downstream_zero_is_fixed_marginal_ordinary_not_hard_incompatibility():
 a=json.loads((HERE/"attribution.json").read_text()); f=a["final"]; assert f["rlu_or_full_count"]==4 and f["fixed_marginal_rlu_fact"]["observed_overlap"]==0 and f["fixed_marginal_rlu_fact"]["p_zero_overlap"]>0.6
def test_four_three_axis_near_misses_all_miss_fact_for_different_generic_reasons():
 a=json.loads((HERE/"attribution.json").read_text()); n=[x for x in a["final"]["near_misses"] if x["score"]==3]; assert len(n)==4 and all(x["axis_key"]=="RL-U" for x in n) and set(x["fact_failure_class"] for x in n)=={"NO_MODULATION_GATE","NO_FACT_CAUSAL_ROOT","SEPARATED_WITHOUT_CURRENT_TICK_CAUSAL_PATH"}
def test_query_supply_is_separate_sparse_composition():
 a=json.loads((HERE/"attribution.json").read_text()); assert a["final"]["query_axis_marginals"]=={"reader":1,"locus":0,"fact":6,"future":0,"downstream":0,"joint":0} and a["final"]["query_axis_score_distribution"]=={"0":71,"1":7}
def test_review_admits_design_only_not_rescue_or_new_mechanism():
 s=json.loads((HERE/"source_audit.json").read_text()); v=s["candidate_verdicts"]; assert v["more_sources_or_generation4_or_rate_tuning"]=="REJECT_RESULT_RESCUE" and v["restore_shared_rng_correlation_between_mutation_owners"]=="REJECT_IDENTIFIABILITY_REGRESSION" and v["immediate_latent_ownership_implementation"]=="DEFER_NOT_MECHANISM_ADMITTED"
