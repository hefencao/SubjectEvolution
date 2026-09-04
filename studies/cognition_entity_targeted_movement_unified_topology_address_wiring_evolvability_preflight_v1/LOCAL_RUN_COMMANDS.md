```bash
source "$HOME/anaconda3/etc/profile.d/conda.sh"
conda activate se
cd ~/projects/SubjectEvolution
python studies/cognition_entity_targeted_movement_unified_topology_address_wiring_evolvability_preflight_v1/preflight.py build --max-workers 16
python studies/cognition_entity_targeted_movement_unified_topology_address_wiring_evolvability_preflight_v1/preflight.py verify
python -m pytest -q studies/cognition_entity_targeted_movement_unified_topology_address_wiring_evolvability_preflight_v1/test_contract.py
```
