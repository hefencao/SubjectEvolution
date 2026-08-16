# KNOW-CONTROL-01 — existing legacy knowledge propagation comparison

Purpose: reuse the already implemented legacy `KnowledgeSystem` as a mutually-exclusive comparison/control after SG-57. This study does **not** add a new knowledge middleware and does not combine legacy knowledge residuals with SubjectVM.

A controlled donor owns one exact-context/action consequence copy. The recipient receives that copy through the ordinary `KnowledgeTransferPlan -> commit_transfers` boundary, receives no direct outcome before probe, and is then evaluated through the existing K3 knowledge-policy residual.

Arms:

- `transfer-intact`: positive transferred consequence;
- `transfer-cut`: donor exists but no transfer commit;
- `context-mismatch`: transfer commits but probe context differs;
- `negative-transfer`: negative transferred consequence.

The paired Action probes reuse identical categorical draw keys across arms. No evolution, selection, generalization, SubjectVM action residual, or new owner is claimed.
