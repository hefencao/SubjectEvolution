```bash
source "$HOME/anaconda3/etc/profile.d/conda.sh"
conda activate se
cd ~/projects/SubjectEvolution
python studies/cognition_subject_vm_schema_factorized_input_address_sampler_preflight_v1/preflight.py
python -m pytest -q studies/cognition_subject_vm_schema_factorized_input_address_sampler_preflight_v1/test_contract.py
```
