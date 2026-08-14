from se.experiments.subject_vm_joint_value_mutation_load_sg20 import ARMS, Parameters, _configured, _configure_graph, EPS
from se.experiments.subject_vm_context_conditioned_joint_opportunity_sg18 import ACQ_READOUT_NODE, REP_READOUT_NODE, DISTRACTOR_NODE
from se.experiments.subject_vm_de_novo_static_value_selection_g3 import _alive_rows
from se.runtime.sim import Simulation
from pathlib import Path


def test_sg20_uses_exact_on_off_mutation_contrast_and_joint_positive_founders(tmp_path: Path):
    p=Parameters(seeds=(30001,)); p.validate()
    off=_configured(30001,p,evolve_readout=False)
    on=_configured(30001,p,evolve_readout=True)
    assert off.subject_vm.topology_evolution.mutation_probability == 0.0
    assert on.subject_vm.topology_evolution.mutation_probability == 1.0
    assert on.subject_vm.topology_evolution.node_modulation_probability == 1.0
    sim=Simulation(on,tmp_path/'x',backend='cpu'); rows=_alive_rows(sim); _configure_graph(sim,rows,p,controlled_value=True)
    s=sim.subject_vm.storage; assert s is not None
    assert (s.node_modulation_gate[rows,ACQ_READOUT_NODE] > EPS).all()
    assert (s.node_modulation_gate[rows,REP_READOUT_NODE] > EPS).all()
    assert (abs(s.node_modulation_gate[rows,DISTRACTOR_NODE]) <= EPS).all()


def test_sg20_has_no_rate_tuning_arm():
    assert ARMS == (
        'joint-positive-no-mutation',
        'joint-positive-every-birth-mutation',
        'joint-positive-every-birth-mutation-write-cut',
    )


def test_sg20_formal_gate_requires_substantial_collapse():
    import json
    t=json.loads(open('protocols/targets/subject_vm_joint_value_mutation_load_sg20_v1.json').read())
    q=t['qualification']
    assert q['minimum_joint_fraction_drop_for_sufficient_load'] == 0.20
    assert q['maximum_mutation_joint_fraction_for_sufficient_load'] == 0.80
    assert q['minimum_useful_mutation_events'] >= 200
