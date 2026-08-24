from __future__ import annotations

from pathlib import Path
import sys

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from contract import classify_operation_rows  # noqa: E402


def test_classify_operation_rows_requires_same_row_joint_structure() -> None:
    result = classify_operation_rows(
        emitted=np.asarray([True, True, True, True, False]),
        entity_bound=np.asarray([True, True, False, True, True]),
        action_positive_counts=np.asarray([1, 1, 1, 2, 1]),
        argument_positive_counts=np.asarray([1, 2, 1, 1, 1]),
    )

    assert result["rows_seen"] == 5
    assert result["emitted_rows"] == 4
    assert result["emitted_entity_reference_bound_rows"] == 3
    assert result["emitted_entity_argument_rows"] == 3
    assert result["emitted_entity_exact_one_action_zero_or_one_argument_rows"] == 1
    assert result["emitted_exact_one_action_exactly_one_argument_rows"] == 2
    assert result["emitted_entity_exact_one_action_exactly_one_argument_rows"] == 1
    assert result["structural_positive_histogram"]["entity=1,action=1,argument=1"] == 1
    assert result["structural_positive_histogram"]["entity=1,action=1,argument=2"] == 1


def test_classify_operation_rows_rejects_cross_shape_arrays() -> None:
    try:
        classify_operation_rows(
            emitted=[True],
            entity_bound=[True, False],
            action_positive_counts=[1],
            argument_positive_counts=[1],
        )
    except ValueError as error:
        assert "share one row shape" in str(error)
    else:
        raise AssertionError("mismatched operation rows must fail closed")
