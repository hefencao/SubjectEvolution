from dataclasses import replace
from pathlib import Path
import json

import numpy as np

from se.cfg import load_config
from se.runtime.sim import Simulation
from se.experiments.subject_vm_de_novo_static_value_selection_g3 import _alive_rows
from se.experiments.subject_vm_denovo_context_joint_value_formation_sg19 import (
    Parameters, _configured, _configure_graph, _controlled_health, assess_source,
    ACQ_READOUT_NODE, REP_READOUT_NODE, DISTRACTOR_NODE, ACQ_EDGE, REP_EDGE,
)


def test_sg19_de_novo_graph_starts_neutral_and_only_modulation_birth_mutation_is_enabled(tmp_path: Path) -> None:
    p = Parameters(seeds=(29001,)); p.validate()
    cfg = _configured(29001, p, evolve_readout=True)
    topo = cfg.subject_vm.topology_evolution
    assert topo.enabled and topo.mutation_probability == 1.0 and topo.node_modulation_probability == 1.0
    assert topo.node_expression_probability == 0.0 and topo.node_operator_probability == 0.0
    assert topo.node_input_probability == 0.0 and topo.node_output_probability == 0.0
    assert topo.edge_expression_probability == 0.0 and topo.edge_routing_probability == 0.0 and topo.edge_parameter_probability == 0.0
    sim = Simulation(cfg, tmp_path / "sg19-neutral", backend="cpu")
    rows = _alive_rows(sim); _configure_graph(sim, rows, p, controlled_value=False)
    s = sim.subject_vm.storage; assert s is not None
    assert np.all(s.node_modulation_gate[rows[:, None], np.asarray([ACQ_READOUT_NODE, REP_READOUT_NODE, DISTRACTOR_NODE])] == 0.0)
    assert np.all(s.edge_forward_gate[rows[:, None], np.asarray([ACQ_EDGE, REP_EDGE])] == 0.0)
    assert np.all(s.edge_learned_forward_gate_delta[rows[:, None], np.asarray([ACQ_EDGE, REP_EDGE])] == 0.0)


def test_sg19_controlled_health_and_joint_selection_are_separate_gates() -> None:
    def arm(controlled: bool, cut: bool, acq_delta: float, rep_delta: float, acq_success: int, births: int, ap: float, rp: float, joint: float):
        supply = {"count": 20, "positive": 10, "negative": 10, "zero": 0, "positive_fraction_nonzero": 0.5, "mean": 0.0}
        final_a = {"count": 40, "positive": int(40*ap), "negative": 40-int(40*ap), "zero": 0, "positive_fraction_nonzero": ap, "mean": 0.0}
        final_r = {"count": 40, "positive": int(40*rp), "negative": 40-int(40*rp), "zero": 0, "positive_fraction_nonzero": rp, "mean": 0.0}
        j = {"alive":40,"both_nonzero":20,"joint_positive":int(20*joint),"joint_positive_fraction_of_both_nonzero":joint,"joint_positive_fraction_all_alive":joint/2,"joint_nonzero_lineage_count":8,"joint_positive_lineage_count":6}
        return {
            "controlled_value":controlled,"write_cut":cut,"resource_schedule_exact_every_tick":True,"off_season_reproduce_attempts":0,
            "acquisition_harvest_successes":acq_success,"total_births":births,
            "final_mean_acquisition_edge_delta":acq_delta,"final_mean_reproduction_edge_delta":rep_delta,
            "neutral_parent_acquisition_mutation_supply":supply,"neutral_parent_reproduction_mutation_supply":supply,
            "final_acquisition_readout":final_a,"final_reproduction_readout":final_r,"final_joint_readout":j,
            "final_mean_acquisition_edge_delta_given_positive_value":max(acq_delta,0),"final_mean_reproduction_edge_delta_given_positive_value":max(rep_delta,0),
        }
    arms = {
        "controlled-value-intact": arm(True,False,1.0,0.5,100,100,0.5,0.5,0.5),
        "controlled-value-write-cut": arm(True,True,0.0,0.0,20,20,0.5,0.5,0.5),
        "de-novo-intact": arm(False,False,1.0,0.5,80,80,0.9,0.9,0.8),
        "de-novo-write-cut": arm(False,True,0.0,0.0,30,30,0.5,0.5,0.2),
    }
    assert _controlled_health(arms)["qualified"]
    q = {
        "minimum_mutation_supply_per_locus":16,"minimum_each_sign_per_locus":5,
        "minimum_final_acquisition_positive_fraction":0.85,"minimum_final_reproduction_positive_fraction":0.85,
        "minimum_positive_enrichment_per_locus":0.25,"minimum_learning_specific_enrichment_gap_per_locus":0.2,
        "minimum_joint_nonzero_survivors":10,"minimum_joint_positive_survivors":10,"minimum_joint_positive_lineages":4,
        "minimum_joint_positive_fraction_of_both_nonzero":0.7,"minimum_joint_positive_fraction_all_alive_gap_over_cut":0.2,
    }
    result = assess_source(seed=1, arms=arms, qualification=q)
    assert result["selection_qualified"] is True


