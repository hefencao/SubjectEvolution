from pathlib import Path
from se.experiments import subject_vm_layered_control_identifiability as ci0

def test_ci0_parameters_are_frozen():
    ci0.Parameters().validate()
    assert ci0.ARMS == ("intact", "causal-recall-cut")

def test_ci0_assessor_rejects_unpaired_control_effect():
    rows=[]
    for rec in ci0.RECODINGS:
      for world in ci0.WORLDS:
        for arm in ci0.ARMS:
          cut=arm=="causal-recall-cut"
          rows.append({"world":world,"recoding":rec,"arm":arm,"causal_combined_alignment":0.0 if cut else 0.5,
            "paired":{"effect":0.0 if cut else 0.25,"action_equal_fraction":1.0,"contained_equal_fraction":1.0},
            "training":{"microstep_exact":True,"pre_delayed_write_exact":True}})
    assert ci0.assess_source(rows)["supported"]
    rows[1]["paired"]["effect"]=1/24
    assert not ci0.assess_source(rows)["supported"]
