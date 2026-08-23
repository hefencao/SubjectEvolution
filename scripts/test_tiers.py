#!/usr/bin/env python3
"""Classify pytest files by repository validation ownership.

The core suite is the deterministic repository regression surface used by FULL.
Research suites are study/protocol-specific and must be run explicitly when the
corresponding study changes; they do not belong to every shared-runtime FULL.
Hardware tests require a device/driver contract and are owned by RELEASE parity.
"""
from __future__ import annotations

from pathlib import Path
import re
from typing import Iterable

TEST_SUITES = ("core", "research", "hardware", "all")

_RESEARCH_PREFIXES = (
    "test_catalytic_",
    "test_subject_vm_thought_event_",
    "test_subject_vm_thought_chain_",
    "test_subject_vm_communication_",
    "test_subject_vm_sg03_",
    "test_subject_vm_sg04_",
    "test_subject_vm_sg09_",
    "test_d1_",
    "test_d1u_",
    "test_d1v_",
    "test_d2_",
    "test_d3_",
    "test_d4_",
    "test_natural_event_",
)

_RESEARCH_EXACT = {
    "test_equilibrium_audit.py",
    "test_integrated_retention_audit.py",
    "test_interest_feedback_study.py",
    "test_local_event_counterfactual.py",
    "test_long_run_diagnostics.py",
    "test_multi_seed.py",
    "test_multichannel_interest_study.py",
    "test_paired_exploration.py",
    "test_phase_counterfactual.py",
    "test_reconnaissance_pressure_chain.py",
    "test_selection_validity.py",
    "test_source_health.py",
    "test_structure_env_analysis.py",
    "test_thought_event_causal_ancestry.py",
    # Study/protocol-specific regression surfaces that were historically named
    # like generic unit tests. They remain runnable in the research suite but do
    # not belong to every shared-runtime FULL.
    "test_equilibrium_flux.py",
    "test_integrated_baseline.py",
    "test_legacy_feedback_evolution_f0.py",
    "test_subject_vm_feedback_ingress_fbi2_source_health.py",
    "test_subject_vm_feedback_mixing_standing_variation.py",
    "test_subject_vm_feedback_relation_reachability.py",
    "test_subject_vm_feedback_structure_interaction_probe.py",
    "test_subject_vm_topology_evolution_sg06a_source_health.py",
    "test_subject_vm_graph_owned_modulation_readout_g12c.py",
    # PRED-OA0 is a frozen study contract.  Its target/source identity guard
    # must remain strict and is re-run with the study, not on every shared
    # runtime FULL after unrelated default-off evolution.
    "test_subject_vm_pred_oa0_objective_assessor.py",
}

_HARDWARE_EXACT = {"test_parity.py"}
_STAGE3C_RESEARCH = re.compile(
    r"^test_subject_vm_stage3c(?:9|1[1-9]|2[0-9]|3[2-9]|4[0-2])_"
)
_FEEDBACK_RESEARCH_PREFIXES = (
    "test_subject_vm_feedback_ingress_fbi3_",
    "test_subject_vm_feedback_ingress_fbi4",
    "test_subject_vm_feedback_ingress_fbi5",
    "test_subject_vm_feedback_mixing_interaction_selection",
)


def classify_test_file(path: str | Path) -> str:
    name = Path(path).name
    if name in _HARDWARE_EXACT:
        return "hardware"
    if name in _RESEARCH_EXACT:
        return "research"
    if name.startswith(_RESEARCH_PREFIXES):
        return "research"
    if _STAGE3C_RESEARCH.match(name):
        return "research"
    if name.startswith(_FEEDBACK_RESEARCH_PREFIXES):
        return "research"
    return "core"


def select_test_files(files: Iterable[Path], suite: str) -> list[Path]:
    if suite not in TEST_SUITES:
        raise ValueError(f"unsupported test suite: {suite!r}")
    ordered = sorted(files)
    if suite == "all":
        return ordered
    return [path for path in ordered if classify_test_file(path) == suite]


def suite_counts(files: Iterable[Path]) -> dict[str, int]:
    counts = {"core": 0, "research": 0, "hardware": 0}
    for path in files:
        counts[classify_test_file(path)] += 1
    counts["all"] = sum(counts.values())
    return counts
