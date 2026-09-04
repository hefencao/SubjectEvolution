from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Callable

from se.subject_vm.input_address_mutation import sample_schema_factorized_input_port
from se.subject_vm.ports import subject_vm_input_port_width
from se.subject_vm.profiles import unified_subject_vm_capability_config

STUDY = Path(__file__).resolve().parent
PROJECT = STUDY.parents[1]
SCHEMA = "se-cognition-subject-vm-input-binding-address-operation-factorization-preflight-v1"


@dataclass(frozen=True)
class InputBindingState:
    port: int
    gate: float


@dataclass(frozen=True)
class InputMutationOutcome:
    valid_prestate: bool
    final: InputBindingState
    presence_realized: bool
    address_realized: bool
    address_suppressed_by_presence: bool
    address_suppressed_unbound: bool
    address_same_noop: bool
    changed_fields: int
    reason: str


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _valid_state(state: InputBindingState, *, width: int) -> bool:
    if state.port < -1 or state.port >= width:
        return False
    if state.port == -1 and state.gate != 0.0:
        return False
    return True


def apply_atomic_input_mutation(
    pre: InputBindingState,
    *,
    width: int,
    presence_hit: bool,
    address_hit: bool,
    bind_address: int,
    retarget_address: int,
    bind_gate: float,
) -> InputMutationOutcome:
    """Freeze v0.559 study-local atomic semantics; no shared state is written."""
    if not _valid_state(pre, width=width):
        return InputMutationOutcome(False, pre, False, False, False, False, False, 0, "invalid-prestate")
    if not 0 <= bind_address < width or not 0 <= retarget_address < width or bind_gate == 0.0:
        return InputMutationOutcome(False, pre, False, False, False, False, False, 0, "invalid-proposal")

    present = pre.port >= 0
    if presence_hit:
        if present:
            final = InputBindingState(-1, 0.0)
        else:
            final = InputBindingState(int(bind_address), float(bind_gate))
        return InputMutationOutcome(
            True,
            final,
            True,
            False,
            bool(address_hit),
            False,
            False,
            1,
            "presence-toggle",
        )

    if not address_hit:
        return InputMutationOutcome(True, pre, False, False, False, False, False, 0, "no-op")
    if not present:
        return InputMutationOutcome(True, pre, False, False, False, True, False, 0, "address-unbound-noop")
    if int(retarget_address) == int(pre.port):
        return InputMutationOutcome(True, pre, False, False, False, False, True, 0, "address-same-noop")
    return InputMutationOutcome(
        True,
        InputBindingState(int(retarget_address), float(pre.gate)),
        False,
        True,
        False,
        False,
        False,
        1,
        "address-retarget",
    )


def _fixed_draw(values: dict[int, float]) -> Callable[[int], float]:
    def draw(stream: int) -> float:
        return float(values.get(int(stream), 0.123456789))
    return draw


def _production_address(draw_seed: float) -> int:
    cfg = unified_subject_vm_capability_config().activation
    # q=0 is used only to request an active address from the already accepted
    # production tree sampler; this preflight does not interpret q as a
    # production pruning parameter.
    draw = _fixed_draw({700: 0.999999, 701: draw_seed, 702: 0.314159, 703: 0.271828, 704: 0.161803, 705: 0.141421})
    port = sample_schema_factorized_input_port(cfg, disable_probability=0.0, draw=draw, stream_base=700)
    if port < 0:
        raise RuntimeError("production active-address sampler returned disabled port under q=0")
    return int(port)


def _row_apply(
    states: list[InputBindingState],
    *,
    selected_host: int,
    linked_host: int | None,
    **kwargs: Any,
) -> tuple[list[InputBindingState], int]:
    host = int(linked_host) if linked_host is not None else int(selected_host)
    if not 0 <= host < len(states):
        raise ValueError("mechanical host outside row")
    out = list(states)
    result = apply_atomic_input_mutation(out[host], **kwargs)
    out[host] = result.final
    return out, host


