from pathlib import Path
import hashlib
import json
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = Path("/home/unkloser/projects/SubjectEvolution-results/heredity_local_reciprocal_reproduction_opportunity_v1/result.json")
PREREG = "0fe9395ed12b729e89dd8d7bfdaa36a48eb0a18e"


def _canonical_sha256(value):
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    return hashlib.sha256(payload).hexdigest()


def test_raw_result_is_exact_complete_primary_nonzero_panel():
    result = json.loads(RAW.read_text())
    assert _canonical_sha256(result) == "2e371b5e8ecd1fa5bd07efe78dcbeeee8b0777a0b5b3eadb11b918c5be0779ff"
    assert hashlib.sha256(RAW.read_bytes()).hexdigest() == "445b361e615258bdb4a33f16e7d0b0fbbaac763ac9b153a23377d4e71ace16a4"
    assert result["target_canonical_sha256"] == "d350ea05d03a470647ad2727ab3dfe1df70af5a834a0781a4752a2a0ead86616"
    assert result["panel_complete"] is True
    assert result["primary_classification"] == "PRIMARY_NONZERO_LOCAL_RECIPROCAL_OPPORTUNITY"
    assert result["selection_qualification"] is result["V7_authorized"] is result["runtime_pairing_authorized"] is False
    primary = result["contexts"]["natural-subjectvm-inheritance-baseline"]
    auxiliary = result["contexts"]["ordinary-dense-replay-encounter-scale"]
    assert primary["accepted_reproduction_actor_ticks"] == 358
    assert primary["canonical_one_to_one_pair_count"] == 2
    assert primary["pairable_accepted_actor_ticks"] == 4
    assert primary["ticks_with_at_least_one_canonical_pair"] == 2
    assert primary["seeds_with_at_least_one_pair"] == 1
    assert auxiliary["accepted_reproduction_actor_ticks"] == 1339
    assert auxiliary["canonical_one_to_one_pair_count"] == 16
    assert auxiliary["ticks_with_at_least_one_canonical_pair"] == 15
    assert auxiliary["seeds_with_at_least_one_pair"] == 7
    primary_positive = [x["seed"] for x in result["seed_results"] if x["context"] == "natural-subjectvm-inheritance-baseline" and x["canonical_pairs"] > 0]
    assert primary_positive == [401108]
    assert len(result["seed_results"]) == 16


def test_tracked_summary_is_checksum_bound_and_preserves_no_authorization_boundary():
    summary = json.loads((HERE / "result_summary.json").read_text())
    expected = summary.pop("summary_sha256")
    assert _canonical_sha256(summary) == expected == "4b3c9a96cfe272e4176c4ef926919ef32b00bba9724dec105b4ef80f8422e8b5"
    assert summary["result_canonical_sha256"] == "2e371b5e8ecd1fa5bd07efe78dcbeeee8b0777a0b5b3eadb11b918c5be0779ff"
    assert summary["result_file_sha256"] == "445b361e615258bdb4a33f16e7d0b0fbbaac763ac9b153a23377d4e71ace16a4"
    assert summary["simulation_runs"] == 16 and summary["simulation_step_calls"] == 4096
    assert summary["positive_pair_seeds"]["natural-subjectvm-inheritance-baseline"] == [401108]
    interpretation = summary["interpretation"]
    assert interpretation["primary_nonzero"] is interpretation["primary_supply_sparse_descriptive"] is True
    assert interpretation["no_posthoc_threshold"] is True
    assert interpretation["selection_qualification"] is interpretation["V7_authorized"] is interpretation["runtime_pairing_authorized"] is False


def test_frozen_source_identity_is_recoverable_from_preregistration_commit():
    target = json.loads((HERE / "target.json").read_text())
    assert target["canonical_sha256"] == "d350ea05d03a470647ad2727ab3dfe1df70af5a834a0781a4752a2a0ead86616"
    for item in target["source_identity"]:
        content = subprocess.check_output(["git", "show", f"{PREREG}:{item['path']}"], cwd=ROOT)
        assert hashlib.sha256(content).hexdigest() == item["sha256"], item["path"]
