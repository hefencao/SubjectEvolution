from __future__ import annotations
import json
from pathlib import Path
from studies.cognition_structured_field_selected_argument_consequence_feedback_factoring_design_v1.design import build_design, validate_design
HERE=Path(__file__).resolve().parent

def test_design_contract() -> None:
    tracked=json.loads((HERE/'design.json').read_text(encoding='utf-8'))
    value=build_design(); validate_design(value)
    assert tracked==value
    assert value['selected_design']['name']=='ACTION_OWNED_SELECTED_ARGUMENT_CONSEQUENCE_LOCAL_FRAME_V1'
    assert value['selected_design']['feedback_ingress']['current_v4_new_ports']==[33,34]
    assert value['selected_design']['storage']['reference_total_bytes']==655360
    assert value['next_component']=='PREFLIGHT_GENERIC_SUBJECT_VM_SELECTED_ARGUMENT_CONSEQUENCE_FEEDBACK_FACTORING'
