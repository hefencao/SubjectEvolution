from __future__ import annotations
import json
from pathlib import Path
from studies.cognition_structured_field_selected_argument_consequence_feedback_factoring_admission_review_v1.review import build,validate
HERE=Path(__file__).resolve().parent

def test_admission_review():
 tracked=json.loads((HERE/'review.json').read_text(encoding='utf-8'));v=build();validate(v);assert tracked==v
 assert v['admission']['classification']=='ADMIT_DEFAULT_OFF_SHARED_ROUTE_IMPLEMENTATION'
 assert v['implementation_contract']['storage_schema_to']=='se-subject-vm-storage-v17'
 assert v['implementation_contract']['runtime_schema_to']=='se-subject-vm-runtime-v32'
 assert v['next_component']=='IMPLEMENT_GENERIC_SUBJECT_VM_SELECTED_ARGUMENT_CONSEQUENCE_FEEDBACK_FACTORING'
