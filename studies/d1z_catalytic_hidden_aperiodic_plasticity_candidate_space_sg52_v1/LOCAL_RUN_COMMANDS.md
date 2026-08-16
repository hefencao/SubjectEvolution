# SG-52D local development

```bash
OUT="$(se-workspace path result)/catalytic_hidden_aperiodic_plasticity_candidate_space_sg52_development"
rm -rf "$OUT"

PYTHONPATH=src python -m se.experiments.catalytic_hidden_aperiodic_plasticity_candidate_space_sg52 \
  run-development \
  --output-root "$OUT"
```

The frozen development is 16 heavy F1 common-garden worlds.  A fresh-process operator may be added for local parallel execution after byte-equivalence verification; partial records are not scientific evidence until all 16 frozen identities assemble successfully.
