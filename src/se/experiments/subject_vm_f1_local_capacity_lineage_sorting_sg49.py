"""SG-49: observer-only lineage sorting of F1-local learning-capacity standing variation.

SG-48 established that outcome-free mutation on F1's own 8-node scaffold creates
heritable variation in learning-mechanism reachability and Thought-content use.
SG-49 does not filter those variants and does not use the common-garden trait as
fitness.  The same four structures per source enter an independent F1 ecology at
exact equal founder frequency.  Ordinary births/deaths/lifetime plasticity then
produce descendant abundance.  Trait labels are observer-only and are attached
post hoc to founder lineages.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from ..cfg import validate_config
from ..subject_vm import SubjectVMFeedbackPlasticityEvolutionConfig
from . import catalytic_feedback_network_incubation_f1 as f1
from . import subject_vm_f1_local_thought_learning_capacity_sg48 as sg48
from . import subject_vm_thought_attribution_catalytic_selection_bridge_sg47 as sg47
from .subject_vm_short_paired_study import _write_json, _canonical_sha256

STAGE = "SG-49"
SCHEMA = "se-subject-vm-f1-local-capacity-lineage-sorting-sg49-development-v1"
RECORD_SCHEMA = "se-subject-vm-f1-local-capacity-lineage-sorting-sg49-record-v1"
ROUTE_AUDIT_SCHEMA = "se-subject-vm-f1-local-capacity-lineage-sorting-route-audit-sg49-v1"
THOUGHT_MODES = ("identity", "zero-content-control")
TRAIT_REPORT = Path("studies/d1z_subject_vm_f1_local_thought_learning_capacity_sg48_v1/frozen/development_report.json")


@dataclass(frozen=True)
class Parameters:
    # source_seed owns the frozen structure panel; ecology_seed is independent.
    sources: tuple[tuple[int, int], ...] = ((48001, 49301), (48002, 49302))
    founders: int = 64
    max_entities: int = 192
    cycles: int = 128
    variant_count: int = 4
    experience_density: int = 2
    thought_capacity: int = 16
    thought_retention_ticks: int = 8
    token_port: int = 0

    def validate(self) -> None:
        if self.sources != ((48001, 49301), (48002, 49302)):
            raise ValueError("SG-49 source/ecology seeds changed")
        if (self.founders, self.max_entities, self.cycles, self.variant_count, self.experience_density) != (64, 192, 128, 4, 2):
            raise ValueError("SG-49 ecology scale changed")
        if (self.thought_capacity, self.thought_retention_ticks, self.token_port) != (16, 8, 0):
            raise ValueError("SG-49 Thought contract changed")

    def f1(self):
        # Reuse the exact SG-48/F1-v17 scale owner so experience density and
        # total material flux remain coupled by the already-frozen formula.
        fp = sg48.f1cr._parameters(
            cycles=self.cycles,
            population_scale=1,
            experience_density=self.experience_density,
        )
        if (fp.founders, fp.max_entities) != (self.founders, self.max_entities):
            raise RuntimeError("SG-49 F1 scale owner drifted")
        return fp


def route_audit() -> dict[str, Any]:
    return {
        "schema": ROUTE_AUDIT_SCHEMA,
        "status": "ROUTE-AUTHORIZED-F1-LOCAL-STANDING-TRAIT-LINEAGE-SORTING-DEVELOPMENT",
        "trait_source": "SG-48 frozen same-scaffold common-garden observer",
        "all_standing_variants_enter_ecology": True,
        "filters_unhealthy_variants": False,
        "trait_subject_visible": False,
        "trait_policy_consumer": False,
        "trait_feedback_consumer": False,
        "trait_birth_death_consumer": False,
        "trait_mutation_consumer": False,
        "trait_fitness_consumer": False,
        "continuous_uplift_interpreted_only_when_common_garden_mechanism_healthy": True,
        "new_structural_mutation_during_sorting": False,
        "lifetime_plasticity_enabled": True,
        "prediction_generalization_topology_layer_added": False,
        "selection_qualification_authorized": False,
    }


def _load_traits(project_root: Path) -> dict[int, dict[int, dict[str, Any]]]:
    report = json.loads((project_root / TRAIT_REPORT).read_text(encoding="utf-8"))
    if report.get("schema") != sg48.DEVELOPMENT_SCHEMA or int(report.get("record_count", 0)) != 16:
        raise ValueError("SG-49 requires the frozen complete SG-48 development report")
    result: dict[int, dict[int, dict[str, Any]]] = {}
    for source in report["sources"]:
        sid = int(source["source_seed"])
        result[sid] = {}
        for row in source["variants"]:
            healthy = bool(row["identity_mechanism_healthy"] and row["zero_mechanism_healthy"] and row["thought_identity_active"])
            result[sid][int(row["variant"])] = {
                "structure_sha256": row["structure_sha256"],
                "mechanism_capable": healthy,
                "identity_context_adaptation": float(row["identity_context_adaptation"]),
                "zero_content_context_adaptation": float(row["zero_content_context_adaptation"]),
                "thought_content_uplift": float(row["thought_content_uplift"]) if healthy else None,
            }
    if set(result) != {48001, 48002} or any(set(v) != {0, 1, 2, 3} for v in result.values()):
        raise ValueError("SG-49 frozen SG-48 trait panel identity mismatch")
    return result


def _cfg(original_cfg, *, seed: int, fp: f1.Parameters, mode: str, p: Parameters):
    base = original_cfg(seed=int(seed), p=fp)
    thought = sg47._thought_cfg(
        mode,
        sg47.Parameters(
            seeds=sg47.DEVELOPMENT_SEEDS,
            founders=p.founders,
            max_entities=p.max_entities,
            cycles=p.cycles,
            thought_capacity=p.thought_capacity,
            thought_retention_ticks=p.thought_retention_ticks,
            token_port=p.token_port,
        ),
    )
    vm = replace(
        base.subject_vm,
        thought_event=thought,
        # Standing variants are the trait under selection.  Disable new
        # structural mutation during this identifiability development so a
        # descendant keeps its founder-trait identity.  Lifetime learned state
        # remains ordinary phenotype state and is not cut.
        feedback_plasticity=replace(base.subject_vm.feedback_plasticity, evolution=SubjectVMFeedbackPlasticityEvolutionConfig()),
        topology_evolution=type(base.subject_vm.topology_evolution)(),
        feedback_ingress=replace(base.subject_vm.feedback_ingress, evolution=type(base.subject_vm.feedback_ingress.evolution)()),
    )
    cfg = replace(base, subject_vm=vm)
    validate_config(cfg)
    return cfg


def _assignment(rows: np.ndarray, entity_ids: np.ndarray, *, ecology_seed: int, variant_count: int) -> dict[int, int]:
    rows = np.asarray(rows, dtype=np.int32)
    keys = np.asarray([f1._h64(STAGE, "variant-assignment", int(ecology_seed), int(entity_ids[row])) for row in rows.tolist()], dtype=np.uint64)
    ordered = rows[np.argsort(keys, kind="stable")]
    mapping: dict[int, int] = {}
    for index, row in enumerate(ordered.tolist()):
        mapping[int(row)] = int(index % variant_count)
    counts = [sum(v == variant for v in mapping.values()) for variant in range(variant_count)]
    expected = int(rows.size // variant_count)
    if counts != [expected] * variant_count:
        raise RuntimeError("SG-49 founder variant assignment is not exactly balanced")
    return mapping


def _variant_snapshot(sim, lineage_to_variant: dict[int, int], variant_count: int) -> dict[str, Any]:
    rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    alive = [0] * variant_count
    lineage_sets = [set() for _ in range(variant_count)]
    for row in rows.tolist():
        lineage = int(sim.entities.lineage_subject_id[row])
        if lineage not in lineage_to_variant:
            raise RuntimeError(f"SG-49 living lineage {lineage} missing founder-variant observer label")
        variant = int(lineage_to_variant[lineage])
        alive[variant] += 1
        lineage_sets[variant].add(lineage)
    return {
        "alive": alive,
        "living_lineages": [len(values) for values in lineage_sets],
        "total_alive": int(sum(alive)),
    }


def _run_world(*, project_root: Path, source_seed: int, ecology_seed: int, mode: str, output_root: Path, p: Parameters) -> dict[str, Any]:
    if mode not in THOUGHT_MODES:
        raise ValueError(mode)
    traits = _load_traits(project_root)[int(source_seed)]
    generated = sg48._generate_f1_variants(source_seed=int(source_seed), runtime_dir=output_root / "variant_generation", p=sg48.Parameters())
    variants = generated["variants"]
    if [v["structure_sha256"] for v in variants] != [traits[i]["structure_sha256"] for i in range(p.variant_count)]:
        raise RuntimeError("SG-49 regenerated F1 structures do not match frozen SG-48 trait identities")

    fp = p.f1(); fp.validate()
    original_cfg = f1._formal_cfg
    original_prime = f1._prime_learning_standing_variation
    original_snapshot = f1._trajectory_snapshot
    lineage_to_variant: dict[int, int] = {}
    assignment_audit: dict[str, Any] = {}
    thought_observer: dict[str, Any] = {}

    def cfg_wrapper(*, seed: int, p):
        return _cfg(original_cfg, seed=seed, fp=p, mode=mode, p=globals_p)

    def prime_wrapper(sim, rows, *, seed: int, p):
        st = sim.subject_vm.storage
        if st is None:
            raise RuntimeError("SG-49 requires SubjectVM storage")
        rows = np.asarray(rows, dtype=np.int32)
        if tuple(variants[0]["structure"]) != st.structural_array_names():
            raise RuntimeError("SG-49 authoritative structural owner mismatch")
        mapping = _assignment(rows, sim.entities.entity_id, ecology_seed=int(ecology_seed), variant_count=globals_p.variant_count)
        for variant in range(globals_p.variant_count):
            target_rows = np.asarray([row for row in rows.tolist() if mapping[int(row)] == variant], dtype=np.int32)
            structure = variants[variant]["structure"]
            for name in st.structural_array_names():
                getattr(st, name)[target_rows] = np.asarray(structure[name])
        st.validate_internal()
        install = sg47._install_role_free_thought_path(sim, rows, seed=int(source_seed), p=sg47.Parameters(founders=globals_p.founders,max_entities=globals_p.max_entities,cycles=64,thought_capacity=globals_p.thought_capacity,thought_retention_ticks=globals_p.thought_retention_ticks,token_port=globals_p.token_port))
        for row in rows.tolist():
            lineage = int(sim.entities.lineage_subject_id[row])
            lineage_to_variant[lineage] = int(mapping[int(row)])
        counts = [sum(v == variant for v in mapping.values()) for variant in range(globals_p.variant_count)]
        assignment_audit.update({
            "schema": "sg49-result-blind-balanced-founder-variant-assignment-v1",
            "founder_counts": counts,
            "exactly_balanced": counts == [globals_p.founders // globals_p.variant_count] * globals_p.variant_count,
            "uses_world_outcome": False,
            "uses_capacity_trait": False,
            "uses_fitness": False,
            "thought_path": install,
        })
        return {
            "schema": "sg49-frozen-f1-local-standing-panel-v1",
            "uses_world_state": False,
            "uses_outcome": False,
            "uses_reward_or_value": False,
            "uses_capacity_trait": False,
            "variant_structure_sha256": [v["structure_sha256"] for v in variants],
            "founder_counts": counts,
        }

    def snapshot_wrapper(sim, *, cycle: int):
        out = original_snapshot(sim, cycle=cycle)
        out["sg49_variant_abundance"] = _variant_snapshot(sim, lineage_to_variant, globals_p.variant_count)
        thought_observer["event"] = asdict(sim.subject_vm.thought_event_accounting)
        thought_observer["recall"] = asdict(sim.subject_vm.thought_event_recall_accounting)
        return out

    globals_p = p
    f1._formal_cfg = cfg_wrapper
    f1._prime_learning_standing_variation = prime_wrapper
    f1._trajectory_snapshot = snapshot_wrapper
    try:
        raw = f1._run_arm(seed=int(ecology_seed), arm=f1.ARMS[0], output_root=output_root / "world", p=fp)
    finally:
        f1._formal_cfg = original_cfg
        f1._prime_learning_standing_variation = original_prime
        f1._trajectory_snapshot = original_snapshot

    initial = raw["trajectory"][0]["sg49_variant_abundance"]
    final = raw["trajectory"][-1]["sg49_variant_abundance"]
    if initial["alive"] != [p.founders // p.variant_count] * p.variant_count:
        raise RuntimeError("SG-49 initial variant abundance drifted from exact balance")
    return {
        "schema": RECORD_SCHEMA,
        "source_seed": int(source_seed),
        "ecology_seed": int(ecology_seed),
        "thought_mode": mode,
        "cycles": int(p.cycles),
        "assignment_audit": assignment_audit,
        "trait_identity_subject_visible": False,
        "trait_identity_world_consumer": False,
        "structural_mutation_during_sorting": False,
        "initial_variant_abundance": initial,
        "final_variant_abundance": final,
        "variant_traits": [dict({"variant": variant}, **traits[variant]) for variant in range(p.variant_count)],
        "thought_event_accounting": thought_observer.get("event", {}),
        "thought_recall_accounting": thought_observer.get("recall", {}),
        "role_schedule_fingerprint": raw["role_schedule_fingerprint"],
        "actions_observed": int(raw["actions_observed"]),
        "final_alive": int(raw["final_alive"]),
        "births": int(raw["births"]),
        "deaths": int(raw["deaths"]),
        "final_lifetime_acquired_delta_l1": float(raw["final_lifetime_acquired_delta_l1"]),
        "claim_boundary": "ordinary F1 standing-variant lineage abundance only; common-garden traits are observer-only and never enter fitness",
    }


def _mean(values: list[float]) -> float | None:
    return None if not values else float(np.mean(np.asarray(values, dtype=np.float64)))


def _pair_order_concordance(trait: list[float], outcome: list[float]) -> dict[str, Any]:
    concordant = discordant = tied = 0
    for i in range(len(trait)):
        for j in range(i + 1, len(trait)):
            dt = float(trait[i] - trait[j]); dy = float(outcome[i] - outcome[j])
            prod = dt * dy
            if prod > 0: concordant += 1
            elif prod < 0: discordant += 1
            else: tied += 1
    total = concordant + discordant
    return {
        "concordant_pairs": concordant,
        "discordant_pairs": discordant,
        "tied_or_uninformative_pairs": tied,
        "signed_pair_concordance": None if total == 0 else float((concordant - discordant) / total),
    }


def assemble(*, record_dir: Path, output: Path, project_root: Path, p: Parameters = Parameters()) -> dict[str, Any]:
    p.validate(); traits = _load_traits(project_root); sources=[]; records={}
    for source_seed, ecology_seed in p.sources:
        mode_rows={}
        for mode in THOUGHT_MODES:
            path=record_dir/f"{source_seed}__{mode}.json"
            if not path.is_file(): raise RuntimeError(f"SG-49 missing record: {path.name}")
            row=json.loads(path.read_text(encoding="utf-8")); records[path.stem]=row
            expected=(int(source_seed),int(ecology_seed),mode)
            actual=(int(row["source_seed"]),int(row["ecology_seed"]),row["thought_mode"])
            if actual!=expected: raise RuntimeError(f"SG-49 record identity mismatch: {path.name}")
            if not bool(row["assignment_audit"]["exactly_balanced"]): raise RuntimeError("SG-49 founder assignment not balanced")
            mode_rows[mode]=row
        identity=mode_rows["identity"]; zero=mode_rows["zero-content-control"]
        initial=np.asarray(identity["initial_variant_abundance"]["alive"],dtype=np.float64)
        if not np.array_equal(initial,np.asarray(zero["initial_variant_abundance"]["alive"],dtype=np.float64)):
            raise RuntimeError("SG-49 identity/zero initial variant abundance mismatch")
        id_final=np.asarray(identity["final_variant_abundance"]["alive"],dtype=np.float64)
        z_final=np.asarray(zero["final_variant_abundance"]["alive"],dtype=np.float64)
        id_change=id_final-initial; z_change=z_final-initial; content_delta=id_change-z_change
        capable=[variant for variant in range(p.variant_count) if traits[source_seed][variant]["mechanism_capable"]]
        incapable=[variant for variant in range(p.variant_count) if not traits[source_seed][variant]["mechanism_capable"]]
        capable_contrast={
            "identity_mean_change_capable_minus_incapable": None if not capable or not incapable else float(np.mean(id_change[capable])-np.mean(id_change[incapable])),
            "zero_mean_change_capable_minus_incapable": None if not capable or not incapable else float(np.mean(z_change[capable])-np.mean(z_change[incapable])),
            "thought_specific_capable_sorting_uplift": None if not capable or not incapable else float((np.mean(id_change[capable])-np.mean(id_change[incapable]))-(np.mean(z_change[capable])-np.mean(z_change[incapable]))),
        }
        valid_uplift=[float(traits[source_seed][v]["thought_content_uplift"]) for v in capable]
        valid_content_outcome=[float(content_delta[v]) for v in capable]
        sources.append({
            "source_seed":int(source_seed),"ecology_seed":int(ecology_seed),
            "mechanism_capable_variants":capable,"mechanism_incapable_variants":incapable,
            "identity_final_alive_by_variant":[int(x) for x in id_final.tolist()],
            "zero_final_alive_by_variant":[int(x) for x in z_final.tolist()],
            "identity_alive_change_by_variant":[float(x) for x in id_change.tolist()],
            "zero_alive_change_by_variant":[float(x) for x in z_change.tolist()],
            "identity_minus_zero_alive_change_by_variant":[float(x) for x in content_delta.tolist()],
            "mechanism_capability_sorting":capable_contrast,
            "healthy_variant_uplift_order":_pair_order_concordance(valid_uplift,valid_content_outcome),
            "mechanism_healthy_worlds": bool(int(identity["thought_event_accounting"].get("emitted_events",0))>0 and int(identity["thought_recall_accounting"].get("selected_events",0))>0 and identity["actions_observed"]==8 and zero["actions_observed"]==8),
        })
    report={
        "schema":SCHEMA,"stage":STAGE,"status":"DEVELOPMENT-COMPLETE-NO-SELECTION-QUALIFICATION",
        "parameters":asdict(p),"route_audit":route_audit(),"source_count":len(sources),"record_count":len(records),"sources":sources,
        "selection_qualification":False,
        "claim_boundary":"observer-only F1-local standing-trait lineage-sorting development; no trait enters fitness and no formal ecological selection qualification",
        "record_digest":_canonical_sha256({k:records[k] for k in sorted(records)}),
    }
    _write_json(output,report); return report


def main() -> None:
    import argparse
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest="cmd",required=True)
    r=sub.add_parser("run-world"); r.add_argument("--project",type=Path,default=Path("."));r.add_argument("--source-seed",type=int,required=True);r.add_argument("--ecology-seed",type=int,required=True);r.add_argument("--thought-mode",choices=THOUGHT_MODES,required=True);r.add_argument("--runtime-root",type=Path,required=True);r.add_argument("--output",type=Path,required=True)
    a=sub.add_parser("assemble");a.add_argument("--project",type=Path,default=Path("."));a.add_argument("--record-dir",type=Path,required=True);a.add_argument("--output",type=Path,required=True)
    args=ap.parse_args(); p=Parameters();p.validate()
    if args.cmd=="run-world":
        expected=dict(p.sources).get(int(args.source_seed))
        if expected is None or int(args.ecology_seed)!=int(expected): raise ValueError("SG-49 run-world identity outside frozen development contract")
        row=_run_world(project_root=args.project.resolve(),source_seed=args.source_seed,ecology_seed=args.ecology_seed,mode=args.thought_mode,output_root=args.runtime_root,p=p);_write_json(args.output,row)
    else:
        print(json.dumps(assemble(record_dir=args.record_dir,output=args.output,project_root=args.project.resolve(),p=p),ensure_ascii=False,indent=2))

if __name__=="__main__": main()
