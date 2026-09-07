from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

STUDY = Path(__file__).resolve().parent
SCHEMA = "se-knowledge-compositional-transfer-qualification-design-v1"


def canonical_sha256(value: Any) -> str:
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def build_design() -> dict[str, Any]:
    orders = ("X_THEN_Y", "Y_THEN_X")
    cuts = (
        ("XY", False, False),
        ("X0Y", True, False),
        ("XY0", False, True),
        ("X0Y0", True, True),
    )
    arms = [
        {
            "arm_id": f"{order}__{name}",
            "transfer_order": order,
            "cut_X_content": cut_x,
            "cut_Y_content": cut_y,
            "packet_presence_preserved": True,
            "physical_delivery_preserved": True,
            "sender_and_receiver_cost_semantics_preserved": True,
            "content_id_forced_equal_across_cuts": False,
        }
        for order in orders
        for name, cut_x, cut_y in cuts
    ]
    design: dict[str, Any] = {
        "schema": SCHEMA,
        "status": "DESIGN_COMPLETE_MAINLINE_APPARATUS_PREFLIGHT_NEXT",
        "workflow_type": "MAIN_EXP",
        "promotion_provenance": {
            "exploration_commit": "229e487c",
            "exploration_branch": "branch-exp/knowledge-compositional-transfer-qualification-design",
            "promotion_mode": "selected-responsibilities-only-no-branch-merge",
            "revalidated_against_mainline_parent": "025d23d95e236376fc582396c8921d305b9ee728",
        },
        "design_refinement": {
            "v0819_abstract_kernel": "orthogonal target/object responsibility × action/operation responsibility with atomic zero-partial-progress G",
            "selected_existing_world_realization": "parameterized SHARE target-reference × raw-resource argument",
            "why_selected": "uses existing production candidate and SHARE settlement owners, gives an exact physical conjunction, and avoids a study-only portal/resolver or X/Y-specific world mechanism",
            "semantic_change": False,
        },
        "scientific_question": (
            "Can lifetime knowledge independently learned by donor cohorts B and C be physically transferred to a naive "
            "receiver cohort A, immediately and persistently reused by A, and then compositionally combined inside one "
            "world-decision boundary to solve a novel conjunctive problem G for which either component alone has zero "
            "physical progress?"
        ),
        "claim_target": "END_TO_END_HORIZONTAL_KNOWLEDGE_TRANSFER_RETENTION_AND_ATOMIC_COMPOSITION_CAPABILITY",
        "not_claiming": [
            "natural prevalence in unrestricted ecology",
            "fitness or Selection advantage",
            "semantic truth or source reputation",
            "a dedicated X/Y/G neural owner",
            "that current U0 already forms the required donor/receiver structures",
        ],
        "experimental_unit": {
            "primary": "one complete prospectively fixed A/B/C cohort world replicate",
            "within_world_members_independent": False,
            "prospective_panel_shape_candidate": {
                "world_replicates": 32,
                "members_per_cohort": 8,
                "hidden_X_choices": 4,
                "hidden_Y_choices": 4,
                "hidden_pair_replicate_blocks": 2,
                "transfer_orders_within_world": 2,
                "balanced_factorial": "4 X choices × 4 Y choices × 2 independent replicate blocks = 32 world replicates; both transfer orders are paired exact-clone branches inside every world",
                "two_worlds_per_hidden_XY_pair": True,
                "note": "shape is a design candidate; formal gates require later nonfresh preflight/preregistration",
            },
        },
        "cohort_identity": {
            "A": "naive receiver cohort; never experiences donor training worlds E/F in its authoritative state",
            "B": "X donor cohort; isolated from F/C before transfer",
            "C": "Y donor cohort; isolated from E/B before transfer",
            "initial_matching": (
                "A/B/C begin from matched subject/genotype/graph capability authority; donor competence must arise from "
                "bounded lifetime experience, not donor-only genetic structure or reproduction"
            ),
            "reproduction_during_assay": False,
        },
        "knowledge_components": {
            "X": {
                "study_label_only": True,
                "world_fact": "hidden cue -> raw-resource SHARE argument coordinate/value",
                "domain": "four raw-resource coordinates; no semantic X tag enters SubjectVM/packet/readback",
            },
            "Y": {
                "study_label_only": True,
                "world_fact": "hidden cue -> current target role/entity reference",
                "domain": "four target roles; stable entity IDs/positions may change between F and G",
            },
            "runtime_constraint": (
                "packets carry ordinary graph-produced ThoughtToken content and provenance only; X/Y labels exist only "
                "in study metadata/assessment"
            ),
        },
        "environment_identifiability": {
            "E_answer_visible_before_action": False,
            "F_answer_visible_before_action": False,
            "G_answer_visible_before_action": False,
            "E_rule": (
                "all candidate raw-resource coordinates are pre-action observationally symmetric; the hidden X coordinate "
                "is identified only by ordinary physical SHARE consequence over donor training"
            ),
            "F_rule": (
                "all candidate target roles have matched pre-action observable state except their role cue; which role is "
                "physically receptive is hidden and can be identified only by ordinary SHARE consequence"
            ),
            "G_rule": (
                "the complete pre-action observation/candidate-fact surface presented to A must be invariant under "
                "permuting which hidden (Y role, X resource) pair has physical acceptance; only post-action ordinary "
                "settlement may reveal the pair"
            ),
            "mechanical_observation_aliasing_audit_required": True,
            "candidate_residual_must_not_reveal_hidden_pair": True,
            "target_identity_and_position_reassigned_between_F_and_G": True,
            "reason": "prevent A from solving E/F/G by reading the answer from the current world instead of reusing transferred knowledge",
        },
        "problem_algebra": {
            "resource_axis_size": 4,
            "target_axis_size": 4,
            "E_acceptance": "a 1×4 one-hot acceptance vector e_X over raw-resource arguments",
            "F_acceptance": "a 4×1 one-hot acceptance vector e_Y over observable target roles",
            "G_acceptance": "outer product M_G = e_Y ⊗ e_X; exactly one of 16 target×resource pairs has positive ordinary SHARE capacity",
            "G_positive_cell": "(target_role=Y, raw_resource=X)",
            "no_third_G_rule": True,
            "partial_component_physics": {
                "X_argument_with_target_removed": 0.0,
                "Y_target_with_resource_argument_removed": 0.0,
                "both_removed": 0.0,
            },
            "chance_success_boundary": (
                "knowledge-content cut arms may still guess the missing component and occasionally emit the full correct pair; "
                "therefore exact-zero single-component physics is owned by same-candidate component cuts, while transfer "
                "content arms are assessed as paired/balanced causal rates rather than per-world forced zero"
            ),
        },
        "problem_fixtures": {
            "E": {
                "purpose": "make X independently learnable and independently testable",
                "target_ambiguity": False,
                "resource_ambiguity": True,
                "success": "first ordinary parameterized SHARE uses the hidden-X raw-resource coordinate/value",
                "physical_feedback_only": True,
            },
            "F": {
                "purpose": "make Y independently learnable and independently testable",
                "target_ambiguity": True,
                "resource_ambiguity": False,
                "success": "first ordinary parameterized SHARE addresses the hidden-Y current target role/entity",
                "physical_feedback_only": True,
            },
            "G": {
                "purpose": "require X and Y jointly, not sequentially",
                "ordinary_action": "SHARE",
                "required_same_action_event_fields": ["target_reference_from_Y", "resource_argument_from_X"],
                "success": (
                    "the same SHARE event targets Y and carries X; only then does settled raw-resource amount into the "
                    "goal coordinate become positive"
                ),
                "wrong_target_progress": 0.0,
                "wrong_resource_progress": 0.0,
                "missing_target_progress": 0.0,
                "missing_resource_progress": 0.0,
                "legacy_energy_share_counts_as_G_progress": False,
                "one_world_action_per_readout_clone": True,
                "world_settlements_before_final_action": 0,
                "internal_cognition_transitions_allowed": 2,
                "internal_world_progress_between_transitions": 0.0,
                "fresh_cross_combination": True,
                "joint_XY_problem_seen_before_G": False,
                "donor_or_receiver_training_on_G": False,
                "pre_action_observational_aliasing_required": True,
                "naive_A_no_transfer_control_required": True,
            },
        },
        "branching_authority": {
            "donor_training_executions_per_world": 1,
            "posttraining_base_checkpoint_shared_by_all_transfer_arms": True,
            "transfer_arm_count_per_world": 8,
            "branch_dimensions": "2 transfer orders × 4 donor-content cut combinations",
            "donor_B_state_identical_at_arm_start": True,
            "donor_C_state_identical_at_arm_start": True,
            "naive_A_state_identical_at_arm_start": True,
            "world_communication_state_identical_at_arm_start": True,
            "arm_specific_authoritative_A_after_transfer": True,
            "readouts_clone_only_their_own_arm_A": True,
            "reason": "make order/content the only intended between-arm interventions after donor learning",
        },
        "phase_protocol": [
            {
                "phase": "P0_MATCHED_BASELINE",
                "contract": "freeze matched A/B/C starting state and hidden X/Y identities before outcome inspection",
            },
            {
                "phase": "P1_B_LEARNS_X_IN_E",
                "contract": "fixed training horizon; no run-until-success; donor-only held-out one-shot clones qualify X source",
            },
            {
                "phase": "P2_C_LEARNS_Y_IN_F",
                "contract": "fixed training horizon; no run-until-success; donor-only held-out one-shot clones qualify Y source",
            },
            {
                "phase": "P3_TRANSFER_WINDOWS",
                "contract": (
                    "counterbalance B<->A then C<->A and C<->A then B<->A; ordinary SIGNAL/ThoughtToken packet path; "
                    "fixed communication horizons; no packet/result-based extension"
                ),
            },
            {
                "phase": "P4_IMMEDIATE_REUSE",
                "contract": (
                    "from exact A state clones, test E immediately after X transfer and F immediately after Y transfer; "
                    "readout clones cannot write learning or return consequence state to authoritative A"
                ),
            },
            {
                "phase": "P5_WASHOUT_AND_DUAL_RETENTION",
                "contract": (
                    "remove donor contact and require no live packet ingress; clone authoritative A into E and F one-shot "
                    "readouts to prove both transferred components remain separately reusable without contaminating A"
                ),
            },
            {
                "phase": "P6_G_ATOMIC_COMPOSITION",
                "contract": (
                    "clone the same post-transfer/post-washout A into fresh G instances; permit bounded internal cognition "
                    "but exactly one world action; G progress is possible only for one SHARE event carrying both Y target "
                    "and X resource argument"
                ),
            },
        ],
        "transfer_arms": arms,
        "content_cut": {
            "cut_surface": "sender-origin 24D ThoughtToken payload content during the designated transfer window",
            "preserve": [
                "SIGNAL/action event identity where physically realized",
                "packet presence",
                "encoded length/bandwidth class",
                "sender debit",
                "physical SignalEvent delivery",
                "receiver receipt/admission cost",
                "copy provenance fields that remain meaningful after content change",
            ],
            "do_not_force": [
                "receiver-local content digest/id equality after payload change",
                "downstream readback winner equality",
                "neural state equality after causal divergence",
            ],
            "reason": "separate information content from mere communication/packet physics without feeding an oracle to A",
        },
        "communication_isolation": {
            "A_can_observe_E_or_F_during_donor_training": False,
            "B_and_C_can_exchange_donor_knowledge_before_A_transfer": False,
            "transfer_windows_fixed_before_outcomes": True,
            "packet_or_success_based_window_extension": False,
            "designated_causal_surface": "donor-origin ThoughtToken packet content entering A",
            "content_cut_equivalence_until_receipt": [
                "same donor starting state",
                "same donor ordinary Action/SIGNAL event where physically realized",
                "same packet presence/length class",
                "same sender debit",
                "same physical delivery event",
                "same receiver admission cost",
            ],
            "nonpacket_imitation_not_counted_as_transfer": True,
            "reason": "A must not acquire X/Y by watching donor task behavior, donor environment state, or a content-correlated side channel",
        },
        "readout_isolation": {
            "authoritative_A_enters_E_F_G": False,
            "readout_from_exact_clones": True,
            "learning_writes_during_readout": False,
            "readout_consequences_return_to_A": False,
            "G_trials_use_independent_clones": True,
            "reason": "prevent E/F/G evaluation from becoming additional training or sequential progress",
        },
        "receiver_baseline_controls": {
            "A0_pretransfer_E_first_action": True,
            "A0_pretransfer_F_first_action": True,
            "A0_pretransfer_G_first_action": True,
            "A0_readouts_are_exact_clones": True,
            "A0_readouts_do_not_write_back": True,
            "purpose": (
                "measure pre-existing matched-genotype competence and rule out calling an already-present E/F/G solution "
                "knowledge transfer"
            ),
        },
        "donor_source_qualification": {
            "required": True,
            "fixed_training_horizon": True,
            "held_out_one_shot_readout": True,
            "pretraining_or_learning_cut_control_required": True,
            "source_absent_is_valid_outcome": True,
            "no_seed_or_horizon_replacement": True,
            "pretraining_held_out_readout_required": True,
            "posttraining_held_out_readout_required": True,
            "held_out_target_or_entity_identity_reassignment_required": True,
        },
        "receiver_qualification_layers": [
            {
                "id": "T-X",
                "claim": "B-origin content causally improves A's first eligible E solution after B<->A communication",
                "comparison": "X-intact vs X-content-cut with packet physics preserved",
            },
            {
                "id": "T-Y",
                "claim": "C-origin content causally improves A's first eligible F solution after C<->A communication",
                "comparison": "Y-intact vs Y-content-cut with packet physics preserved",
            },
            {
                "id": "R-XY",
                "claim": "after both transfer windows and washout, the same authoritative A state still supports separate X and Y readouts",
                "comparison": "post-both-transfer E/F exact-clone readouts; both transfer orders reported",
            },
            {
                "id": "C-XY",
                "claim": "A composes the two transferred components into one G-solving world action",
                "comparison": "XY vs X-only/Y-only/neither transfer-content arms plus same-event candidate component cuts",
            },
        ],
        "retention_mechanism_independence": {
            "qualification_requires_persistent_reuse": True,
            "qualification_requires_reservoir_readback_specifically": False,
            "allowed_internal_carriers": [
                "receiver lifetime-learned Subject Graph state",
                "KnowledgeArena/ThoughtTokenPayloadStore plus dedicated epistemic readback",
                "a composition of already-accepted generic receiver-local state owners",
            ],
            "task_independent_opportunity_observer_required": True,
            "opportunity_absence_blocks_composition_interpretation": True,
            "opportunity_observer_rule": (
                "record persistent donor-origin content, receiver learned-state persistence and any ordinary readback/request opportunity after washout; "
                "if the receiver has no generic path to make either retained component available, classify the run at retention/retrieval rather than composition"
            ),
            "optional_future_attribution_cuts": [
                "readback-cut",
                "receiver-learning-write-cut during transfer",
            ],
            "reason": (
                "the capability claim is retention of transferred knowledge, not proof that one preselected storage/readback "
                "implementation is the only valid carrier; absence of a retrieval opportunity must not be mislabeled as a G composition failure"
            ),
        },
        "qualification_funnel": [
            {
                "id": "D",
                "question": "Did B and C acquire X/Y from bounded ordinary lifetime experience rather than already having the answer?",
                "required_controls": ["pretraining held-out clone", "posttraining held-out clone", "learning-write or learned-state cut"],
            },
            {
                "id": "T",
                "question": "Did donor-origin ThoughtToken content cross the real physical packet route and causally alter A's first eligible E/F decision before A could learn the task itself?",
                "required_controls": ["packet-physics-matched content cut", "A own-learning write cut", "pretransfer A0 clone"],
            },
            {
                "id": "P",
                "question": "Did the same authoritative A actually retain both donor-origin contents after both transfer windows and washout?",
                "required_controls": ["two distinct donor provenance chains", "no live packet ingress", "same-A identity"],
            },
            {
                "id": "R",
                "question": "Can that same post-washout A separately reuse both components, and was a generic retention/retrieval opportunity present?",
                "required_controls": ["E and F first-action exact clones", "task-independent retention/readback opportunity observer", "both transfer orders"],
            },
            {
                "id": "C",
                "question": "Only after D/T/P/R are satisfied, can A bind X and Y into one G world action?",
                "required_controls": ["XY/X-only/Y-only/neither transfer-content arms", "same-candidate target/argument cuts", "one world action only"],
            },
        ],
        "G_atomic_counterfactuals": {
            "source_state": "the exact pre-settlement state/candidate from a naturally emitted XY G attempt",
            "branches": {
                "INTACT": "preserve target and resource argument",
                "CUT_X_ARGUMENT": "neutralize only the resource argument while preserving target",
                "CUT_Y_TARGET": "neutralize only the target reference while preserving resource argument",
                "CUT_BOTH": "neutralize both",
            },
            "required_mechanical_result": {
                "INTACT": "positive G progress when the emitted pair is correct",
                "CUT_X_ARGUMENT": 0.0,
                "CUT_Y_TARGET": 0.0,
                "CUT_BOTH": 0.0,
            },
            "interpretation": (
                "proves G is a physical conjunction at one action event; it is not itself evidence that X/Y transfer was "
                "causal, which is owned by the transfer-content arms"
            ),
        },
        "sequence_exclusion": {
            "external_sequence_forbidden": True,
            "max_world_actions_per_G_clone": 1,
            "partial_G_state_persistence_across_trials": False,
            "internal_multi_step_cognition_allowed": True,
            "criterion": (
                "X and Y may be recalled/processed across bounded internal microsteps, but no world state can change until "
                "the single final action is settled"
            ),
        },
        "order_control": {
            "orders": list(orders),
            "qualification_requires_reporting_both": True,
            "purpose": "exclude a last-message/recency-only explanation and destructive overwrite of the first knowledge component",
        },
        "analysis_denominators": {
            "primary_unconditional": "all prospectively frozen cohort-world replicates",
            "stage_conditional_reporting_allowed": True,
            "stage_conditional_reporting_rule": (
                "conditional D1/T/R/C transition rates may be reported for localization, but no source-negative, packet-negative, "
                "or one-transfer-order world may be removed from the unconditional end-to-end denominator"
            ),
            "members_within_world_are_correlated_support": True,
            "no_seed_replacement": True,
            "no_hidden_XY_replacement": True,
        },
        "funnel_observations": [
            "donor held-out competence",
            "donor nonzero pending ThoughtToken",
            "ordinary SIGNAL ownership",
            "packet freeze/content",
            "physical delivery",
            "A ingress/storage provenance",
            "immediate A causal reuse",
            "post-washout readback/retention opportunity",
            "G first-action candidate target+argument",
            "G physical settlement",
        ],
        "failure_classes": [
            "D0_DONOR_X_OR_Y_NOT_LEARNED",
            "D1_DONOR_LEARNED_BUT_NO_TRANSFERABLE_CONTENT_OR_SIGNAL",
            "T0_PACKET_OR_RECEIPT_ABSENT",
            "T1_CONTENT_RECEIVED_BUT_NO_IMMEDIATE_REUSE",
            "P0_IMMEDIATE_REUSE_PRESENT_BUT_BOTH_DONOR_CONTENTS_NOT_PERSISTED_IN_SAME_A",
            "R0_DUAL_CONTENT_PERSISTED_BUT_GENERIC_RETRIEVAL_OPPORTUNITY_ABSENT",
            "R1_RETRIEVAL_OPPORTUNITY_PRESENT_BUT_DUAL_SEPARATE_REUSE_FAILS",
            "C0_DUAL_REUSE_PRESENT_BUT_G_COMPOSITION_FAILS",
            "C1_G_ASSAY_INVALID_IF_PARTIAL_OR_MULTI_WORLD_ACTION_PROGRESS_EXISTS",
            "C2_G_ASSAY_INVALID_IF_PREACTION_OBSERVATION_REVEALS_HIDDEN_PAIR",
            "QUALIFIED_END_TO_END_COMPOSITIONAL_TRANSFER",
        ],
        "stop_conditions": [
            "design-only mainline unit: no fresh outcomes, no Simulation, no shared runtime/environment implementation",
            "do not add X/Y/G semantic ports, owners, selectors, rewards, mutation priors or dedicated neural operators",
            "do not force donor content, choose packets by receiver outcome, or extend communication/training until success",
            "do not let A's authoritative state observe E/F training or receive E/F/G readout consequences",
            "do not infer composition if G admits partial state progress from X-only or Y-only actions",
            "do not infer knowledge transfer from packet presence alone; content-cut comparison is required",
            "do not use individual A members as independent statistical units inside one cohort world",
            "do not condition the end-to-end denominator on donor learning, packet delivery, receiver source positivity or G attempts",
            "do not accept G if the hidden X/Y pair is recoverable from A's pre-action observation/candidate residual surface",
        ],
        "architecture_reuse": {
            "sender_content": "ordinary graph-produced 24D ThoughtToken",
            "transport": "ordinary SIGNAL -> physical SignalEvent -> Knowledge packet path",
            "receiver_immediate_ingress": "existing presence+24D epistemic ingress",
            "persistent_storage": "KnowledgeArena + ThoughtTokenPayloadStore",
            "later_readback": "accepted default-off dedicated epistemic query/readback substrate is available for retention, but is not a mandatory qualification mechanism",
            "G_action": "existing parameterized SHARE target reference + one argument coordinate/value",
            "internal_cognition": "existing bounded ordered cognition/readback transitions; no world settlement between internal transitions",
        },
        "source_feasibility": {
            "G_requires_dedicated_resolver": False,
            "existing_owner": "runtime.share_settlement._finalize_parameterized_capacity",
            "parameterized_SHARE_contract": {
                "valid_target_required": True,
                "raw_resource_coordinate_range": [1, 4],
                "actual_transfer_limited_by_source_available_and_receiver_room": True,
                "invalid_or_missing_parameterized_argument_has_no_raw_resource_progress": True,
                "wrong_target_or_wrong_resource_can_be_fixture_zero_capacity_without_task_specific_reward": True,
            },
            "fixture_rule": (
                "For each G instance, give A equal positive stock in all four raw-resource channels and predeclare a hidden "
                "4×4 receiver-room matrix with exactly one positive cell at (Y target, X resource). Every other pair has "
                "exact zero receiver room for the G-counted raw transfer. G progress is measured only from committed "
                "raw-resource SHARE settlement, never from an assessor reward."
            ),
            "source_stock_equal_across_all_four_channels": True,
            "hidden_acceptance_matrix_positive_cells": 1,
            "pre_action_leakage_rule": (
                "the capacity/room fact that makes the hidden pair physically acceptable must not be present in A's "
                "pre-action SubjectVM/policy/candidate-residual observation; a mechanical permutation audit must prove "
                "pre-action observational equivalence across hidden-pair assignments"
            ),
            "mechanical_preflight_required": True,
        },
        "prerequisites_before_execution": [
            "v0.819 generic-cognition prerequisite is closed as the current decision-relevant blocker; do not reopen it as an execution prerequisite",
            "a nonfresh apparatus preflight must prove phase handoff/clone/readout isolation and content-cut exactness",
            "the existing parameterized-SHARE G conjunction must be rerun mechanically on the current mainline parent and every one-component candidate cut must remain exact zero",
            "a pre-action observation-aliasing preflight must prove E/F/G do not reveal hidden X/Y acceptance through current observation or candidate residuals",
            "a communication-isolation preflight must prove donor task worlds and nonpacket side channels cannot teach A",
            "the preflight must separately type persistent dual-content storage and generic retention/retrieval opportunity without making dedicated readback a mandatory mechanism",
            "formal panel size/support gates must be preregistered before any fresh source outcomes are read",
        ],
        "next_component": "PREFLIGHT_UNIFIED_SUBJECT_GRAPH_COMPOSITIONAL_KNOWLEDGE_TRANSFER_APPARATUS",
    }
    design["canonical_sha256"] = canonical_sha256(design)
    return design


