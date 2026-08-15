"""SG-48: F1-local common-garden Thought-dependent learning-capacity variation.

SG-47 did not transfer SG-46's 13-node attribution structures into the F1
8-node recurrent scaffold.  Before any further ecological-selection claim we
therefore test whether F1's *own* outcome-free heritable standing variation
maps to non-trivial Thought-dependent lifetime adaptation capacity.

The hidden paired context reversal is used only as a common-garden phenotype
assay.  Capacity is observer-only and never enters policy, feedback, birth,
death, mutation or fitness.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import validate_config
from ..runtime.sim import Simulation
from ..subject_vm import SubjectVMFeedbackPlasticityEvolutionConfig
from . import catalytic_feedback_network_incubation_f1 as f1
from . import catalytic_feedback_network_incubation_f1_context_reversal as f1cr
from . import catalytic_feedback_network_incubation_f1_within_world_selection as f1_shared
from . import subject_vm_thought_attribution_catalytic_selection_bridge_sg47 as sg47
from .subject_vm_short_paired_study import _canonical_sha256, _write_json

STAGE = "SG-48"
RECORD_SCHEMA = "se-subject-vm-f1-local-thought-learning-capacity-sg48-record-v1"
DEVELOPMENT_SCHEMA = "se-subject-vm-f1-local-thought-learning-capacity-sg48-development-v1"
ROUTE_AUDIT_SCHEMA = "se-subject-vm-f1-local-thought-learning-capacity-route-audit-sg48-v1"
DEVELOPMENT_SOURCES = (
    (48001, 48101),
    (48002, 48102),
)
THOUGHT_MODES = sg47.THOUGHT_MODES
VARIANT_COUNT = 4
CONTEXT_CYCLES = 128


@dataclass(frozen=True)
class Parameters:
    sources: tuple[tuple[int, int], ...] = DEVELOPMENT_SOURCES
    variant_count: int = VARIANT_COUNT
    cycles: int = CONTEXT_CYCLES
    population_scale: int = 1
    experience_density: int = 2
    thought_capacity: int = 16
    thought_retention_ticks: int = 8
    token_port: int = 0

    def validate(self) -> None:
        if self.sources != DEVELOPMENT_SOURCES:
            raise ValueError("SG-48 development source/evaluation seeds changed")
        if (self.variant_count, self.cycles, self.population_scale, self.experience_density) != (4, 128, 1, 2):
            raise ValueError("SG-48 common-garden scale changed")
        if (self.thought_capacity, self.thought_retention_ticks, self.token_port) != (16, 8, 0):
            raise ValueError("SG-48 ThoughtEvent contract changed")
        if set(sum((list(pair) for pair in self.sources), [])) & set(sg47.DEVELOPMENT_SEEDS):
            raise ValueError("SG-48 seeds overlap SG-47 development")


def _structure_sha(structure: dict[str, np.ndarray]) -> str:
    h = hashlib.sha256()
    for name in sorted(structure):
        value = np.ascontiguousarray(structure[name])
        h.update(name.encode("utf-8")); h.update(str(value.dtype).encode("ascii")); h.update(str(value.shape).encode("ascii")); h.update(value.tobytes())
    return h.hexdigest()


def _copy_structure_dict(structure: dict[str, np.ndarray], storage, rows: np.ndarray) -> None:
    names = storage.structural_array_names()
    if tuple(structure) != names:
        raise RuntimeError("SG-48 F1 structural owner list mismatch")
    rows = np.asarray(rows, dtype=np.int32)
    for name in names:
        getattr(storage, name)[rows] = np.asarray(structure[name])
    storage.validate_internal()


def _dynamic_zero(storage, rows: np.ndarray) -> bool:
    rows=np.asarray(rows,dtype=np.int32)
    names=(
        "node_learned_bias_delta","edge_learned_forward_gate_delta",
        "node_eligibility_value","node_eligibility_fast_value","node_eligibility_age",
        "edge_policy_eligibility_value","edge_policy_eligibility_fast_value","edge_policy_eligibility_age",
        "eligibility_value","eligibility_fast_value","eligibility_age",
    )
    return all(bool(np.all(np.asarray(getattr(storage,name)[rows])==0)) for name in names)


def _generate_f1_variants(*, source_seed: int, runtime_dir: Path, p: Parameters) -> dict[str, Any]:
    """Generate F1-local structures with the frozen outcome-free standing owner."""
    f1p=f1cr._parameters(cycles=p.cycles,population_scale=p.population_scale,experience_density=p.experience_density)
    cfg=f1._formal_cfg(seed=int(source_seed),p=f1p)
    sim=Simulation(cfg,runtime_dir,backend="cpu")
    rows=np.flatnonzero(sim.entities.alive).astype(np.int32)
    sim.entities.genotype[rows,0]=np.float32(1.0)
    sim.entities.information_store[rows]=np.float32(1.0)
    f1._neutralize_inherited_strategy_shortcut(sim,rows)
    audit=f1._prime_learning_standing_variation(sim,rows,seed=int(source_seed),p=f1p)
    st=sim.subject_vm.storage
    if st is None: raise RuntimeError("SG-48 requires SubjectVM storage")
    ordered=rows[np.argsort(sim.entities.entity_id[rows],kind="stable")]
    selected=ordered[:p.variant_count]
    variants=[]
    names=st.structural_array_names()
    for index,row in enumerate(selected.tolist()):
        structure={name:np.asarray(getattr(st,name)[row]).copy() for name in names}
        variants.append({
            "variant":int(index),
            "source_entity_id":int(sim.entities.entity_id[row]),
            "structure_sha256":_structure_sha(structure),
            "structure":structure,
        })
    return {
        "standing_audit":audit,
        "authoritative_structural_arrays":list(names),
        "selected_variant_count":len(variants),
        "unique_selected_structure_count":len({v["structure_sha256"] for v in variants}),
        "dynamic_zero":_dynamic_zero(st,selected),
        "variants":variants,
    }


def route_audit() -> dict[str, Any]:
    return {
        "schema": ROUTE_AUDIT_SCHEMA,
        "status": "ROUTE-AUTHORIZED-F1-LOCAL-COMMON-GARDEN-CAPACITY-BRIDGE",
        "observer_only": True,
        "sg47_formal_status": "NOT-QUALIFIED-THOUGHT-ATTRIBUTION-SHARED-WORLD-SELECTION-DIRECTION",
        "gap": {
            "sg46_scaffold": "SG-38/44 13-node/4-edge attribution scaffold",
            "sg47_f1_scaffold": "F1 8-node recurrent role-free scaffold",
            "same_scaffold_capacity_not_yet_established": True,
        },
        "authorized_next": "measure outcome-free F1-local standing structures in a common-garden Thought-dependent adaptation assay before any lineage-sorting claim",
        "selection_claim_authorized": False,
        "probe_fitness_used": False,
        "prediction_generalization_topology_layer_added": False,
    }


def _thought_parameters(p: Parameters) -> sg47.Parameters:
    return sg47.Parameters(
        seeds=sg47.DEVELOPMENT_SEEDS,
        founders=64,
        max_entities=192,
        cycles=64,
        thought_capacity=p.thought_capacity,
        thought_retention_ticks=p.thought_retention_ticks,
        token_port=p.token_port,
    )


def _evaluation_cfg(original_cfg, *, seed: int, f1p: f1.Parameters, mode: str, p: Parameters):
    base=original_cfg(seed=int(seed),p=f1p)
    thought=sg47._thought_cfg(mode,_thought_parameters(p))
    # Common-garden trait evaluation freezes further structural mutation.  The
    # standing structure is the trait; descendants inherit it ordinarily.
    vm=replace(
        base.subject_vm,
        thought_event=thought,
        feedback_plasticity=replace(base.subject_vm.feedback_plasticity,evolution=SubjectVMFeedbackPlasticityEvolutionConfig()),
        topology_evolution=type(base.subject_vm.topology_evolution)(),
        feedback_ingress=replace(base.subject_vm.feedback_ingress,evolution=type(base.subject_vm.feedback_ingress.evolution)()),
    )
    cfg=replace(base,subject_vm=vm)
    validate_config(cfg)
    return cfg


def _run_variant_world(*, variant: dict[str, Any], source_seed: int, evaluation_seed: int, mode: str, output_root: Path, p: Parameters) -> dict[str, Any]:
    f1p=f1cr._parameters(cycles=p.cycles,population_scale=p.population_scale,experience_density=p.experience_density)
    original_cfg=f1_shared._formal_cfg
    original_prime=f1_shared._prime_learning_standing_variation
    original_snapshot=f1_shared._cohort_snapshot
    install_audit:dict[str,Any]={}; thought_observer:dict[str,Any]={}

    def cfg_wrapper(*,seed:int,p):
        return _evaluation_cfg(original_cfg,seed=seed,f1p=p,mode=mode,p=globals_p)

    def prime_wrapper(sim,rows,*,seed:int,p):
        st=sim.subject_vm.storage
        if st is None: raise RuntimeError("SG-48 requires SubjectVM storage")
        structure=variant["structure"]
        if tuple(structure)!=st.structural_array_names(): raise RuntimeError("SG-48 evaluation structure owner mismatch")
        for name in st.structural_array_names():
            getattr(st,name)[np.asarray(rows,dtype=np.int32)] = np.asarray(structure[name])
        st.validate_internal()
        install_audit.update(sg47._install_role_free_thought_path(sim,np.asarray(rows,dtype=np.int32),seed=int(source_seed),p=_thought_parameters(globals_p)))
        return {
            "schema":"sg48-fixed-common-garden-standing-structure-v1",
            "uses_world_state":False,"uses_outcome":False,"uses_reward_or_value":False,
            "variant":int(variant["variant"]),"structure_sha256":variant["structure_sha256"],
            "founders_assigned":int(np.asarray(rows).size),
        }

    def snapshot_wrapper(sim,lineage_to_cohort):
        out=original_snapshot(sim,lineage_to_cohort)
        thought_observer["event"]=asdict(sim.subject_vm.thought_event_accounting)
        thought_observer["recall"]=asdict(sim.subject_vm.thought_event_recall_accounting)
        return out

    globals_p=p
    f1_shared._formal_cfg=cfg_wrapper; f1_shared._prime_learning_standing_variation=prime_wrapper; f1_shared._cohort_snapshot=snapshot_wrapper
    try:
        record=f1cr._run_source(int(evaluation_seed),output_root,f1p)
    finally:
        f1_shared._formal_cfg=original_cfg; f1_shared._prime_learning_standing_variation=original_prime; f1_shared._cohort_snapshot=original_snapshot
    audit=record["context_adaptation_audit"]
    return {
        "schema":RECORD_SCHEMA,
        "source_seed":int(source_seed),"evaluation_seed":int(evaluation_seed),
        "variant":int(variant["variant"]),"structure_sha256":variant["structure_sha256"],"thought_mode":mode,
        "context_adaptation_contrast":audit["intact_minus_cut_context_adaptation_contrast"],
        "intact_context_adaptation":audit["intact"]["high_minus_low_contained_share"],
        "write_cut_context_adaptation":audit["write-cut"]["high_minus_low_contained_share"],
        "hard_mechanism_gate":record["hard_mechanism_gate"],"context_hard_gate":record["context_hard_gate"],
        "thought_path_installation":install_audit,
        "thought_event_accounting":thought_observer.get("event",{}),"thought_recall_accounting":thought_observer.get("recall",{}),
        "selection_contrast_descriptive_only":record["selection_contrast"],
        "capacity_probe_fitness_consumer":False,
        "structural_mutation_during_common_garden":False,
    }


def run_development(*, output_root: Path, p: Parameters=Parameters()) -> dict[str, Any]:
    p.validate(); route=route_audit(); sources=[]; all_records={}
    for source_seed,evaluation_seed in p.sources:
        generated=_generate_f1_variants(source_seed=source_seed,runtime_dir=output_root/"variant_generation"/str(source_seed),p=p)
        variants=[]
        for variant in generated["variants"]:
            mode_records={}
            for mode in THOUGHT_MODES:
                rec=_run_variant_world(variant=variant,source_seed=source_seed,evaluation_seed=evaluation_seed,mode=mode,output_root=output_root/"runtime"/f"{source_seed}_v{variant['variant']}_{mode}",p=p)
                key=f"{source_seed}__v{variant['variant']}__{mode}"; all_records[key]=rec; _write_json(output_root/"records"/f"{key}.json",rec); mode_records[mode]=rec
            identity=mode_records["identity"]; zero=mode_records["zero-content-control"]
            variants.append({
                "variant":int(variant["variant"]),"structure_sha256":variant["structure_sha256"],
                "identity_context_adaptation":identity["context_adaptation_contrast"],
                "zero_content_context_adaptation":zero["context_adaptation_contrast"],
                "thought_content_uplift":None if identity["context_adaptation_contrast"] is None or zero["context_adaptation_contrast"] is None else float(identity["context_adaptation_contrast"]-zero["context_adaptation_contrast"]),
                "identity_mechanism_healthy":all(bool(v) for v in identity["hard_mechanism_gate"].values()) and all(bool(v) for v in identity["context_hard_gate"].values()),
                "zero_mechanism_healthy":all(bool(v) for v in zero["hard_mechanism_gate"].values()) and all(bool(v) for v in zero["context_hard_gate"].values()),
                "thought_identity_active":int(identity["thought_event_accounting"].get("emitted_events",0))>0 and int(identity["thought_recall_accounting"].get("selected_events",0))>0,
            })
        identity_values=np.asarray([float(v["identity_context_adaptation"]) for v in variants],dtype=np.float64)
        zero_values=np.asarray([float(v["zero_content_context_adaptation"]) for v in variants],dtype=np.float64)
        uplift=np.asarray([float(v["thought_content_uplift"]) for v in variants],dtype=np.float64)
        sources.append({
            "source_seed":int(source_seed),"evaluation_seed":int(evaluation_seed),
            "variant_generation":{k:v for k,v in generated.items() if k!="variants"},
            "variants":variants,
            "identity_capacity_span":float(np.max(identity_values)-np.min(identity_values)),
            "zero_content_capacity_span":float(np.max(zero_values)-np.min(zero_values)),
            "content_uplift_span":float(np.max(uplift)-np.min(uplift)),
            "mechanism_healthy":all(v["identity_mechanism_healthy"] and v["zero_mechanism_healthy"] and v["thought_identity_active"] for v in variants),
        })
    report={
        "schema":DEVELOPMENT_SCHEMA,"stage":STAGE,"status":"DEVELOPMENT-COMPLETE-NO-SELECTION-CLAIM",
        "parameters":asdict(p),"route_audit":route,"source_count":len(sources),"record_count":len(all_records),"sources":sources,
        "claim_boundary":"F1-local common-garden Thought-dependent adaptation-capacity variation only; no lineage-selection qualification, no probe fitness, no prediction/generalization/topology layer, and no rescue of SG-47 or F1-v17 selection direction.",
        "record_digest":_canonical_sha256({k:all_records[k] for k in sorted(all_records)}),
    }
    _write_json(output_root/"development_report.json",report); return report


def main()->None:
    import argparse
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest="cmd",required=True)
    d=sub.add_parser("run-development");d.add_argument("--output-root",type=Path,required=True)
    a=ap.parse_args()
    if a.cmd=="run-development": print(json.dumps(run_development(output_root=a.output_root),ensure_ascii=False,indent=2))

if __name__=="__main__": main()
