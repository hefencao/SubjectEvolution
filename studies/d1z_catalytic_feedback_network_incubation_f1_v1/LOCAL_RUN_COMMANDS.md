# FB-F1 v16 shared-world selection replication 本地命令

本目录只提供执行入口；两条归因路径的设计权威仍是 `docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md`。v15 已正式复现 sampled-policy causal mediation、但未复现跨独立 world 的 selection direction，因此 `STOP-CREDIT-STRUCTURE-EXPANSION` 已生效：v16 不增加 ancestry/time basis/score，不改 8-Action space，也不修改 F1-v14 world physics。

v16 只改善 **selection identifiability**：同一 F1-v14 world 中放入 256 对 exact matched founders，每对一条 lineage 为 intact、一条为 write-cut；两 cohort 共享同一 material/contest schedule 与 ecological opportunity，执行同一 sampled-policy causal-ancestry learning并支付相同 plasticity cost。write-cut 唯一 treatment 是每个 ordinary world step 后清除 acquired node/edge delta；cohort identity 不进入 SubjectVM、policy、world feedback 或随机流。formal seeds 与 pair-level selection gate 已在结果前冻结，开发阶段 `0/8` formal seeds 被执行。

正式 panel：512 founders、256 matched pairs、1024 cycles、density2、8 frozen seeds；因为 founders>=500，backend 为 `auto`。每 128 cycles 保存完整 world checkpoint 与 progress identity；单个 shard 中断后重跑同一 `run-all` 会从合法 checkpoint 恢复，而不是从 0 开始。必须显式 `--max-workers 8`。

```bash
RESULT_ROOT="$(se-workspace path result)"
TARGET="studies/d1z_catalytic_feedback_network_incubation_f1_v1/F1_V16_SHARED_WORLD_SELECTION_TARGET.json"
RUN_ROOT="$RESULT_ROOT/f1_v16_shared_world_plasticity_selection"

# 1. 运行前验证冻结 target、formal seeds、execution-source SHA 与 credit/world freeze contract。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1_within_world_selection_replication verify-target \
  --target "$TARGET"

# 2. 正式 8-source shared-world panel。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1_within_world_selection_replication run-all \
  --target "$TARGET" \
  --output-root "$RUN_ROOT" \
  --max-workers 8

# 若中断，先看状态，然后直接重跑上面的同一 run-all。
# complete shard 会跳过；存在合法 128-cycle progress/checkpoint 的 shard 会 resume；
# target/source/checkpoint identity 不匹配会 fail-closed，禁止静默复用。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1_within_world_selection_replication status \
  --target "$TARGET" \
  --output-root "$RUN_ROOT"

# 3. 8/8 seed 完成后组装 compact summary。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1_within_world_selection_replication assemble \
  --target "$TARGET" \
  --output-root "$RUN_ROOT" \
  --output "$RUN_ROOT/replication_summary.json"

# 4. 离线预注册 assessor；不得结果后改 gate。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1_within_world_selection_replication assess \
  --summary "$RUN_ROOT/replication_summary.json" \
  --output "$RUN_ROOT/assessment.json"

# 5. 打包 target/status/summary/assessment/manifest；raw per-seed shards 与 checkpoints 仍留在 RUN_ROOT。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1_within_world_selection_replication pack-final \
  --target "$TARGET" \
  --output-root "$RUN_ROOT" \
  --summary "$RUN_ROOT/replication_summary.json" \
  --assessment "$RUN_ROOT/assessment.json" \
  --output "$RESULT_ROOT/catalytic_feedback_network_incubation_f1_v16_shared_world_selection_final.zip"
```

正式 frozen seeds 由上一权威 SHA 与固定标签确定性派生为：

`1947974183, 1065547219, 442191659, 1138538036, 1030197546, 493537548, 2058518923, 1470656320`

不要在 assistant 的开发/验证阶段运行这些 formal seeds；第一次正式执行由用户本地完成。若 v16 mechanism 有效但 selection gate 失败，保持 credit freeze，下一步转向新的 world-consequence/context-requirement substrate，禁止通过改 seed、延长 horizon、增加 density、改变 pair assignment 或修改 v16 physics 救援。
