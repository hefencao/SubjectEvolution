"""Exact frozen-178xxx posthoc attribution for v0.451.

This replays only identities already consumed by v0.450.  It creates no fresh
source, descendant identity, world, fitness, or Selection execution.
"""
from __future__ import annotations

from collections import Counter
import importlib.util
import json
from math import comb
from pathlib import Path
from typing import Any

import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
V449 = PROJECT / "studies/d1z_subject_vm_modern_f1_carrier_preserving_standing_bootstrap_supply_v1/contract.py"
OUT = Path(__file__).resolve().with_name("attribution.json")
SCHEMA = "se-subject-vm-modern-f1-standing-zero-joint-colocation-attribution-v1"
FORMAL_DIGESTS = {
    178101: "db784e907a23763df1433d3029a04a3b4880c40882a4eb4d9825ea432b285109",
    178105: "2845304e5d37c30831b558a6ce5cb595e31df992997867171d7460107d38e2dd",
    178109: "e2f1945ed52e399bcc353eb2de6bff4d6c4f7fcfe013e95ca619303b03e6d549",
    178113: "4970708f098bd8583d5978baf33d37cc5db3dc057c5ca301d2116faf5312a821",
    178117: "61fc2ce28d7dc7816b0cefd3dae2c99eb514db1d773581dac1feed354a1d98b5",
    178121: "e9c069601ce24b4001ea301ac6ccad0f1d4c47b802b2bae246cecb89ee243108",
    178125: "72cf5d6f725a3c5f217c8b9316535d53fd3f9414ab6ea9a217d81a7a0bd0e071",
    178129: "65b7e040442980713f3df6348461674aaf9c89e207288ed5cd2eaa141ab27481",
}

_spec = importlib.util.spec_from_file_location("v449_exact_owner", V449)
if _spec is None or _spec.loader is None:
    raise RuntimeError("cannot load v0.449 contract")
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)


def _bits(rec: dict[str, Any]) -> dict[str, bool]:
    return {
        "query": bool(rec["query_production_affordance"]),
        "reader": bool(rec["match_reader_node_indices"]),
        "locus": bool(rec["relation_conditionable_node_loci"] or rec["relation_conditionable_edge_loci"]),
        "fact": bool(rec["fact_causal_modulation_potential"]),
        "future": bool(rec["future_policy_reachable_node_loci"] or rec["future_policy_reachable_edge_loci"]),
        "downstream": bool(rec["v1_downstream_static_preconditioned_positive"]),
        "joint": bool(rec["static_preconditioned_positive_v2"]),
    }


def _axis_key(bits: dict[str, bool]) -> str:
    return "".join(k[0].upper() if bits[k] else "-" for k in ("reader", "locus", "fact", "future"))


def _fixed_marginal_p0(n: int, a: int, b: int) -> float:
    return float(comb(n - a, b) / comb(n, b)) if b <= n - a else 0.0


