from __future__ import annotations

from se.experiments import subject_vm_prediction_candidate_interpretation_pci0 as pci0


def test_pred_ci0_prereg_constants_are_stop_first_and_bounded() -> None:
    target = pci0.target_payload()
    assert target["development_seeds"] == list(range(68301, 68309))
    assert target["protocol"]["candidate_projection_used_during_training"] is False
    assert target["protocol"]["candidate_interpretation_used_during_training"] is False
    assert target["formal_evidence"] is False
    assert any("comparator" in line for line in target["stop_conditions"])
    assert "no candidate comparison/ranking" in target["claim_boundary"]


def test_pred_ci0_non_development_smoke_matches_frozen_mechanism_gates() -> None:
    seed = 999
    context = pci0.CONTEXTS[0]
    intact = pci0._train(seed=seed, heldout_fold=0, swap_action_slots=False)
    permuted = pci0._train(seed=seed, heldout_fold=0, swap_action_slots=True)
    record = {
        "seed": seed,
        "heldout_context": list(context),
        "heldout_direct_outcome_samples": 0,
        "intact_semantic_weights": pci0._semantic_weights(intact),
        "permuted_semantic_weights": pci0._semantic_weights(permuted),
        "probe": pci0._probe(intact, seed=seed, context=context, tick=399999),
        "permuted_probe": pci0._probe(permuted, seed=seed, context=context, tick=409999),
    }
    gates = pci0._gates_from_record(record, pci0.Parameters())
    assert all(gates.values()), gates
