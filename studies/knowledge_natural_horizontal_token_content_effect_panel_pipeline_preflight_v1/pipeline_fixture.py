from __future__ import annotations

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from se.experiments import catalytic_feedback_network_incubation_f1 as f1
from studies.knowledge_natural_horizontal_effect_trace_replay_preflight_v1.preflight import (
    EffectCaptureObserver,
    ExactKnowledgeOnHarness,
    canon,
)
from studies.knowledge_natural_horizontal_token_content_effect_panel_pipeline_preflight_v1.contract import (
    DEVELOPMENT_SEED,
    NATURAL_FIXTURE_KIND,
    PHASE_STEPS,
    aggregate_seed,
)

EXPECTED_F1_SHA256 = "1cf3810b89621be5432a03406308b29c373744102bbac252c089f629fd1c219c"


def run_development_seed(*, seed: int, result_root: Path) -> dict:
    if int(seed) != DEVELOPMENT_SEED:
        raise ValueError("pipeline preflight worker only permits historical development seed755001")
    final = result_root / f"seed_{seed}"
    partial = result_root / f"_partial_seed_{seed}"
    if final.exists() or partial.exists():
        raise FileExistsError("development worker output exists; no resume/rerun in one root")
    partial.mkdir(parents=True)
    with TemporaryDirectory(prefix="se-v0768-worker-") as tmp:
        with ExactKnowledgeOnHarness():
            with EffectCaptureObserver() as observer:
                f1_record = f1._run_arm(
                    seed=int(seed),
                    arm=f1.ARMS[0],
                    output_root=Path(tmp),
                    p=f1.Parameters(),
                )
    f1_sha = canon(f1_record)
    if f1_sha != EXPECTED_F1_SHA256:
        raise RuntimeError("development worker changed the frozen exact192 F1 record")
    if int(f1_record["world_ticks"]) != PHASE_STEPS:
        raise RuntimeError("development worker horizon drift")

    # Token-primary source admission is narrower than the v0.764 union-L7 observer.
    # Presence-only sources are deliberately excluded from the future denominator.
    token_sources = [source for source in observer.sources.values() if bool(source["token_address"])]
    events: list[dict] = []
    for source in token_sources:
        raise RuntimeError(
            "historical755001 unexpectedly gained a token-address source; update the development fixture instead of silently interpreting it"
        )
    seed_record = aggregate_seed(seed=int(seed), events=events, fixture_kind=NATURAL_FIXTURE_KIND)
    record = {
        "fixture_kind": NATURAL_FIXTURE_KIND,
        "seed": int(seed),
        "world_steps": PHASE_STEPS,
        "fixed_window_complete": True,
        "f1_record_sha256": f1_sha,
        "union_l7_source_count": len(observer.sources),
        "token_source_count": len(token_sources),
        "seed_record": seed_record,
        "scientific_assessment_performed": False,
        "effect_breadth_classification_performed": False,
        "fresh_identity": False,
        "consumed_760_rerun": False,
    }
    (partial / "seed_result.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n")
    partial.rename(final)
    return record


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--result-root", type=Path, required=True)
    args = parser.parse_args()
    value = run_development_seed(seed=args.seed, result_root=args.result_root)
    print(json.dumps({"seed": value["seed"], "token_source_count": value["token_source_count"]}))


if __name__ == "__main__":
    main()
