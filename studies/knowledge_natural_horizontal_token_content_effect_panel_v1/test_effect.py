from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from studies.knowledge_natural_horizontal_token_content_effect_panel_v1.effect import (
    evaluate_capture_sequence,
)
from studies.knowledge_natural_horizontal_token_content_effect_replay_preflight_v1.preflight import (
    _execute_capture,
)
from studies.knowledge_post_86d_immediate_packet_causal_pipeline_preflight_v1.preflight import (
    RECEIVE_TICK,
    TOKEN_WIDTH,
    _epistemic_input,
    _packet_receipt,
    _supply,
)


def test_token_effect_extractor_composes_real_activation_records() -> None:
    base_runtime, supply = _supply()
    selected = supply["selected_token"]
    row = int(selected["row"])
    token = np.linspace(-6.0, 6.0, TOKEN_WIDTH, dtype=np.float32)
    with TemporaryDirectory(prefix="se-v0769-effect-") as tmp:
        receipt = _packet_receipt(token, with_sidecar=True, root=Path(tmp) / "receipt")
        live_input = _epistemic_input(receipt["knowledge"])
    followup_input = np.zeros_like(live_input)
    runtime = base_runtime.clone()
    source, _ = _execute_capture(
        runtime, row=row, inputs=live_input, tick=RECEIVE_TICK, cognition_ordinal=1
    )
    internal, _ = _execute_capture(
        runtime, row=row, inputs=live_input, tick=RECEIVE_TICK, cognition_ordinal=2
    )
    followup, _ = _execute_capture(
        runtime,
        row=row,
        inputs=followup_input,
        tick=RECEIVE_TICK + 1,
        cognition_ordinal=1,
    )
    value = evaluate_capture_sequence(sequence=[source, internal], followup=followup)
    assert value["live_replay_exact"] is True
    assert value["actual_sequence_exact"] is True
    assert value["content_active"] is True
    assert int(selected["node"]) in value["direct_token_nodes"]
    assert value["followup_available"] is True
    assert value["followup_non_direct_max_delta"] > 0.0
    assert value["primary_effect_positive"] is True
