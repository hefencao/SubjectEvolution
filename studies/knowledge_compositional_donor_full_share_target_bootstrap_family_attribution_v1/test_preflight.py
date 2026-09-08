from studies.knowledge_compositional_donor_full_share_target_bootstrap_family_attribution_v1 import preflight


def test_preflight_contract() -> None:
    value = preflight.build_preflight()
    preflight.validate_preflight(value)
    assert value["canonical_sha256"] == preflight.canonical_sha256({k: v for k, v in value.items() if k != "canonical_sha256"})
