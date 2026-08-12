# FB-F1 v17 latent context reversal selection 本地命令

F1-v16 已在 shared-world matched-lineage 设计中通过全部 mechanism hard gate，但未通过 pair-level selection gate，因此 `STOP-CREDIT-STRUCTURE-EXPANSION` 继续生效。v17 不改 F1-v14 sampled-policy causal ancestry，也不改 REST/SIGNAL custody、contest probability、cost、material budget 或 8-Action space；只把 world context schedule 改为结果前冻结、主体不可直接观察的 balanced paired reversal，并在 formal gate 中额外要求 regime-conditioned Action adaptation。

正式 panel：512 founders、256 exact matched pairs、1024 cycles、density2、8 frozen seeds；每 64 cycles 一个 latent context epoch，16 epochs 恰好 8 high/8 low，每相邻 pair 强制 reversal。因为 founders>=500，backend 为 `auto`。每 128 cycles 保存完整 world checkpoint；中断后直接重跑相同 `run-all --max-workers 8`，合法 shard/checkpoint 会 resume，target/source identity 不匹配会 fail-closed。

```bash
RESULT_ROOT="$(se-workspace path result)"
TARGET="studies/d1z_catalytic_feedback_network_incubation_f1_v1/F1_V17_CONTEXT_REVERSAL_SELECTION_TARGET.json"
RUN_ROOT="$RESULT_ROOT/f1_v17_context_reversal_selection"

# 1. 正式运行前验证 target 与全部 source SHA；必须 passed=true。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1_context_reversal_replication verify-target \
  --target "$TARGET"

# 2. 8-source formal panel。必须显式 max-workers。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1_context_reversal_replication run-all \
  --target "$TARGET" \
  --output-root "$RUN_ROOT" \
  --max-workers 8

# 若中断：先看状态，然后直接重跑同一 run-all。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1_context_reversal_replication status \
  --target "$TARGET" \
  --output-root "$RUN_ROOT"

# 3. 8/8 完成后组装 summary。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1_context_reversal_replication assemble \
  --target "$TARGET" \
  --output-root "$RUN_ROOT" \
  --output "$RUN_ROOT/replication_summary.json"

# 4. 运行冻结 assessor；不得结果后改 gate。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1_context_reversal_replication assess \
  --summary "$RUN_ROOT/replication_summary.json" \
  --output "$RUN_ROOT/assessment.json"

# 5. 轻量 final bundle；raw seed shards/checkpoints 仍保留在 RUN_ROOT。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1_context_reversal_replication pack-final \
  --target "$TARGET" \
  --output-root "$RUN_ROOT" \
  --summary "$RUN_ROOT/replication_summary.json" \
  --assessment "$RUN_ROOT/assessment.json" \
  --output "$RESULT_ROOT/catalytic_feedback_network_incubation_f1_v17_context_reversal_selection_final.zip"
```

正式 frozen seeds：

`572250772, 1837895448, 1109915444, 1790307034, 488037538, 424270448, 1442651774, 1679191251`

这些 seed 在预注册/开发/验证阶段不得运行。formal selection gate 保持 v16 的 alive/birth/pair-birth-win `>=6/8` 且三项 median>0；另要求 context adaptation contrast 在 `>=6/8` source 为正且 median>0，并要求两 cohort 在 high/low context 都有 REST/SIGNAL attached-action support。若 formal mechanism/context hard gate 失败，先按 runtime/protocol failure 处理；若 mechanism 正常但 selection/adaptation 不通过，保持 credit freeze，禁止通过修改 64-cycle epoch、paired reversal、contest physics、seed、density、horizon 或 ancestry/score 参数救援。
