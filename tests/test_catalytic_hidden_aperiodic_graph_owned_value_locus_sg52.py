from dataclasses import asdict
from pathlib import Path
import json
import numpy as np

from se.experiments import catalytic_hidden_aperiodic_graph_owned_value_locus_sg52 as e
from se.experiments import catalytic_feedback_network_incubation_f1_within_world_selection as shared
from se.experiments.catalytic_feedback_network_incubation_f1_context_reversal import _parameters
from se.runtime.sim import Simulation


def test_sg52f_route_is_value_owner_realign_not_broad_f1_trait():
    e.Parameters().validate()
    a=e.route_audit()
    assert a['sg52e_stable_broad_structure_trait_identified'] is False
    assert a['broad_f1_structure_used_as_value_genotype'] is False
    assert a['designer_good_bad_fact_signs'] is False
    assert a['objective_fact_nodes'] == list(range(8,29))
    assert a['generic_topology_mutation_families'] == ['node_modulation_gate']


def test_sg52f_config_mutates_only_modulation_and_covers_all_objective_facts(tmp_path):
    p=e.Parameters(); p.validate()
    cfg=e._configured(shared._formal_cfg,seed=52401,p=p,recoding='rest-contained')
    topo=cfg.subject_vm.topology_evolution
    assert topo.enabled and topo.mutation_probability == 0.75 and topo.node_modulation_probability == 0.65
    for name in ('node_expression_probability','node_operator_probability','node_phase_probability','node_input_probability','node_output_probability','node_retention_probability','edge_expression_probability','edge_routing_probability','edge_parameter_probability'):
        assert getattr(topo,name) == 0.0
    assert cfg.policy.mutation_probability == 0.0
    assert cfg.subject_vm.feedback_ingress.evolution.enabled is False
    assert cfg.subject_vm.feedback_plasticity.evolution.enabled is False
    assert cfg.subject_vm.feedback_ingress.max_ingress_paths == 21
    assert cfg.subject_vm.total_node_capacity == 32
    assert cfg.subject_vm.topology_evolution.max_expressed_edges == 0

    sim=Simulation(cfg,tmp_path/'runtime',backend='cpu')
    rows=np.flatnonzero(sim.entities.alive).astype(np.int32)[:2]
    audit=e._install_neutral_value_graph(sim,rows)
    assert audit['founder_value_exact_neutral'] is True
    assert audit['fact_ports_positional_complete'] is True
    s=sim.subject_vm.storage
    assert s is not None
    assert np.all(s.node_output_port[rows][:,e.ACTION_NODES] == np.arange(8,dtype=np.int16)[None,:])
    assert np.all(s.node_feedback_port[rows][:,e.FACT_NODES] == np.arange(8,29,dtype=np.int16)[None,:])
    assert np.all(s.node_modulation_gate[rows][:,e.FACT_NODES] == 0.0)


def test_sg52f_assembler_has_no_posthoc_selection_gate(tmp_path):
    p=e.Parameters(); rd=tmp_path/'records'; rd.mkdir()
    for seed in p.seeds:
        for recoding in p.recodings:
            row={
                'schema':e.RECORD_SCHEMA,'seed':seed,'recoding':recoding,
                'hard_mechanism_gate':{'a':True},
                'topology_evolution_accounting':{'node_modulation_mutations':1},
                'final_intact_value_locus':{'subjects_with_nonzero_fact_gate':1},
                'final_write_cut_value_locus':{'subjects_with_nonzero_fact_gate':0},
            }
            (rd/f'{seed}__{recoding}.json').write_text(json.dumps(row))
    out=tmp_path/'report.json'; r=e.assemble_development(record_dir=rd,output=out,p=p)
    assert r['status']=='DEVELOPMENT-GRAPH-OWNED-VALUE-LOCUS-BRIDGE-COMPLETE'
    assert r['selection_authorized_by_this_report'] is False
    assert r['record_count']==4
