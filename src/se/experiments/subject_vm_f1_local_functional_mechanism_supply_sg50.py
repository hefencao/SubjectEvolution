"""SG-50: decompose F1-local functional mechanism supply from conditional sorting.

SG-49 formal mixed two questions in a four-variant/source panel: whether
outcome-free F1 mutation supplies any functional Thought-learning mechanism,
and whether ordinary ecology sorts capable vs incapable structures when both
are present. SG-50 increases only the *observer panel width* to eight stable
identity-selected F1-local structures per source, measures all eight in the
same frozen SG-48 common garden, and then places the same unfiltered eight at
exact equal frequency in the frozen SG-49 ecology.

The common-garden trait is observer-only. No trait value is visible to policy,
feedback, birth, death, mutation or fitness. Development is decomposition only;
it cannot qualify natural mutation-selection integration.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..runtime.sim import Simulation
from . import catalytic_feedback_network_incubation_f1 as f1
from . import catalytic_feedback_network_incubation_f1_context_reversal as f1cr
from . import subject_vm_f1_local_thought_learning_capacity_sg48 as sg48
from . import subject_vm_f1_local_capacity_lineage_sorting_sg49 as sg49
from .subject_vm_short_paired_study import _write_json, _canonical_sha256

STAGE = "SG-50"
RECORD_SCHEMA = "se-subject-vm-f1-local-functional-mechanism-supply-sg50-record-v1"
DEVELOPMENT_SCHEMA = "se-subject-vm-f1-local-functional-mechanism-supply-sg50-development-v1"
ROUTE_AUDIT_SCHEMA = "se-subject-vm-f1-local-functional-mechanism-supply-route-audit-sg50-v1"
DEVELOPMENT_SOURCES = (
    (50001, 50101, 50201),
    (50002, 50102, 50202),
)
THOUGHT_MODES = sg49.THOUGHT_MODES


@dataclass(frozen=True)
class Parameters:
    sources: tuple[tuple[int, int, int], ...] = DEVELOPMENT_SOURCES
    founders: int = 64
    max_entities: int = 192
    cycles: int = 128
    variant_count: int = 8
    experience_density: int = 2
    thought_capacity: int = 16
    thought_retention_ticks: int = 8
    token_port: int = 0

    def validate(self) -> None:
        if self.sources != DEVELOPMENT_SOURCES:
            raise ValueError("SG-50 development source/trait/ecology seeds changed")
        if (self.founders, self.max_entities, self.cycles, self.variant_count, self.experience_density) != (64, 192, 128, 8, 2):
            raise ValueError("SG-50 development scale changed")
        if self.founders % self.variant_count != 0:
            raise ValueError("SG-50 founders must balance exactly across variants")
        if (self.thought_capacity, self.thought_retention_ticks, self.token_port) != (16, 8, 0):
            raise ValueError("SG-50 Thought contract changed")
        flat=[x for triple in self.sources for x in triple]
        if len(set(flat)) != len(flat):
            raise ValueError("SG-50 source/trait/ecology seeds must be globally unique")
        forbidden={48001,48101,48002,48102,49301,49302}
        if set(flat)&forbidden:
            raise ValueError("SG-50 seeds overlap SG-48/49 development")

    def f1(self):
        fp=f1cr._parameters(cycles=self.cycles,population_scale=1,experience_density=self.experience_density)
        if (fp.founders,fp.max_entities)!=(self.founders,self.max_entities):
            raise RuntimeError("SG-50 F1 scale owner drifted")
        return fp


def route_audit() -> dict[str, Any]:
    return {
        "schema": ROUTE_AUDIT_SCHEMA,
        "status": "ROUTE-AUTHORIZED-DECOMPOSE-FUNCTIONAL-SUPPLY-FROM-CONDITIONAL-SORTING",
        "sg49_formal_status": "NOT-QUALIFIED-F1-LOCAL-THOUGHT-MECHANISM-CAPABILITY-LINEAGE-SORTING",
        "sg49_formal_qualified_sources": 2,
        "sg49_formal_required_sources": 6,
        "sg49_functional_capable_variants": 5,
        "sg49_total_variants": 32,
        "sg49_sources_without_capable_variant": 4,
        "observer_panel_variant_count": 8,
        "variant_selection": "first eight stable entity identities after frozen outcome-free F1 standing mutation; no trait/outcome filtering",
        "all_variants_measured_in_common_garden": True,
        "all_variants_enter_conditional_ecology": True,
        "conditional_ecology_only_if_both_classes_interpretable": "computed post hoc; no resampling if one class is absent",
        "trait_subject_visible": False,
        "trait_fitness_consumer": False,
        "trait_mutation_consumer": False,
        "structural_mutation_during_conditional_sorting": False,
        "development_selection_qualification": False,
        "mutation_selection_integration_qualified": False,
        "prediction_generalization_topology_layer_added": False,
    }


def _structure_sha(structure: dict[str,np.ndarray]) -> str:
    h=hashlib.sha256()
    for name in sorted(structure):
        value=np.ascontiguousarray(structure[name])
        h.update(name.encode("utf-8"));h.update(str(value.dtype).encode("ascii"));h.update(str(value.shape).encode("ascii"));h.update(value.tobytes())
    return h.hexdigest()


def _dynamic_zero(storage, rows: np.ndarray) -> bool:
    rows=np.asarray(rows,dtype=np.int32)
    names=(
        "node_learned_bias_delta","edge_learned_forward_gate_delta",
        "node_eligibility_value","node_eligibility_fast_value","node_eligibility_age",
        "edge_policy_eligibility_value","edge_policy_eligibility_fast_value","edge_policy_eligibility_age",
        "eligibility_value","eligibility_fast_value","eligibility_age",
    )
    return all(bool(np.all(np.asarray(getattr(storage,name)[rows])==0)) for name in names)


def _generate_f1_variants(*, source_seed:int, runtime_dir:Path, p:Parameters) -> dict[str,Any]:
    """Frozen F1 standing owner, widened only from first four to first eight identities."""
    fp=p.f1(); fp.validate()
    cfg=f1._formal_cfg(seed=int(source_seed),p=fp)
    sim=Simulation(cfg,runtime_dir,backend="cpu")
    rows=np.flatnonzero(sim.entities.alive).astype(np.int32)
    sim.entities.genotype[rows,0]=np.float32(1.0)
    sim.entities.information_store[rows]=np.float32(1.0)
    f1._neutralize_inherited_strategy_shortcut(sim,rows)
    audit=f1._prime_learning_standing_variation(sim,rows,seed=int(source_seed),p=fp)
    st=sim.subject_vm.storage
    if st is None: raise RuntimeError("SG-50 requires SubjectVM storage")
    ordered=rows[np.argsort(sim.entities.entity_id[rows],kind="stable")]
    selected=ordered[:p.variant_count]
    names=st.structural_array_names();variants=[]
    for index,row in enumerate(selected.tolist()):
        structure={name:np.asarray(getattr(st,name)[row]).copy() for name in names}
        variants.append({
            "variant":int(index),"source_entity_id":int(sim.entities.entity_id[row]),
            "structure_sha256":_structure_sha(structure),"structure":structure,
        })
    return {
        "standing_audit":audit,"authoritative_structural_arrays":list(names),
        "selected_variant_count":len(variants),
        "unique_selected_structure_count":len({v["structure_sha256"] for v in variants}),
        "dynamic_zero":_dynamic_zero(st,selected),"variants":variants,
    }


def run_trait_record(*, source_seed:int, trait_seed:int, variant_index:int, mode:str, output_root:Path, p:Parameters=Parameters()) -> dict[str,Any]:
    p.validate()
    generated=_generate_f1_variants(source_seed=int(source_seed),runtime_dir=output_root/"variant_generation",p=p)
    variant=generated["variants"][int(variant_index)]
    # Reuse the frozen SG-48 common-garden world path exactly.  Only the
    # outcome-free structure panel width differs before this call.
    row=sg48._run_variant_world(
        variant=variant,source_seed=int(source_seed),evaluation_seed=int(trait_seed),mode=mode,
        output_root=output_root/"world",p=sg48.Parameters(),
    )
    row["sg50_panel_variant_count"]=int(p.variant_count)
    return row


def _trait_panel_from_records(*, record_dir:Path, source_seed:int, trait_seed:int, p:Parameters) -> dict[str,Any]:
    variants=[]
    for variant in range(p.variant_count):
        mode_rows={}
        for mode in THOUGHT_MODES:
            key=f"{source_seed}__trait__v{variant}__{mode}";path=record_dir/f"{key}.json"
            if not path.is_file(): raise RuntimeError(f"SG-50 missing trait record: {key}")
            row=json.loads(path.read_text(encoding="utf-8"))
            expected=(int(source_seed),int(trait_seed),variant,mode)
            actual=(int(row["source_seed"]),int(row["evaluation_seed"]),int(row["variant"]),row["thought_mode"])
            if actual!=expected: raise RuntimeError(f"SG-50 trait identity mismatch: {key}")
            mode_rows[mode]=row
        identity=mode_rows["identity"];zero=mode_rows["zero-content-control"]
        if identity["structure_sha256"]!=zero["structure_sha256"]: raise RuntimeError("SG-50 trait structure mismatch across modes")
        thought_active=int(identity["thought_event_accounting"].get("emitted_events",0))>0 and int(identity["thought_recall_accounting"].get("selected_events",0))>0
        capable=bool(
            thought_active
            and all(bool(v) for v in identity["hard_mechanism_gate"].values())
            and all(bool(v) for v in identity["context_hard_gate"].values())
            and all(bool(v) for v in zero["hard_mechanism_gate"].values())
            and all(bool(v) for v in zero["context_hard_gate"].values())
        )
        variants.append({
            "variant":variant,"structure_sha256":identity["structure_sha256"],"mechanism_capable":capable,
            "identity_context_adaptation":float(identity["context_adaptation_contrast"]),
            "zero_context_adaptation":float(zero["context_adaptation_contrast"]),
            "thought_content_uplift":float(identity["context_adaptation_contrast"]-zero["context_adaptation_contrast"]) if capable else None,
            "thought_identity_active":thought_active,
        })
    c=sum(int(v["mechanism_capable"]) for v in variants)
    return {
        "variants":variants,"unique_structure_count":len({v["structure_sha256"] for v in variants}),
        "mechanism_capable_count":c,"mechanism_incapable_count":p.variant_count-c,
        "has_both_classes":bool(0<c<p.variant_count),
        "all_identity_thought_paths_active":all(v["thought_identity_active"] for v in variants),
    }


def run_ecology_record(*, source_seed:int, ecology_seed:int, mode:str, output_root:Path, p:Parameters=Parameters()) -> dict[str,Any]:
    p.validate()
    generated=_generate_f1_variants(source_seed=int(source_seed),runtime_dir=output_root/"variant_generation",p=p)
    variants=generated["variants"]
    placeholders={int(source_seed):{int(v["variant"]):{
        "structure_sha256":v["structure_sha256"],"mechanism_capable":False,
        "identity_context_adaptation":0.0,"zero_content_context_adaptation":0.0,"thought_content_uplift":None,
    } for v in variants}}
    original_traits=sg49._load_traits
    original_generator=sg49.sg48._generate_f1_variants
    sg49._load_traits=lambda _project_root: placeholders
    sg49.sg48._generate_f1_variants=lambda *,source_seed,runtime_dir,p: generated
    try:
        row=sg49._run_world(
            project_root=Path("."),source_seed=int(source_seed),ecology_seed=int(ecology_seed),mode=mode,
            output_root=output_root/"ecology",p=p,
        )
    finally:
        sg49._load_traits=original_traits
        sg49.sg48._generate_f1_variants=original_generator
    row["schema"]=RECORD_SCHEMA
    row["sg50_panel_variant_count"]=int(p.variant_count)
    row.pop("variant_traits",None)
    return row


def _conditional_sorting(*, identity:dict[str,Any], zero:dict[str,Any], traits:dict[str,Any], p:Parameters) -> dict[str,Any]:
    capable=[int(v["variant"]) for v in traits["variants"] if v["mechanism_capable"]]
    incapable=[int(v["variant"]) for v in traits["variants"] if not v["mechanism_capable"]]
    interpretable=bool(capable and incapable)
    initial_expected=np.asarray([p.founders//p.variant_count]*p.variant_count,dtype=np.float64)
    ii=np.asarray(identity["initial_variant_abundance"]["alive"],dtype=np.float64)
    iz=np.asarray(zero["initial_variant_abundance"]["alive"],dtype=np.float64)
    fi=np.asarray(identity["final_variant_abundance"]["alive"],dtype=np.float64)
    fz=np.asarray(zero["final_variant_abundance"]["alive"],dtype=np.float64)
    def contrast(final,initial):
        if not interpretable:return None
        change=final-initial
        return float(np.mean(change[capable])-np.mean(change[incapable]))
    ci=contrast(fi,ii);cz=contrast(fz,iz)
    return {
        "interpretable":interpretable,"capable_variants":capable,"incapable_variants":incapable,
        "identity_capable_minus_incapable_alive_change":ci,
        "zero_capable_minus_incapable_alive_change":cz,
        "thought_specific_sorting_uplift":None if ci is None or cz is None else float(ci-cz),
        "identity_initial_balance_exact":bool(np.array_equal(ii,initial_expected)),
        "zero_initial_balance_exact":bool(np.array_equal(iz,initial_expected)),
        "identity_final_alive_by_variant":[int(x) for x in fi.tolist()],
        "zero_final_alive_by_variant":[int(x) for x in fz.tolist()],
        "trait_not_world_consumer":bool(identity.get("trait_identity_world_consumer") is False and zero.get("trait_identity_world_consumer") is False),
        "selection_qualification":False,
    }


def assemble_development(*, record_dir:Path, output_root:Path, p:Parameters=Parameters()) -> dict[str,Any]:
    p.validate();sources=[];all_records={}
    for source_seed,trait_seed,ecology_seed in p.sources:
        traits=_trait_panel_from_records(record_dir=record_dir,source_seed=source_seed,trait_seed=trait_seed,p=p)
        worlds={}
        for mode in THOUGHT_MODES:
            key=f"{source_seed}__ecology__{mode}";path=record_dir/f"{key}.json"
            if not path.is_file(): raise RuntimeError(f"SG-50 missing ecology record: {key}")
            row=json.loads(path.read_text(encoding="utf-8"))
            expected=(source_seed,ecology_seed,mode);actual=(int(row["source_seed"]),int(row["ecology_seed"]),row["thought_mode"])
            if actual!=expected: raise RuntimeError(f"SG-50 ecology identity mismatch: {key}")
            worlds[mode]=row;all_records[key]=row
        for variant in range(p.variant_count):
            for mode in THOUGHT_MODES:
                key=f"{source_seed}__trait__v{variant}__{mode}"
                all_records[key]=json.loads((record_dir/f"{key}.json").read_text(encoding="utf-8"))
        sorting=_conditional_sorting(identity=worlds["identity"],zero=worlds["zero-content-control"],traits=traits,p=p)
        sources.append({
            "source_seed":source_seed,"trait_seed":trait_seed,"ecology_seed":ecology_seed,
            "trait_panel":traits,"conditional_sorting":sorting,
        })
    cap=sum(int(s["trait_panel"]["mechanism_capable_count"]) for s in sources)
    total=len(sources)*p.variant_count
    report={
        "schema":DEVELOPMENT_SCHEMA,"stage":STAGE,"status":"DEVELOPMENT-COMPLETE-SUPPLY-CONDITIONAL-SORTING-DECOMPOSITION",
        "parameters":asdict(p),"route_audit":route_audit(),"source_count":len(sources),
        "record_count":len(all_records),"functional_supply":{
            "mechanism_capable_variants":cap,"total_variants":total,"mechanism_capable_fraction":cap/total,
            "sources_with_both_classes":sum(int(s["trait_panel"]["has_both_classes"]) for s in sources),
        },
        "sources":sources,
        "selection_qualification":False,"mutation_selection_integration_qualified":False,
        "claim_boundary":"Functional F1-local Thought-learning mechanism supply prevalence plus conditional standing-variation sorting only. No resampling/filtering, no probe fitness, no natural mutation-selection qualification, and no prediction/generalization/topology layer.",
        "record_digest":_canonical_sha256({k:all_records[k] for k in sorted(all_records)}),
    }
    _write_json(output_root/"development_report.json",report);return report


def main()->None:
    import argparse
    ap=argparse.ArgumentParser();sub=ap.add_subparsers(dest="cmd",required=True)
    t=sub.add_parser("run-trait");t.add_argument("--source-seed",type=int,required=True);t.add_argument("--trait-seed",type=int,required=True);t.add_argument("--variant",type=int,required=True);t.add_argument("--thought-mode",choices=THOUGHT_MODES,required=True);t.add_argument("--runtime-root",type=Path,required=True);t.add_argument("--output",type=Path,required=True)
    e=sub.add_parser("run-ecology");e.add_argument("--source-seed",type=int,required=True);e.add_argument("--ecology-seed",type=int,required=True);e.add_argument("--thought-mode",choices=THOUGHT_MODES,required=True);e.add_argument("--runtime-root",type=Path,required=True);e.add_argument("--output",type=Path,required=True)
    a=sub.add_parser("assemble");a.add_argument("--record-dir",type=Path,required=True);a.add_argument("--output-root",type=Path,required=True)
    args=ap.parse_args()
    if args.cmd=="run-trait":_write_json(args.output,run_trait_record(source_seed=args.source_seed,trait_seed=args.trait_seed,variant_index=args.variant,mode=args.thought_mode,output_root=args.runtime_root))
    elif args.cmd=="run-ecology":_write_json(args.output,run_ecology_record(source_seed=args.source_seed,ecology_seed=args.ecology_seed,mode=args.thought_mode,output_root=args.runtime_root))
    else:print(json.dumps(assemble_development(record_dir=args.record_dir,output_root=args.output_root),ensure_ascii=False,indent=2))


if __name__=="__main__":main()
