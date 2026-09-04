```bash
source "$HOME/anaconda3/etc/profile.d/conda.sh"
conda activate se
cd ~/projects/SubjectEvolution
python studies/cognition_subject_vm_input_address_search_geometry_review_v1/review.py
python -m pytest -q studies/cognition_subject_vm_input_address_search_geometry_review_v1/test_contract.py
```
