"""Machine-readable project state governance for SubjectEvolution.

The state plane indexes current capability, experiments, explanations, decisions,
and evidence.  It intentionally does not replace the long-form Markdown owners;
it makes their current relationships machine-checkable so a new agent does not
reconstruct project state from whichever prose happened to be read last.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import subprocess
from typing import Any, Iterable

from .historical_target_provenance import verify_historical_target_source_identity
from .line_budget import evaluate_line_budgets


REQUIRED_REGISTRIES = (
    "state/capability_registry.json",
    "state/experiment_registry.json",
    "state/hypothesis_ledger.json",
    "state/decision_ledger.json",
    "state/evidence_ledger.json",
)
OPTIONAL_STATE = ("state/governance_incidents.json",)
CANONICAL_FAILURE_CLASSES = (
    "A_signal_exposure_insufficient",
    "B_owner_missing",
    "C_value_system_absent",
    "D_selection_pressure_insufficient",
    "E_task_not_identifiable",
)
IMPLEMENTED_CHECK_IDS = {
    "G001", "G002", "G003", "G004", "G005", "G006", "G007", "G008", "G009", "G010", "G011",
    "G012", "G013", "G014", "G015", "G016"
}
_FORMAL_CLASSES = {"FORMAL", "FORMAL_DIAGNOSTIC"}
_PREREG_STATUSES = {"PREREGISTERED", "FORMAL_READY", "RUNNING", "COMPLETE", "FORMAL_QUALIFIED", "FORMAL_NEGATIVE"}
_DUPLICATE_SUFFIX = re.compile(r"\(\d+\)(?=\.[^.]+$|$)")
_LEGACY_UNVERIFIABLE_EXTERNAL_EVIDENCE = frozenset({"EVID-PRED-OA0-DEVELOPMENT"})


def _git(project: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        ("git", *args), cwd=project, text=True, capture_output=True, check=False
    )
    if check and result.returncode:
        raise ValueError(result.stderr.strip() or result.stdout.strip() or f"git {' '.join(args)} failed")
    return result


def _git_text(project: Path, *args: str) -> str:
    return _git(project, *args).stdout.strip()


def _load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"missing machine state file: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid machine state JSON {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"invalid machine state {path}: expected object")
    return value


def load_state(project: Path) -> dict[str, dict[str, Any]]:
    files = ("state/governance_manifest.json", *REQUIRED_REGISTRIES, *OPTIONAL_STATE)
    return {relative: _load_json(project / relative) for relative in files}


def _unique_by_id(entries: list[Any], *, label: str, key: str = "id") -> tuple[dict[str, dict[str, Any]], list[str]]:
    errors: list[str] = []
    indexed: dict[str, dict[str, Any]] = {}
    for item in entries:
        if not isinstance(item, dict) or not item.get(key):
            errors.append(f"{label} contains an entry without {key}")
            continue
        identity = str(item[key])
        if identity in indexed:
            errors.append(f"{label} contains duplicate {key} {identity}")
        indexed[identity] = item
    return indexed, errors


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _evidence_artifact_errors(
    project: Path, evidence_id: str, evidence: dict[str, Any]
) -> list[str]:
    """Validate durable evidence references without owning external result storage.

    Repository-relative artifacts are durable project authority and therefore must
    exist in the current checkout. Absolute artifacts intentionally point into a
    project-external result root; those files may be garbage-collected after their
    compact evidence has been frozen, so G006 validates root lineage plus stored
    SHA-256 identity instead of requiring the historical external file to remain
    live on every machine forever.
    """
    errors: list[str] = []
    checksum_bound = any(
        key.endswith("_sha256")
        and isinstance(value, str)
        and re.fullmatch(r"[0-9a-fA-F]{64}", value)
        for key, value in evidence.items()
    )
    legacy_identity_acknowledged = (
        evidence_id in _LEGACY_UNVERIFIABLE_EXTERNAL_EVIDENCE
        and evidence.get("external_artifact_identity_status")
        == "LEGACY_RECORDED_CHECKSUM_UNVERIFIABLE"
        and any(
            key.endswith("_sha256") and isinstance(value, str) and bool(value.strip())
            for key, value in evidence.items()
        )
    )
    raw_root = evidence.get("result_root")
    external_root = Path(str(raw_root)).expanduser() if raw_root else None
    saw_external = False

    for raw_artifact in evidence.get("artifacts", []):
        artifact = Path(str(raw_artifact)).expanduser()
        if not artifact.is_absolute():
            if artifact.parts and artifact.parts[0] == ".validation":
                errors.append(
                    f"G006 {evidence_id}: ephemeral .validation artifact cannot be durable evidence: {raw_artifact}"
                )
            elif ".." in artifact.parts:
                errors.append(
                    f"G006 {evidence_id}: relative artifact escapes project: {raw_artifact}"
                )
            elif not (project / artifact).is_file():
                errors.append(f"G006 {evidence_id}: missing artifact {raw_artifact}")
            continue

        saw_external = True
        if external_root is None or not external_root.is_absolute():
            errors.append(
                f"G006 {evidence_id}: external artifact requires absolute result_root: {raw_artifact}"
            )
            continue
        artifact_resolved = artifact.resolve(strict=False)
        root_resolved = external_root.resolve(strict=False)
        try:
            artifact_resolved.relative_to(root_resolved)
        except ValueError:
            errors.append(
                f"G006 {evidence_id}: external artifact is outside result_root: {raw_artifact}"
            )

    if saw_external and not (checksum_bound or legacy_identity_acknowledged):
        errors.append(
            f"G006 {evidence_id}: external artifact requires checksum-bound evidence metadata"
        )
    return errors


def delivery_name_error(path: Path) -> str | None:
    if _DUPLICATE_SUFFIX.search(path.name):
        return f"duplicate-style suffix is forbidden in authoritative delivery name: {path.name}"
    if path.suffix.lower() == ".zip" and path.name.startswith("SubjectEvolution_") and " " in path.name:
        return f"SubjectEvolution delivery zip contains spaces: {path.name}"
    return None


def validate_handoff_text(project: Path, handoff_path: Path, state: dict[str, dict[str, Any]] | None = None) -> list[str]:
    state = state or load_state(project)
    manifest = state["state/governance_manifest.json"]
    text = handoff_path.read_text(encoding="utf-8") if handoff_path.is_file() else ""
    errors: list[str] = []
    required = [
        "state/governance_manifest.json",
        "state/capability_registry.json",
        "state/experiment_registry.json",
        "state/hypothesis_ledger.json",
        "state/decision_ledger.json",
        "state/evidence_ledger.json",
    ]
    required.extend(str(x) for x in manifest.get("handoff_required_tokens", []))
    alignment = manifest.get("alignment_authority", {})
    required.extend(str(x) for x in alignment.get("always_read", []))
    required.extend(str(x) for x in alignment.get("active_read", []))
    experiments_doc = state["state/experiment_registry.json"]
    active_id = manifest.get("active_experiment_id")
    if active_id:
        active_exp = next(
            (item for item in experiments_doc.get("experiments", []) if isinstance(item, dict) and item.get("id") == active_id),
            None,
        )
        if active_exp and active_exp.get("source_doc"):
            required.append(str(active_exp["source_doc"]))
    for token in required:
        if token and token.lower() not in text.lower():
            errors.append(f"G010 handoff missing required state/purpose token: {token}")
    return errors


def governance_check(
    project_root: str | Path,
    *,
    delivery_paths: Iterable[str | Path] = (),
    handoff_path: str | Path | None = None,
) -> dict[str, Any]:
    project = Path(project_root).resolve()
    state = load_state(project)
    manifest = state["state/governance_manifest.json"]
    capabilities_doc = state["state/capability_registry.json"]
    experiments_doc = state["state/experiment_registry.json"]
    hypotheses_doc = state["state/hypothesis_ledger.json"]
    decisions_doc = state["state/decision_ledger.json"]
    evidence_doc = state["state/evidence_ledger.json"]
    incidents_doc = state["state/governance_incidents.json"]

    errors: list[str] = []
    checks: dict[str, str] = {}

    # G001: the state epoch must be rooted in the current Git history.
    epoch = str(manifest.get("state_epoch_source_head", ""))
    if not epoch:
        errors.append("G001 missing state_epoch_source_head")
    else:
        exists = _git(project, "cat-file", "-e", f"{epoch}^{{commit}}", check=False)
        ancestor = _git(project, "merge-base", "--is-ancestor", epoch, "HEAD", check=False) if exists.returncode == 0 else exists
        if exists.returncode or ancestor.returncode:
            errors.append(f"G001 state epoch {epoch} is not an ancestor of HEAD")
        else:
            checks["G001"] = "state epoch is an ancestor of HEAD"

    # G002: canonical five registries and state-first authority ordering.
    if tuple(manifest.get("required_machine_state", ())) != REQUIRED_REGISTRIES:
        errors.append("G002 required_machine_state must list the five canonical registries in canonical order")
    tracked = {item for item in _git(project, "ls-files", "-z").stdout.split("\0") if item}
    required_tracked = {"state/governance_manifest.json", *REQUIRED_REGISTRIES, *OPTIONAL_STATE}
    missing_tracked = sorted(required_tracked - tracked)
    if missing_tracked:
        errors.append(f"G002 machine state files are not Git-tracked: {missing_tracked}")
    authority = list(manifest.get("authority_order", []))
    expected_prefix = ["state/governance_manifest.json", *REQUIRED_REGISTRIES]
    if authority[: len(expected_prefix)] != expected_prefix:
        errors.append("G002 authority_order must begin with manifest + five machine registries")
    else:
        checks["G002"] = "machine state is the first-read authority plane"

    experiments, more = _unique_by_id(experiments_doc.get("experiments", []), label="experiment registry")
    errors.extend(more)
    evidence, more = _unique_by_id(evidence_doc.get("evidence", []), label="evidence ledger")
    errors.extend(more)
    decisions, more = _unique_by_id(decisions_doc.get("decisions", []), label="decision ledger")
    errors.extend(more)
    capabilities, more = _unique_by_id(capabilities_doc.get("capabilities", []), label="capability registry")
    errors.extend(more)

    hypothesis_entries: list[dict[str, Any]] = []
    issues, more = _unique_by_id(hypotheses_doc.get("issues", []), label="hypothesis issues", key="issue_id")
    errors.extend(more)
    for issue in issues.values():
        items = issue.get("competing_explanations", [])
        if issue.get("status") in {"ACTIVE", "FAILED_UNRESOLVED", "DIAGNOSTIC"}:
            present = {str(item.get("class")) for item in items if isinstance(item, dict)}
            missing = [item for item in CANONICAL_FAILURE_CLASSES if item not in present]
            if missing:
                errors.append(f"G004 {issue['issue_id']}: missing canonical competing explanations {missing}")
        hypothesis_entries.extend(item for item in items if isinstance(item, dict))
    hypotheses, more = _unique_by_id(hypothesis_entries, label="competing explanations")
    errors.extend(more)

    # G003: current/next experiment state agrees across machine registries and status navigation.
    active = manifest.get("active_experiment_id")
    if active != experiments_doc.get("active_experiment_id"):
        errors.append("G003 active_experiment_id differs between manifest and experiment registry")
    active_task = manifest.get("active_task")
    if active is not None and isinstance(active_task, dict) and active_task.get("id") != active:
        errors.append("G003 active_task.id differs from active_experiment_id")
    next_ids = list(manifest.get("next_experiment_ids", []))
    if next_ids != list(experiments_doc.get("next_experiment_ids", [])):
        errors.append("G003 next_experiment_ids differ between manifest and experiment registry")
    if active is not None and active not in experiments:
        errors.append(f"G003 active experiment {active!r} is not registered")
    hard_blocks = set(str(x) for x in manifest.get("hard_blocks", []))
    if active in hard_blocks:
        errors.append(f"G003 active experiment {active} is also hard-blocked")
    for item in next_ids:
        if item not in experiments:
            errors.append(f"G003 next experiment {item} is not registered")
        if item in hard_blocks:
            errors.append(f"G003 next experiment {item} is hard-blocked")
    status_text = (project / "docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    if "state/governance_manifest.json" not in status_text:
        errors.append("G003 PROJECT_STATUS does not name state/governance_manifest.json as current state entry")
    for item in next_ids:
        if item not in status_text:
            errors.append(f"G003 PROJECT_STATUS does not name next experiment {item}")
    if not any(message.startswith("G003") for message in errors):
        checks["G003"] = "active/next state agrees across machine registry and PROJECT_STATUS"

    # G004: stop-first design and explanation competition.
    for exp_id, exp in experiments.items():
        status = str(exp.get("status", ""))
        if status in _PREREG_STATUSES:
            if not exp.get("stop_conditions"):
                errors.append(f"G004 {exp_id}: stop_conditions missing")
            if not exp.get("support_conditions"):
                errors.append(f"G004 {exp_id}: support_conditions missing")
            if len(exp.get("discriminates_explanations", [])) < 2:
                errors.append(f"G004 {exp_id}: must discriminate at least two competing explanations")
        for hyp_id in exp.get("discriminates_explanations", []):
            if hyp_id not in hypotheses:
                errors.append(f"G004 {exp_id}: unknown competing explanation {hyp_id}")
        source_doc = exp.get("source_doc")
        if source_doc and not (project / str(source_doc)).is_file():
            errors.append(f"G004 {exp_id}: missing source_doc {source_doc}")
        if exp.get("stop_first_enforced") and source_doc and (project / str(source_doc)).is_file():
            text = (project / str(source_doc)).read_text(encoding="utf-8")
            stop_markers = ("## 停止条件", "## Stop conditions", "## Stop condition")
            support_markers = ("## 支持条件", "## Support conditions", "## Support condition")
            protocol_markers = ("## 协议", "## Protocol", "## Frozen substrate", "## 实验设计")
            stop_pos = min((text.find(x) for x in stop_markers if text.find(x) >= 0), default=-1)
            support_pos = min((text.find(x) for x in support_markers if text.find(x) >= 0), default=-1)
            protocol_pos = min((text.find(x) for x in protocol_markers if text.find(x) >= 0), default=-1)
            if stop_pos < 0 or support_pos < 0 or stop_pos > support_pos or (protocol_pos >= 0 and stop_pos > protocol_pos):
                errors.append(f"G004 {exp_id}: stop conditions must appear before support/protocol")
    if not any(message.startswith("G004") for message in errors):
        checks["G004"] = "registered executable experiments are stop-first and explanation-discriminating"

    # G005: new mechanism admission gate.
    proposals = hypotheses_doc.get("mechanism_proposals", [])
    for proposal in proposals:
        if not isinstance(proposal, dict):
            errors.append("G005 mechanism proposal must be an object")
            continue
        status = str(proposal.get("status", ""))
        if status in {"HYPOTHESIS_ONLY", "REJECTED", "PARKED"}:
            continue
        missing = [
            key for key in ("mechanism_kind", "unexplained_observation_evidence_ids", "existing_mechanisms_inadequate_reason")
            if not proposal.get(key)
        ]
        if missing:
            errors.append(f"G005 mechanism proposal {proposal.get('id', '<unknown>')} missing admission fields {missing}")
        for ev_id in proposal.get("unexplained_observation_evidence_ids", []):
            if ev_id not in evidence:
                errors.append(f"G005 mechanism proposal {proposal.get('id')} references unknown evidence {ev_id}")
    for exp_id, exp in experiments.items():
        if exp.get("new_mechanism") is True:
            admission = exp.get("mechanism_admission", {})
            if not admission.get("unexplained_observation_evidence_ids") or not admission.get("existing_mechanisms_inadequate_reason"):
                errors.append(f"G005 {exp_id}: new mechanism lacks unexplained observation + existing-mechanism inadequacy")
    if not any(message.startswith("G005") for message in errors):
        checks["G005"] = "new mechanisms stay hypothesis-only until an unexplained observation admits them"

    # G006: evidence class / target / cross-link discipline.
    for ev_id, ev in evidence.items():
        exp_id = ev.get("experiment_id")
        if exp_id and exp_id not in experiments:
            errors.append(f"G006 {ev_id}: unknown experiment {exp_id}")
        if ev.get("class") in _FORMAL_CLASSES and not ev.get("preregistration_commit"):
            errors.append(f"G006 {ev_id}: formal evidence lacks preregistration_commit")
        errors.extend(_evidence_artifact_errors(project, ev_id, ev))
    for exp_id, exp in experiments.items():
        target_path = exp.get("target_path")
        target_identity = exp.get("target_identity")
        if target_path:
            path = project / str(target_path)
            if not path.is_file():
                errors.append(f"G006 {exp_id}: target_path missing: {target_path}")
            elif target_identity:
                try:
                    target_doc = _load_json(path)
                except ValueError as exc:
                    errors.append(f"G006 {exp_id}: {exc}")
                else:
                    embedded = target_doc.get("canonical_sha256", target_doc.get("target_sha256"))
                    if embedded != target_identity:
                        errors.append(f"G006 {exp_id}: stale target identity {embedded!r} != {target_identity!r}")
        for ev_id in exp.get("evidence_ids", []):
            if ev_id not in evidence:
                errors.append(f"G006 {exp_id}: unknown evidence {ev_id}")
    for dec_id, decision in decisions.items():
        source_doc = decision.get("source_doc")
        if source_doc and not (project / str(source_doc)).is_file():
            errors.append(f"G006 {dec_id}: missing source_doc {source_doc}")
        for ev_id in decision.get("evidence_ids", []):
            if ev_id not in evidence:
                errors.append(f"G006 {dec_id}: unknown evidence {ev_id}")
    for cap_id, cap in capabilities.items():
        for ev_id in cap.get("evidence_ids", []):
            if ev_id not in evidence:
                errors.append(f"G006 {cap_id}: unknown evidence {ev_id}")
    for hyp_id, hyp in hypotheses.items():
        for ev_id in hyp.get("evidence_ids", []):
            if ev_id not in evidence:
                errors.append(f"G006 {hyp_id}: unknown evidence {ev_id}")
        for exp_id in hyp.get("next_experiment_ids", []):
            if exp_id not in experiments:
                errors.append(f"G006 {hyp_id}: unknown next experiment {exp_id}")
    if not any(message.startswith("G006") for message in errors):
        checks["G006"] = "formal/development evidence, target identities, and state cross-links are consistent"

    # G007: worker flags are machine-owned execution requirements.
    for exp_id, exp in experiments.items():
        policy = exp.get("resource_policy", {})
        if policy.get("parallel_workers_required"):
            runbook = exp.get("runbook")
            flags = list(policy.get("required_worker_flags", ["--max-workers"]))
            if not runbook or not (project / str(runbook)).is_file():
                errors.append(f"G007 {exp_id}: parallel experiment runbook missing")
            else:
                text = (project / str(runbook)).read_text(encoding="utf-8")
                missing = [flag for flag in flags if flag not in text]
                if missing:
                    errors.append(f"G007 {exp_id}: runbook missing worker flag(s) {missing}")
    if not any(message.startswith("G007") for message in errors):
        checks["G007"] = "registered parallel runbooks carry required worker flags"

    # G008: local generated outputs do not silently become repo state.
    dirty_generated = _git(project, "status", "--porcelain", "--untracked-files=all", "--", "runs", "results", check=False).stdout.strip()
    if dirty_generated:
        errors.append("G008 uncommitted generated output is inside repo runs/results:\n" + dirty_generated)
    else:
        checks["G008"] = "no uncommitted generated runs/results are inside the repository"

    # G009: second occurrence -> automation assessment.
    for incident in incidents_doc.get("incidents", []):
        if int(incident.get("occurrences_at_least", 0)) < 2:
            continue
        automation = incident.get("automation", {})
        status = automation.get("status")
        if status not in {"IMPLEMENTED", "EVALUATED_INFEASIBLE"}:
            errors.append(f"G009 {incident.get('id')}: second occurrence lacks automation assessment")
        if status == "IMPLEMENTED":
            ids = set(str(item) for item in automation.get("check_ids", []))
            commands = [str(item) for item in automation.get("commands", []) if str(item).strip()]
            unknown_ids = ids - IMPLEMENTED_CHECK_IDS
            if unknown_ids:
                errors.append(f"G009 {incident.get('id')}: automation check IDs unknown: {sorted(unknown_ids)}")
            if not ids and not commands:
                errors.append(f"G009 {incident.get('id')}: implemented automation needs check_ids or commands")
            for command in commands:
                executable = command.split()[0]
                if executable.startswith(("scripts/", "src/")) and not (project / executable).is_file():
                    errors.append(f"G009 {incident.get('id')}: automation command owner missing: {executable}")
    if not any(message.startswith("G009") for message in errors):
        checks["G009"] = "all repeated-error classes have an automation assessment"

    # G010: authoritative delivery names and optional handoff purpose/state-first verification.
    for raw in delivery_paths:
        problem = delivery_name_error(Path(raw))
        if problem:
            errors.append("G010 " + problem)
    if handoff_path is not None:
        errors.extend(validate_handoff_text(project, Path(handoff_path).expanduser().resolve(), state))
    if not any(message.startswith("G010") for message in errors):
        checks["G010"] = "delivery names are canonical; handoff validator is available/clean when supplied"

    # G011: operator replay entry/output must remain single-owner and concise.
    workflow = (project / "docs/WORKFLOW_PROFILES.md").read_text(encoding="utf-8")
    workspace_cli = (project / "src/se/cmd/workspace.py").read_text(encoding="utf-8")
    replay_tokens = (
        "se-workspace patch replay --project . --dry-run",
        "subject_evolution_patch_replay_report.json",
    )
    for token in replay_tokens:
        if token not in workflow:
            errors.append(f"G011 workflow lost canonical replay token: {token}")
    for token in ("DRY-RUN OK:", "OK: exact replay"):
        if token not in workspace_cli:
            errors.append(f"G011 workspace CLI lost concise replay summary token: {token}")
    if not any(message.startswith("G011") for message in errors):
        checks["G011"] = "patch replay keeps one canonical operator entry and concise summary output"

    # G012: persistent direction/alignment authority must be concrete, tracked,
    # research-line resolved, and part of the mandatory first-read order.
    alignment = manifest.get("alignment_authority", {})
    always_read = [str(item) for item in alignment.get("always_read", [])]
    active_read = [str(item) for item in alignment.get("active_read", [])]
    required_alignment = [*always_read, *active_read]
    if not always_read:
        errors.append("G012 alignment_authority.always_read must name at least one durable cross-iteration anchor")
    if len(required_alignment) != len(set(required_alignment)):
        errors.append("G012 alignment authority paths must be unique")
    for relative in required_alignment:
        if not (project / relative).is_file():
            errors.append(f"G012 missing alignment authority file {relative}")
        if relative not in tracked:
            errors.append(f"G012 alignment authority is not Git-tracked: {relative}")
    research_line = str(manifest.get("active_research_line", ""))
    line_key = research_line.split("-", 1)[0] if research_line else ""
    line_map = alignment.get("research_line_map", {})
    mapped = [str(item) for item in line_map.get(line_key, [])] if isinstance(line_map, dict) else []
    if active_read != mapped:
        errors.append(
            f"G012 active_read does not exactly match research_line_map[{line_key!r}]: "
            f"active_read={active_read}, mapped={mapped}"
        )
    authority_positions = [authority.index(item) for item in required_alignment if item in authority]
    if len(authority_positions) != len(required_alignment):
        missing = [item for item in required_alignment if item not in authority]
        errors.append(f"G012 alignment authority missing from authority_order: {missing}")
    elif authority_positions != sorted(authority_positions):
        errors.append("G012 alignment authority order differs from manifest alignment_authority order")
    active_source_doc = None
    if active is not None and active in experiments:
        active_source_doc = experiments[active].get("source_doc")
        if not active_source_doc:
            errors.append(f"G012 active experiment {active} has no concrete source_doc")
        elif str(active_source_doc) not in tracked:
            errors.append(f"G012 active experiment source_doc is not Git-tracked: {active_source_doc}")
    if not any(message.startswith("G012") for message in errors):
        checks["G012"] = "cross-iteration alignment and active experiment source are concrete tracked first-read authorities"

    # G013: only manifest-selected decisions are current directives.  A stale
    # ledger row may remain historical, but it cannot still be selected as an
    # active decision after being superseded/completed.
    active_decision_ids = [str(item) for item in manifest.get("active_decision_ids", [])]
    if not active_decision_ids:
        errors.append("G013 active_decision_ids must explicitly select current decision authority")
    if len(active_decision_ids) != len(set(active_decision_ids)):
        errors.append("G013 active_decision_ids contains duplicates")
    stale_markers = ("SUPERSEDED", "REJECTED", "RETIRED")
    for decision_id in active_decision_ids:
        decision = decisions.get(decision_id)
        if decision is None:
            errors.append(f"G013 unknown active decision {decision_id}")
            continue
        status = str(decision.get("status", "")).upper()
        if any(marker in status for marker in stale_markers):
            errors.append(f"G013 selected active decision {decision_id} is stale: status={status}")
    if not any(message.startswith("G013") for message in errors):
        checks["G013"] = "manifest explicitly selects current decisions and excludes superseded directives"

    # G014: active normative authority must be Chinese-first.  Technical
    # identifiers may remain English, but active alignment/source documents
    # cannot leave the actual normative constraints in English-only prose.
    language = manifest.get("language_authority", {})
    normative_language = str(language.get("normative_language", ""))
    min_han = int(language.get("minimum_han_characters", 80) or 80)
    if normative_language != "zh-CN":
        errors.append(f"G014 normative_language must be zh-CN, got {normative_language!r}")
    required_scopes = {
        "alignment_authority.always_read",
        "alignment_authority.active_read",
        "active_experiment.source_doc",
    }
    configured_scopes = {str(item) for item in language.get("required_scopes", [])}
    if configured_scopes != required_scopes:
        errors.append(
            "G014 language_authority.required_scopes must exactly cover active alignment and active experiment source_doc"
        )
    chinese_authorities = [*required_alignment]
    if active_source_doc:
        chinese_authorities.append(str(active_source_doc))
    for relative in chinese_authorities:
        path = project / relative
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        han_count = sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")
        if han_count < min_han:
            errors.append(
                f"G014 active normative authority lacks sufficient Chinese body: {relative} "
                f"({han_count} Han chars < {min_han})"
            )
    agents = (project / "AGENTS.md").read_text(encoding="utf-8")
    project_governance = (project / "docs/PROJECT_GOVERNANCE.md").read_text(encoding="utf-8")
    for owner, text in (("AGENTS.md", agents), ("docs/PROJECT_GOVERNANCE.md", project_governance)):
        if "中文是活动规范" not in text:
            errors.append(f"G014 {owner} lost Chinese normative-language authority rule")
    if not any(message.startswith("G014") for message in errors):
        checks["G014"] = "active alignment and experiment authorities carry Chinese normative text"

    # G015: a later shared-runtime evolution must not erase the historical
    # source set of a frozen target.  This check intentionally validates the
    # target/source pair in reachable Git history; live rerun eligibility
    # remains the study-specific verify_target contract and may fail closed.
    historical_target_errors: list[str] = []
    for exp_id, experiment in experiments.items():
        target_path = experiment.get("target_path")
        if not target_path:
            continue
        path = project / str(target_path)
        if not path.is_file():
            continue
        try:
            payload = _load_json(path)
        except ValueError:
            continue
        identities = payload.get("source_identity")
        if not isinstance(identities, list) or not identities:
            continue
        try:
            verify_historical_target_source_identity(project=project, target=path)
        except (OSError, RuntimeError, ValueError) as exc:
            historical_target_errors.append(f"G015 {exp_id}: {exc}")
    errors.extend(historical_target_errors)
    if not historical_target_errors:
        checks["G015"] = "frozen targets retain a byte-exact source set in reachable history"

    # G016: accepted work must retain deliberate line-count headroom.  The
    # historical hard limits remain final backstops; a lower working budget
    # prevents recurring hard-limit-minus-one repairs from surfacing late in FULL.
    try:
        line_budget_report = evaluate_line_budgets(project)
    except (OSError, ValueError) as exc:
        errors.append(f"G016 line-budget policy invalid: {exc}")
    else:
        errors.extend(f"G016 {message}" for message in line_budget_report["errors"])
        if not line_budget_report["errors"]:
            checks["G016"] = "governed files retain reserved headroom below architectural hard limits"

    return {
        "schema": "se-state-governance-check-v1",
        "status": "ok" if not errors else "error",
        "project": str(project),
        "head": _git_text(project, "rev-parse", "HEAD"),
        "active_research_line": manifest.get("active_research_line"),
        "active_task": manifest.get("active_task"),
        "active_experiment_id": active,
        "next_experiment_ids": next_ids,
        "hard_blocks": list(hard_blocks),
        "alignment_authority": manifest.get("alignment_authority", {}),
        "active_decision_ids": list(manifest.get("active_decision_ids", [])),
        "active_experiment_source_doc": active_source_doc,
        "checks": checks,
        "errors": errors,
    }


def governance_status(project_root: str | Path) -> dict[str, Any]:
    project = Path(project_root).resolve()
    state = load_state(project)
    manifest = state["state/governance_manifest.json"]
    experiments_doc = state["state/experiment_registry.json"]
    experiments = {
        str(item.get("id")): item
        for item in experiments_doc.get("experiments", [])
        if isinstance(item, dict) and item.get("id")
    }
    unresolved: list[dict[str, Any]] = []
    for issue in state["state/hypothesis_ledger.json"].get("issues", []):
        if issue.get("status") not in {"ACTIVE", "FAILED_UNRESOLVED", "DIAGNOSTIC"}:
            continue
        unresolved.append(
            {
                "issue_id": issue.get("issue_id"),
                "question": issue.get("question"),
                "competing_explanations": [
                    {
                        "id": item.get("id"),
                        "class": item.get("class"),
                        "status": item.get("status"),
                        "statement": item.get("statement"),
                    }
                    for item in issue.get("competing_explanations", [])
                    if isinstance(item, dict)
                ],
            }
        )
    next_ids = list(manifest.get("next_experiment_ids", []))
    active_id = manifest.get("active_experiment_id")
    active_source_doc = experiments.get(str(active_id), {}).get("source_doc") if active_id is not None else None
    first_read = list(manifest.get("authority_order", []))
    if active_source_doc and active_source_doc not in first_read:
        first_read.append(active_source_doc)
    decisions = {
        str(item.get("id")): item
        for item in state["state/decision_ledger.json"].get("decisions", [])
        if isinstance(item, dict) and item.get("id")
    }
    active_decisions = [
        decisions[item] for item in manifest.get("active_decision_ids", []) if item in decisions
    ]
    return {
        "schema": "se-state-governance-status-v1",
        "head": _git_text(project, "rev-parse", "HEAD"),
        "active_research_line": manifest.get("active_research_line"),
        "active_task": manifest.get("active_task"),
        "active_experiment_id": manifest.get("active_experiment_id"),
        "next_experiments": [experiments[item] for item in next_ids if item in experiments],
        "hard_blocks": manifest.get("hard_blocks", []),
        "unresolved_issues": unresolved,
        "alignment_authority": manifest.get("alignment_authority", {}),
        "active_decisions": active_decisions,
        "active_experiment_source_doc": active_source_doc,
        "first_read": first_read,
    }


def write_report(path: str | Path | None, payload: dict[str, Any]) -> None:
    if path is None:
        return
    resolved = Path(path).expanduser().resolve()
    resolved.parent.mkdir(parents=True, exist_ok=True)
    resolved.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