def test_sg19_formal_exposure_status_is_distinct_from_selection_failure(tmp_path: Path) -> None:
    from se.experiments.subject_vm_denovo_context_joint_value_formation_sg19 import assemble_formal, TARGET_SCHEMA, SOURCE_SCHEMA
    # Minimal valid source uses synthetic arm structure from the previous unit test style.
    supply = {"count":1,"positive":1,"negative":0,"zero":0,"positive_fraction_nonzero":1.0,"mean":1.0}
    final = {"count":4,"positive":4,"negative":0,"zero":0,"positive_fraction_nonzero":1.0,"mean":1.0}
    joint = {"alive":4,"both_nonzero":1,"joint_positive":1,"joint_positive_fraction_of_both_nonzero":1.0,"joint_positive_fraction_all_alive":0.25,"joint_positive_lineage_count":1,"joint_nonzero_lineage_count":1}
    def mk(controlled, cut):
        return {
            "resource_schedule_exact_every_tick":True,"off_season_reproduce_attempts":0,"acquisition_harvest_successes":10 if not cut else 1,"total_births":10 if not cut else 1,
            "final_mean_acquisition_edge_delta":1.0 if not cut else 0.0,"final_mean_reproduction_edge_delta":1.0 if not cut else 0.0,
            "useful_neutral_parent_acquisition_mutation_supply":supply,"useful_neutral_parent_reproduction_mutation_supply":supply,
            "neutral_parent_acquisition_mutation_supply":supply,"neutral_parent_reproduction_mutation_supply":supply,
            "joint_forming_second_locus_mutation_supply":supply,"final_acquisition_readout":final,"final_reproduction_readout":final,"final_joint_readout":joint,
        }
    arms={"controlled-value-intact":mk(True,False),"controlled-value-write-cut":mk(True,True),"de-novo-intact":mk(False,False),"de-novo-write-cut":mk(False,True)}
    source_dir=tmp_path/'sources'; source_dir.mkdir(); (source_dir/'source_1.json').write_text(json.dumps({"schema":SOURCE_SCHEMA,"seed":1,"arms":arms}))
    target={"schema":TARGET_SCHEMA,"formal_seeds":[1],"qualification":{
        "required_controlled_health_sources":1,"minimum_acquisition_mutation_supply_total":1,"minimum_acquisition_each_sign":0,
        "minimum_final_acquisition_positive_fraction":0.5,"minimum_acquisition_positive_enrichment":-1.0,"minimum_acquisition_learning_specific_gap":-1.0,
        "minimum_joint_forming_mutation_supply_total":10,"minimum_joint_forming_each_sign":1,"minimum_final_joint_nonzero_survivors_total":1,
        "minimum_final_joint_positive_fraction":0.5,"minimum_joint_positive_enrichment_over_supply":-1.0,"minimum_joint_positive_fraction_gap_over_write_cut":-1.0,"minimum_joint_positive_lineages_total":1}}
    result=assemble_formal(target=target,source_dir=source_dir,output=tmp_path/'r.json',assessment_output=tmp_path/'a.json')
    assert result['status']=='INCONCLUSIVE-JOINT-MUTATION-EXPOSURE'
