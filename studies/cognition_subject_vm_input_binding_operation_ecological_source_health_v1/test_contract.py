from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import contract


def test_fixed_fresh_family_and_realistic_budget():
    assert contract.SOURCE_SEEDS == tuple(range(423101,423133))
    assert contract.SOURCE_BUDGETS == tuple([53]*12+[52]*20)
    assert sum(contract.SOURCE_BUDGETS)==1676 and contract.LINEAGES_PER_SOURCE==24

def test_identity_ranges_are_bijective_and_bounded():
    founders=[contract.founder_identity(s,l) for s in contract.SOURCE_SEEDS for l in range(contract.LINEAGES_PER_SOURCE)]
    descendants=[contract.descendant_identity(s,i) for s in contract.SOURCE_SEEDS for i in range(contract.source_budget(s))]
    assert len(founders)==len(set(founders))==768
    assert len(descendants)==len(set(descendants))==1676
    assert founders[0]==(423400001,423500001) and founders[-1]==(423400768,423500768)
    assert descendants[0]==(423600001,423700001) and descendants[-1]==(423601676,423701676)

def test_production_profile_is_exact_operations_ecological_owner():
    cfg=contract.ecological_config(); t=cfg.topology_evolution
    assert t.mutation_probability==0.01 and t.node_input_probability==0.65 and t.node_input_presence_probability==0.65
    assert cfg.node_local_mutation_linkage.enabled

def test_lineage_schedule_never_uses_outcome_to_choose_parent():
    for seed in contract.SOURCE_SEEDS:
        n=contract.source_budget(seed)
        assert [contract.lineage_for_opportunity(i) for i in range(n)] == [i%24 for i in range(n)]
        assert max(contract.generation_for_opportunity(i) for i in range(n))==3

def test_single_birth_mechanics_record_operation_accounting_without_simulation():
    rt=contract.founder_runtime(423101,0)
    eid,sid=contract.descendant_identity(423101,0)
    rec,nxt=contract.birth_record(rt,child_entity=eid,child_subject=sid)
    assert rec['node_input_mutations']<=1 and rec['node_host_count']<=1
    assert isinstance(rec['input_operation_gate_activity'],bool)
    assert nxt.storage is not None and int(nxt.storage.owner_entity_id[0])==eid

def test_target_contract_and_result_root_boundary():
    assert contract.TOTAL_BIRTHS==1676
    assert contract.PROFILE_REFERENCE_SOURCE_SUPPORT_5PCT_FLOOR==7
    assert not contract.RESULT_ROOT.exists()
    target=contract.STUDY/'target.json'
    if target.exists():
        verified=contract.verify_target(target=target)
        assert verified['source_count']==32 and verified['fixed_births']==1676
