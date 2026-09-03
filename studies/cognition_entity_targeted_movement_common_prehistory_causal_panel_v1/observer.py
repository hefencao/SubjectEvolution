from __future__ import annotations
from typing import Any
import numpy as np
from se.policy import Action
from se.runtime.reproduction import reproduction_energy_requirement
from se.evolution.lifecycle import joint_reproduction_birth_request_indices
from studies.heredity_natal_dispersal_common_prehistory_causal_panel_v1.observer import (
    structural_signature_by_entity, spatial_snapshot, cross_structural_two_parent_birth_count,
)


def _row_by_id(sim: Any) -> dict[int, int]:
    rows = np.flatnonzero(sim.entities.alive).astype(np.int32)
    return {int(sim.entities.entity_id[r]): int(r) for r in rows.tolist()}


def _cell(sim: Any, row: int) -> tuple[int, int]:
    gx, gy = int(sim.cfg.world.grid_x), int(sim.cfg.world.grid_y)
    cx = int(np.floor(float(sim.entities.x[row]) / float(sim.cfg.world.width) * gx)) % gx
    cy = int(np.floor(float(sim.entities.y[row]) / float(sim.cfg.world.height) * gy)) % gy
    return cx, cy


def _distance(sim: Any, a: int, b: int) -> int:
    ax, ay = _cell(sim, a); bx, by = _cell(sim, b)
    gx, gy = int(sim.cfg.world.grid_x), int(sim.cfg.world.grid_y)
    dx = min((ax-bx) % gx, (bx-ax) % gx); dy = min((ay-by) % gy, (by-ay) % gy)
    return max(dx, dy)


def landmark_pair_poststep(sim: Any, pairs: tuple[tuple[int,int], ...]) -> dict[str, Any]:
    rows = _row_by_id(sim)
    contacts=[]; distances=[]; alive=[]
    for owner,target in pairs:
        ok=owner in rows and target in rows
        alive.append(bool(ok))
        if not ok:
            contacts.append(False); distances.append(None); continue
        d=_distance(sim, rows[owner], rows[target]); distances.append(int(d)); contacts.append(bool(d<=1))
    return {'alive_both':alive,'one_cell_contact':contacts,'distance_cells':distances}


def landmark_pair_detected(sim: Any, pairs: tuple[tuple[int,int], ...]) -> list[bool]:
    if sim.last_information is None or sim.last_active is None:
        return [False]*len(pairs)
    active=np.asarray(sim.last_active,dtype=np.int32)
    pos={int(sim.entities.entity_id[row]):i for i,row in enumerate(active.tolist()) if bool(sim.entities.alive[row])}
    ids=np.asarray(sim.last_information.partner_entity_id,dtype=np.uint64)
    mask=np.asarray(sim.last_information.partner_mask,dtype=bool)
    out=[]
    for owner,target in pairs:
        i=pos.get(owner)
        out.append(False if i is None else bool(np.any(mask[i] & (ids[i]==np.uint64(target)))))
    return out


def pre_step_reproduction_eligibility(sim: Any, pairs: tuple[tuple[int,int], ...]) -> list[list[bool]]:
    rows=_row_by_id(sim); out=[]
    for owner,target in pairs:
        vals=[]
        for eid in (owner,target):
            row=rows.get(eid)
            if row is None: vals.append(False); continue
            req=float(np.asarray(reproduction_energy_requirement(sim.entities.genotype[[row]],sim.cfg))[0])
            vals.append(bool(float(sim.entities.energy[row])>=req and float(sim.entities.fertility[row])>=0.5))
        out.append(vals)
    return out


def post_step_reproduction(sim: Any, pairs: tuple[tuple[int,int], ...]) -> dict[str, Any]:
    proposed=set(); accepted=set()
    if sim.last_intents is not None and sim.last_resolutions is not None:
        for i,a in enumerate(np.asarray(sim.last_intents.action).tolist()):
            if int(a)==int(Action.REPRODUCE):
                eid=int(np.asarray(sim.last_intents.carrier_id)[i]); proposed.add(eid)
                if bool(np.asarray(sim.last_resolutions.success)[i]): accepted.add(eid)
    joint_pairs:set[tuple[int,int]]=set()
    allocation=sim.last_birth_allocation
    if allocation is not None and allocation.requests.joint_participation is not None:
        joint=allocation.requests.joint_participation
        joint_reproduction_birth_request_indices(joint, expected_birth_count=int(allocation.size))
        for a,b in zip(np.asarray(joint.participant_a_entity_ids,dtype=np.uint64).tolist(),np.asarray(joint.participant_b_entity_ids,dtype=np.uint64).tolist(),strict=True):
            joint_pairs.add(tuple(sorted((int(a),int(b)))))
    return {
        'proposal_both':[owner in proposed and target in proposed for owner,target in pairs],
        'accepted_both':[owner in accepted and target in accepted for owner,target in pairs],
        'joint_realized':[tuple(sorted((owner,target))) in joint_pairs for owner,target in pairs],
        'joint_pairs':[list(x) for x in sorted(joint_pairs)],
    }


def anchor_structural_strata(sim: Any, pairs: tuple[tuple[int,int], ...]) -> dict[str, Any]:
    sig=structural_signature_by_entity(sim)
    diff=[bool(sig.get(a)!=sig.get(b)) if a in sig and b in sig else False for a,b in pairs]
    return {'structurally_different':diff,'different_fraction':float(sum(diff)/len(diff)) if diff else 0.0}

__all__=['landmark_pair_poststep','landmark_pair_detected','pre_step_reproduction_eligibility','post_step_reproduction','anchor_structural_strata','structural_signature_by_entity','spatial_snapshot','cross_structural_two_parent_birth_count']
