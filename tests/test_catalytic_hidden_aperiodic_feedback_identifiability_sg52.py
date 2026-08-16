from __future__ import annotations

from dataclasses import replace

from se.experiments import catalytic_hidden_aperiodic_feedback_identifiability_sg52 as sg52


def test_hidden_schedule_balanced_aperiodic_and_not_subject_visible() -> None:
    schedule = sg52.hidden_schedule(52001, sg52.DEVELOPMENT_EPISODES)
    assert schedule["balanced_high_low"] is True
    assert schedule["all_adjacent_pair_halves_reverse"] is True
    assert schedule["dwell_lengths_nonconstant"] is True
    assert schedule["subject_visible"] is False
    assert schedule["policy_consumer"] is False
    assert schedule["subject_graph_consumer"] is False
    assert schedule["feedback_consumer"] is False
    assert 0.0 <= schedule["best_tick_periodic_accuracy_max_p96"] <= 1.0


def test_hidden_schedule_source_specific() -> None:
    first = sg52.hidden_schedule(52001, sg52.DEVELOPMENT_EPISODES)
    second = sg52.hidden_schedule(52002, sg52.DEVELOPMENT_EPISODES)
    assert first["fingerprint"] != second["fingerprint"]


def test_feedback_history_does_not_read_current_hidden_or_draw() -> None:
    p = sg52.Parameters()
    prior = [True, True, False, True, False]
    first = sg52._policy_contained(
        "feedback-history", seed=1, orientation=0, episode=100, p=p, prior_contests=prior
    )
    second = sg52._policy_contained(
        "feedback-history", seed=999, orientation=1, episode=100, p=p, prior_contests=prior
    )
    assert first == second


def test_rest_signal_recoding_swaps_action_index_only() -> None:
    assert sg52._contained_action("rest-contained", True) != sg52._contained_action("signal-contained", True)
    assert sg52._contained_action("rest-contained", False) != sg52._contained_action("signal-contained", False)


def test_parameters_reject_result_rescue_changes() -> None:
    p = sg52.Parameters()
    p.validate()
    try:
        replace(p, high_contest_probability=0.95).validate()
    except ValueError:
        pass
    else:
        raise AssertionError("SG-52A must reject post-hoc contest-probability changes")


def test_formal_seed_panel_is_frozen_and_disjoint() -> None:
    assert sg52.FORMAL_SEEDS == sg52._derived_formal_seeds()
    assert not (set(sg52.FORMAL_SEEDS) & set(sg52.DEVELOPMENT_SEEDS))


def test_formal_record_summary_identity_guard() -> None:
    p = sg52.Parameters(episodes=sg52.FORMAL_EPISODES)
    source = {"seed": sg52.FORMAL_SEEDS[0], "gates": {"x": True}}
    try:
        sg52.summarize_sources(
            sources=[source],
            seeds=sg52.FORMAL_SEEDS,
            output_root=__import__("pathlib").Path("/tmp/never"),
            p=p,
            formal=True,
        )
    except ValueError:
        pass
    else:
        raise AssertionError("incomplete SG-52A formal records must be rejected")