def build_attribution() -> dict[str, Any]:
    # First gate: exact formal digest reproduction, before any interpretation.
    exact: dict[str, Any] = {}
    for source in C.SOURCES:
        replay = C.run_source(int(source))
        got = str(replay["identity_structure_classifier_digest"])
        want = FORMAL_DIGESTS[int(source)]
        exact[str(source)] = {"formal": want, "replay": got, "exact": got == want}
    if not all(item["exact"] for item in exact.values()):
        raise RuntimeError("frozen 178xxx exact replay digest mismatch")

    all_rows: list[dict[str, Any]] = []
    lineage_by_source: dict[int, list[list[dict[str, Any]]]] = {}
    for source_value in C.SOURCES:
        source = int(source_value)
        n = int(C.FOUNDERS_PER_SOURCE)
        cfg = C.standing_config()
        parent = np.arange(n, dtype=np.int32)
        child = np.arange(n, 2 * n, dtype=np.int32)
        entity_ids = np.zeros(2 * n, dtype=np.uint64)
        subject_ids = np.zeros(2 * n, dtype=np.uint64)
        pe, ps = C.founder_identities(n)
        entity_ids[parent] = pe
        subject_ids[parent] = ps
        rt = C.SubjectVMRuntime.initialize(
            cfg,
            entity_capacity=2 * n,
            active_rows=parent,
            entity_ids=entity_ids,
            subject_ids=subject_ids,
        )
        C.prime_role_free_mixing_standing_variation(rt, parent, seed=source)
        histories: list[list[dict[str, Any]]] = [[] for _ in range(n)]
        for generation in range(1, int(C.REPLACEMENT_GENERATIONS) + 1):
            ce, cs = C.generation_child_identities(source, generation, n)
            entity_ids[child] = ce
            subject_ids[child] = cs
            rt.inherit_births(parent, child, entity_ids, subject_ids)
            st = rt.storage
            assert st is not None
            edge_counts = np.count_nonzero(np.asarray(st.edge_expressed[child], dtype=bool), axis=1)
            for ordinal, row in enumerate(child.tolist()):
                rec = C.classifier(st, row)
                bits = _bits(rec)
                item = {
                    "source": source,
                    "ordinal": int(ordinal),
                    "generation": generation,
                    "structural_sha256": C.structural_hash(st, row),
                    "edge_count": int(edge_counts[ordinal]),
                    "axes": bits,
                    "axis_key": _axis_key(bits),
                    "query_writers": [int(x) for x in rec["structurally_driven_query_writer_node_indices"]],
                    "reader_nodes": [int(x) for x in rec["match_reader_node_indices"]],
                    "node_loci": [int(x) for x in rec["relation_conditionable_node_loci"]],
                    "edge_loci": [int(x) for x in rec["relation_conditionable_edge_loci"]],
                    "future_node_loci": [int(x) for x in rec["future_policy_reachable_node_loci"]],
                    "future_edge_loci": [int(x) for x in rec["future_policy_reachable_edge_loci"]],
                }
                histories[ordinal].append(item)
                all_rows.append(item)
            rt.release_deaths(parent, entity_ids, subject_ids)
            entity_ids[parent] = 0
            subject_ids[parent] = 0
            parent, child = child, parent
        lineage_by_source[source] = histories

    generations: dict[str, Any] = {}
    for g in (1, 2, 3):
        rows = [r for r in all_rows if r["generation"] == g]
        qrows = [r for r in rows if r["axes"]["query"]]
        generations[str(g)] = {
            "query_positive": sum(r["axes"]["query"] for r in rows),
            "downstream_positive": sum(r["axes"]["downstream"] for r in rows),
            "joint_positive": sum(r["axes"]["joint"] for r in rows),
            "axis_combinations_all": dict(sorted(Counter(r["axis_key"] for r in rows).items())),
            "axis_combinations_query_positive": dict(sorted(Counter(r["axis_key"] for r in qrows).items())),
            "edge_lt8": sum(r["edge_count"] < 8 for r in rows),
        }

    final = [r for r in all_rows if r["generation"] == 3]
    final_query = [r for r in final if r["axes"]["query"]]
    downstream = [r for r in final if r["axes"]["downstream"]]
    downstream_desc: list[dict[str, Any]] = []
    for row in downstream:
        history = lineage_by_source[row["source"]][row["ordinal"]]
        downstream_desc.append({
            "source": row["source"],
            "ordinal": row["ordinal"],
            "final_structural_sha256": row["structural_sha256"],
            "final_query": row["axes"]["query"],
            "history": [
                {"generation": x["generation"], "axis_key": x["axis_key"], "query": x["axes"]["query"], "edge_count": x["edge_count"]}
                for x in history
            ],
        })

    query_axis_count = Counter(
        str(sum(row["axes"][name] for name in ("reader", "locus", "fact", "future")))
        for row in final_query
    )
    closest = []
    for row in final_query:
        score = sum(row["axes"][name] for name in ("reader", "locus", "fact", "future"))
        if score >= 2:
            closest.append({
                "score": score,
                "source": row["source"],
                "ordinal": row["ordinal"],
                "axis_key": row["axis_key"],
                "edge_count": row["edge_count"],
                "query_writers": row["query_writers"],
                "reader_nodes": row["reader_nodes"],
                "node_loci": row["node_loci"],
                "future_node_loci": row["future_node_loci"],
            })
    closest.sort(key=lambda x: (-x["score"], x["source"], x["ordinal"]))

    n = len(final)
    q = len(final_query)
    marginals = {
        "reader": sum(r["axes"]["reader"] for r in final),
        "locus": sum(r["axes"]["locus"] for r in final),
        "fact": sum(r["axes"]["fact"] for r in final),
        "future": sum(r["axes"]["future"] for r in final),
        "downstream": len(downstream),
    }
    overlaps = {
        name: sum(r["axes"]["query"] and r["axes"][name] for r in final)
        for name in marginals
    }
    fixed = {
        name: {
            "population": n,
            "query_marginal": q,
            "other_marginal": int(marginal),
            "observed_overlap": int(overlaps[name]),
            "expected_overlap_if_random_fixed_marginals": float(q * marginal / n),
            "p_zero_overlap_fixed_marginals": _fixed_marginal_p0(n, q, int(marginal)),
        }
        for name, marginal in marginals.items()
    }

    return {
        "schema": SCHEMA,
        "replay_source_commit": "7849ded8",
        "simulation_runs": 0,
        "simulation_step_calls": 0,
        "fresh_supply_runs": 0,
        "formal_digest_exact": exact,
        "generations": generations,
        "final_query_axis_marginals": {
            name: sum(r["axes"][name] for r in final_query)
            for name in ("reader", "locus", "fact", "future", "downstream", "joint")
        },
        "final_query_axis_count_distribution": dict(sorted(query_axis_count.items())),
        "final_query_closest_misses": closest,
        "final_downstream_descriptors": downstream_desc,
        "final_edge_sidecar": {
            "edge_lt8_total": sum(r["edge_count"] < 8 for r in final),
            "edge_lt8_query": sum(r["edge_count"] < 8 and r["axes"]["query"] for r in final),
            "edge_lt8_downstream": sum(r["edge_count"] < 8 and r["axes"]["downstream"] for r in final),
            "edge_lt8_query_score_ge2": sum(
                r["edge_count"] < 8
                and r["axes"]["query"]
                and sum(r["axes"][name] for name in ("reader", "locus", "fact", "future")) >= 2
                for r in final
            ),
        },
        "fixed_marginal_colocation": fixed,
        "interpretation": {
            "query_downstream_repulsion_supported": False,
            "downstream_conjunction_is_sparse": True,
            "edge_neutralization_explains_zero_joint": False,
            "new_correlated_or_semantic_mutation_admitted": False,
        },
    }


if __name__ == "__main__":
    payload = build_attribution()
    OUT.write_text(json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "digest_exact": all(v["exact"] for v in payload["formal_digest_exact"].values()),
        "final": payload["generations"]["3"],
        "downstream_p0": payload["fixed_marginal_colocation"]["downstream"]["p_zero_overlap_fixed_marginals"],
    }, ensure_ascii=False))
