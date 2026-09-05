```bash
conda activate se
PYTHONPATH=src python studies/cognition_fact_only_item_source_addressed_recall_preflight_v1/preflight.py
PYTHONPATH=src pytest -q studies/cognition_fact_only_item_source_addressed_recall_preflight_v1/test_contract.py
```
