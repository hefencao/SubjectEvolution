from pathlib import Path
import numpy as np
from se.experiments import subject_vm_prediction_ordinary_experience_poe0 as oe0
from se.policy import Action

def test_pred_oe0_target_keeps_scope_bounded():
    target=oe0.target_payload()
    assert target["development_seeds"] == [70101,70102,70103,70104]
    assert target["diagnostic_seed_family_excluded"] == "699xx"
    text=" ".join(target["stop_conditions"])
    assert "new selector" in text and "TOPO-T0" in text
    assert target["formal_evidence"] is False

def test_pred_oe0_assessor_distinguishes_exposure_from_learning():
    p=oe0.Parameters(); base={
      "resource_schedule_exact_every_tick":True,"action_counts":[10]*len(Action),"founder_survivors":p.founders,
      "target_nonzero_founder_rows":{name:p.founders for _,_,name,_ in oe0.TARGETS},
      "late_mse":{name:0.5 for _,_,name,_ in oe0.TARGETS},
      "projection_means":{"harvest_resource0":0.2,"share_resource0":-0.2,"reproduce_energy_cost":0.3},
      "action_stream_sha256":"a","realized_fact_stream_sha256":"b","ordinary_world_tick_stream_sha256":"c","final_world_state_sha256":"d"
    }
    cut={**base,"late_mse":{name:1.0 for _,_,name,_ in oe0.TARGETS},"projection_means":{name:0.0 for _,_,name,_ in oe0.TARGETS}}
    result=oe0.assess_record({"intact":base,"binding_write_cut":cut})
    assert result["supported"]
    weak={**base,"target_nonzero_founder_rows":{**base["target_nonzero_founder_rows"],"reproduce_energy_cost":0}}
    result2=oe0.assess_record({"intact":weak,"binding_write_cut":cut})
    assert result2["status"] == "INCONCLUSIVE_EFFECTIVE_EXPOSURE"
