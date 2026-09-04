```bash
source "$HOME/anaconda3/etc/profile.d/conda.sh"
conda activate se
cd ~/projects/SubjectEvolution
python studies/cognition_entity_targeted_movement_unassisted_ecological_topology_supply_budget_review_v1/review.py
python -m pytest -q studies/cognition_entity_targeted_movement_unassisted_ecological_topology_supply_budget_review_v1/test_contract.py
```
