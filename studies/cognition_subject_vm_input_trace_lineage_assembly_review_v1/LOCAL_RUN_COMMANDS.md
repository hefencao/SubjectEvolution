```bash
source "$HOME/anaconda3/etc/profile.d/conda.sh"
conda activate se
python studies/cognition_subject_vm_input_trace_lineage_assembly_review_v1/review.py
python -m pytest -q studies/cognition_subject_vm_input_trace_lineage_assembly_review_v1/test_contract.py
```
