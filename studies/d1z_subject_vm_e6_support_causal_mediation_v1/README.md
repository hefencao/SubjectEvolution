# SUBJECT-NN-E6-SUPPORT-CAUSAL-MEDIATION

This study-local contract reuses the frozen v0.267 controlled repeated-lifecycle
fixture and adds one wrapper-only causal cut.  The wrapper records the support
received by `execute_activation`; in `emission_support_cut` it passes zero node
and edge support to the existing plasticity call.  It never changes the graph
operation, target sidecar, ordinary feedback payload, policy, settlement, E4
binding, or runtime-owned E6 carrier.

The four conditions are `intact`, `ordinary_feedback_cut`,
`emission_support_cut`, and `lifecycle_disabled`.  The report separately records
the pre-cut carrier support, the support passed to plasticity, ordinary feedback
updates, and E6 lifecycle accounting.  A difference between intact and the
support cut is reported only as structural support mediation; it is not E6
causal learning or natural lifetime learning.

正式执行命令集中维护在 `LOCAL_RUN_COMMANDS.md`；README 不复制可执行命令。

The result root is project-external and is not part of the committed study
artifact.
