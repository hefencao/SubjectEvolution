from __future__ import annotations
import json
from pathlib import Path
from studies.cognition_structured_field_selected_argument_consequence_feedback_factoring_preflight_v1.preflight import build,validate
HERE=Path(__file__).resolve().parent

def test_preflight_contract():
    tracked=json.loads((HERE/'preflight.json').read_text(encoding='utf-8'))
    value=build(); validate(value); assert tracked==value
    assert value['reference']['new_ports']==[33,34]
    assert value['reference']['neutral_seed_shared_patch_required'] is True
    assert value['next_component']=='REVIEW_GENERIC_SUBJECT_VM_SELECTED_ARGUMENT_CONSEQUENCE_FEEDBACK_FACTORING_COMPONENT_ADMISSION_SOURCE_FIRST'