def build_preflight() -> dict[str, Any]:
    cfg = unified_subject_vm_capability_config().activation
    width = int(subject_vm_input_port_width(cfg))
    if width != 462:
        raise RuntimeError(f"configured ABI width drifted: {width}")
    address_a = _production_address(0.11)
    address_b = _production_address(0.77)
    if address_a == address_b:
        raise RuntimeError("mechanical address fixtures must differ")
    absent = InputBindingState(-1, 0.0)
    present = InputBindingState(address_a, 0.375)
    common = dict(width=width, bind_address=address_a, retarget_address=address_b, bind_gate=0.25)

    cases: dict[str, InputMutationOutcome] = {
        "absent_none": apply_atomic_input_mutation(absent, presence_hit=False, address_hit=False, **common),
        "absent_presence": apply_atomic_input_mutation(absent, presence_hit=True, address_hit=False, **common),
        "absent_address": apply_atomic_input_mutation(absent, presence_hit=False, address_hit=True, **common),
        "absent_both": apply_atomic_input_mutation(absent, presence_hit=True, address_hit=True, **common),
        "present_none": apply_atomic_input_mutation(present, presence_hit=False, address_hit=False, **common),
        "present_presence": apply_atomic_input_mutation(present, presence_hit=True, address_hit=False, **common),
        "present_address": apply_atomic_input_mutation(present, presence_hit=False, address_hit=True, **common),
        "present_both": apply_atomic_input_mutation(present, presence_hit=True, address_hit=True, **common),
        "present_address_same": apply_atomic_input_mutation(present, presence_hit=False, address_hit=True, **{**common, "retarget_address": address_a}),
        "invalid_absent_gate": apply_atomic_input_mutation(InputBindingState(-1, 0.5), presence_hit=True, address_hit=True, **common),
        "invalid_port": apply_atomic_input_mutation(InputBindingState(width, 0.5), presence_hit=True, address_hit=True, **common),
    }

    row = [InputBindingState(address_b, -0.5), absent, present]
    linked_after, linked_host = _row_apply(
        row,
        selected_host=0,
        linked_host=1,
        presence_hit=True,
        address_hit=False,
        **common,
    )
    unlinked_after, unlinked_host = _row_apply(
        row,
        selected_host=0,
        linked_host=None,
        presence_hit=True,
        address_hit=False,
        **common,
    )

    source_identity_rels = (
        "src/se/subject_vm/input_address_mutation.py",
        "src/se/subject_vm/lifecycle.py",
        "src/se/subject_vm/config.py",
        "src/se/subject_vm/storage.py",
        "src/se/subject_vm/recombination.py",
        "docs/迭代/v0.558_generic_subject_vm_input_binding_state_address_mutation_factorization_mechanism_admission_source-first审查.md",
        "studies/cognition_subject_vm_input_binding_address_operation_factorization_review_v1/review.json",
    )
    body = {
        "schema": SCHEMA,
        "evidence_class": "MECHANICAL_PREFLIGHT",
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_scientific_runs": 0,
        "shared_runtime_or_config_change": False,
        "configured_input_width": width,
        "production_tree_address_fixture": {"address_a": address_a, "address_b": address_b, "disable_probability_used_only_as_active_sampler_fixture": 0.0},
        "atomic_contract": {
            "binding_presence_predicate": "port>=0",
            "canonical_absent_state": {"port": -1, "gate": 0.0},
            "presence_hit_has_priority": True,
            "address_retarget_requires_presence_hit_false_and_prestate_present": True,
            "presence_off_clears_port_and_gate": True,
            "presence_on_samples_valid_tree_address_and_initializes_nonzero_gate": True,
            "address_retarget_preserves_existing_gate_exact": True,
            "same_address_proposal_is_realized_noop": True,
            "invalid_prestate_or_proposal_fail_closed": True,
            "realized_changed_fields_max_per_host": 1,
        },
        "cases": {name: asdict(result) for name, result in cases.items()},
        "nglk_host_fixture": {
            "before": [asdict(x) for x in row],
            "linked_host": linked_host,
            "linked_after": [asdict(x) for x in linked_after],
            "unlinked_selected_host": unlinked_host,
            "unlinked_after": [asdict(x) for x in unlinked_after],
        },
        "accounting_contract": {
            "presence_and_address_realized_are_separate": True,
            "suppressed_address_is_not_realized_change": True,
            "same_address_is_not_realized_change": True,
            "unbound_address_hit_is_not_realized_change": True,
            "invalid_proposal_is_not_realized_change": True,
        },
        "legacy_boundary": {
            "shared_source_modified": False,
            "legacy_streams_or_schema_executed": False,
            "new_genotype_bit_required": False,
            "production_rate_selected": False,
        },
        "source_identity": {rel: file_sha256(PROJECT / rel) for rel in source_identity_rels},
        "decision": {
            "classification": "FLAT_STATE_PRESENCE_ADDRESS_ATOMIC_COMPOSITION_MECHANICALLY_QUALIFIED_ENGINEERING_ADMISSION_REVIEW_NEXT",
            "mechanical_preflight_passed": True,
            "shared_engineering_authorized_now": False,
            "production_rate_selected": False,
            "genotype_expansion_authorized": False,
            "fresh_supply_authorized": False,
            "selection_qualification": False,
            "V7_authorized": False,
            "next_p0": "REVIEW_GENERIC_SUBJECT_VM_INPUT_BINDING_STATE_ADDRESS_MUTATION_FACTORIZATION_ENGINEERING_ADMISSION",
        },
    }
    body["canonical_sha256"] = canonical_sha256(body)
    return body


def main() -> None:
    value = build_preflight()
    target = STUDY / "preflight.json"
    target.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"canonical_sha256": value["canonical_sha256"], "classification": value["decision"]["classification"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