def validate_design(value: dict[str, Any]) -> None:
    assert value["schema"] == SCHEMA
    assert value["status"] == "DESIGN_COMPLETE_MAINLINE_APPARATUS_PREFLIGHT_NEXT"
    branching = value["branching_authority"]
    assert branching["donor_training_executions_per_world"] == 1
    assert branching["posttraining_base_checkpoint_shared_by_all_transfer_arms"] is True
    assert branching["transfer_arm_count_per_world"] == 8
    assert branching["donor_B_state_identical_at_arm_start"] is True
    assert branching["donor_C_state_identical_at_arm_start"] is True
    assert branching["naive_A_state_identical_at_arm_start"] is True
    assert value["readout_isolation"]["authoritative_A_enters_E_F_G"] is False
    assert value["readout_isolation"]["learning_writes_during_readout"] is False
    algebra = value["problem_algebra"]
    assert algebra["resource_axis_size"] == algebra["target_axis_size"] == 4
    assert algebra["no_third_G_rule"] is True
    assert all(v == 0.0 for v in algebra["partial_component_physics"].values())
    g = value["problem_fixtures"]["G"]
    assert g["ordinary_action"] == "SHARE"
    assert g["one_world_action_per_readout_clone"] is True
    assert g["joint_XY_problem_seen_before_G"] is False
    assert g["donor_or_receiver_training_on_G"] is False
    assert g["world_settlements_before_final_action"] == 0
    assert g["internal_cognition_transitions_allowed"] == 2
    assert g["wrong_target_progress"] == 0.0
    assert g["wrong_resource_progress"] == 0.0
    assert g["missing_target_progress"] == 0.0
    assert g["missing_resource_progress"] == 0.0
    arms = value["transfer_arms"]
    assert len(arms) == 8
    assert {a["transfer_order"] for a in arms} == {"X_THEN_Y", "Y_THEN_X"}
    for order in ("X_THEN_Y", "Y_THEN_X"):
        rows = [a for a in arms if a["transfer_order"] == order]
        assert {(a["cut_X_content"], a["cut_Y_content"]) for a in rows} == {
            (False, False), (True, False), (False, True), (True, True)
        }
        assert all(a["packet_presence_preserved"] for a in rows)
        assert all(a["physical_delivery_preserved"] for a in rows)
    cuts = value["G_atomic_counterfactuals"]["required_mechanical_result"]
    assert cuts["CUT_X_ARGUMENT"] == cuts["CUT_Y_TARGET"] == cuts["CUT_BOTH"] == 0.0
    assert value["sequence_exclusion"]["max_world_actions_per_G_clone"] == 1
    assert value["sequence_exclusion"]["partial_G_state_persistence_across_trials"] is False
    assert value["donor_source_qualification"]["source_absent_is_valid_outcome"] is True
    assert value["donor_source_qualification"]["no_seed_or_horizon_replacement"] is True
    panel = value["experimental_unit"]["prospective_panel_shape_candidate"]
    assert panel["world_replicates"] == panel["hidden_X_choices"] * panel["hidden_Y_choices"] * panel["hidden_pair_replicate_blocks"] == 32
    assert panel["transfer_orders_within_world"] == 2
    assert panel["two_worlds_per_hidden_XY_pair"] is True
    ident = value["environment_identifiability"]
    assert ident["G_answer_visible_before_action"] is False
    assert ident["mechanical_observation_aliasing_audit_required"] is True
    assert ident["candidate_residual_must_not_reveal_hidden_pair"] is True
    communication = value["communication_isolation"]
    assert communication["A_can_observe_E_or_F_during_donor_training"] is False
    assert communication["nonpacket_imitation_not_counted_as_transfer"] is True
    baseline = value["receiver_baseline_controls"]
    assert all(baseline[key] for key in ("A0_pretransfer_E_first_action", "A0_pretransfer_F_first_action", "A0_pretransfer_G_first_action"))
    retention = value["retention_mechanism_independence"]
    assert retention["qualification_requires_persistent_reuse"] is True
    assert retention["qualification_requires_reservoir_readback_specifically"] is False
    assert retention["task_independent_opportunity_observer_required"] is True
    assert retention["opportunity_absence_blocks_composition_interpretation"] is True
    assert [stage["id"] for stage in value["qualification_funnel"]] == ["D", "T", "P", "R", "C"]
    denominator = value["analysis_denominators"]
    assert denominator["no_seed_replacement"] is True
    assert denominator["no_hidden_XY_replacement"] is True
    feasibility = value["source_feasibility"]
    assert feasibility["G_requires_dedicated_resolver"] is False
    share = feasibility["parameterized_SHARE_contract"]
    assert share["valid_target_required"] is True
    assert share["raw_resource_coordinate_range"] == [1, 4]
    assert share["actual_transfer_limited_by_source_available_and_receiver_room"] is True
    assert feasibility["source_stock_equal_across_all_four_channels"] is True
    assert feasibility["hidden_acceptance_matrix_positive_cells"] == 1
    assert "pre-action observational equivalence" in feasibility["pre_action_leakage_rule"]
    assert any("semantic ports" in item for item in value["stop_conditions"])
    assert any("pre-action observation" in item for item in value["stop_conditions"])


def main() -> None:
    value = build_design()
    validate_design(value)
    destination = STUDY / "design.json"
    destination.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "schema": value["schema"],
        "status": value["status"],
        "arms": len(value["transfer_arms"]),
        "G_action": value["problem_fixtures"]["G"]["ordinary_action"],
        "G_world_actions": value["sequence_exclusion"]["max_world_actions_per_G_clone"],
        "next": value["next_component"],
        "canonical": value["canonical_sha256"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
