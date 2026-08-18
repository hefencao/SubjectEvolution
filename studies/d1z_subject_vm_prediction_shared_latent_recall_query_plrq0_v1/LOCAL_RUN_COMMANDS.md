# PRED-LRQ0 local development run

Formal execution is **not authorized until canonical target freeze**. Diagnostic `707xx` is excluded from formal evidence. After a canonical target exists, use only fresh `70801..70804` through the frozen runner:

```bash
TARGET=studies/d1z_subject_vm_prediction_shared_latent_recall_query_plrq0_v1/target.json
OUT="$(se-workspace path result)/pred_lrq0_development"

PYTHONPATH=src python studies/d1z_subject_vm_prediction_shared_latent_recall_query_plrq0_v1/run_development.py \
  --project . --target "$TARGET" --output-root "$OUT" --max-workers 4 --overwrite

PYTHONPATH=src python studies/d1z_subject_vm_prediction_shared_latent_recall_query_plrq0_v1/independent_assessment.py \
  --target "$TARGET" --raw-root "$OUT/raw" --output "$OUT/independent_assessment.json"
```

Do not reuse `707xx`, change the query/read coordinate sets, lower/raise the frozen similarity threshold, alter the newer-distractor construction, or vary request-source semantics after target freeze.
