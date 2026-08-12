# FB-F1 v15 独立 selection replication 本地命令

本目录只提供执行入口；两条归因路径的设计权威仍是 `docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md`，不得从本文件反推新的局部实验树。

F1-v14 的 512-founder×1024-cycle×8-source screen 已完成：aggregate paired Action divergence=`4508/144586=3.1179%`，alive/birth/original-responder-resource 的 intact-minus-cut 方向分别为 `6/8、6/8、5/8` source 正，median 为 `+7、+35.5、+96.11`。这比原先“mediation提高但生态仍混合”的 stop 条件更强，因此 **credit substrate 已冻结**：本轮不增加 ancestry depth、不增加时间基、不调 score/temperature/decay/mix，也不修改环境。

v15 只做结果前冻结的独立 selection replication。正式 seeds 固定为 `6201..6208 = 5201..5208 + 1000`，与 screen panel 无重叠；target 已绑定当前 F1-v14 source SHA、512 founders、1024 cycles、density2、`>=500 → backend auto` 与全部 hard/selection gates。禁止 formal 结果出来后换 seed、延长 horizon、增加 density 或修改 gate。

selection gate 预先固定为：

- 8/8 source 通过 v14 mechanism hard gates；
- 8/8 source 均有非零 paired Action mediation；
- intact-minus-cut final alive 至少 `6/8 > 0`；
- intact-minus-cut births 至少 `6/8 > 0`；
- alive median > 0；
- births median > 0；
- original-responder resource gain median > 0。

resource 正 source 数只作描述，不另设结果后阈值。若 mechanism + mediation 通过但 selection gate 失败，执行 `STOP-CREDIT-STRUCTURE-EXPANSION` 并转向 selection/world-consequence identifiability；若通过，也只资格化 **F1 lifetime-plasticity selection advantage**，不等于 RL、ThoughtEvent attribution、propagated knowledge 或 inherited acquired content。

```bash
RESULT_ROOT="$(se-workspace path result)"
TARGET="studies/d1z_catalytic_feedback_network_incubation_f1_v1/F1_V15_CAUSAL_ANCESTRY_SELECTION_REPLICATION_TARGET.json"
RUN_ROOT="$RESULT_ROOT/f1_v15_causal_ancestry_selection_replication"

# 1. 运行前必须验证冻结 target。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1_selection_replication verify-target \
  --target "$TARGET"

# 2. 正式8-source panel。每个seed是独立可恢复 shard；必须显式 --max-workers。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1_selection_replication run-all \
  --target "$TARGET" \
  --output-root "$RUN_ROOT" \
  --max-workers 8

# 若执行中断，先看状态；直接重跑同一 run-all 即可。
# 已完成且target identity有效的 seed_620x.json 会跳过，只执行缺失 shard；
# 已存在但identity/schema/规模错误的 shard 会 fail-closed，不会静默覆盖。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1_selection_replication status \
  --target "$TARGET" \
  --output-root "$RUN_ROOT"

# 3. 8/8 shard 完成后，组装紧凑summary；raw per-seed JSON仍保留在RUN_ROOT/seeds/。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1_selection_replication assemble \
  --target "$TARGET" \
  --output-root "$RUN_ROOT" \
  --output "$RUN_ROOT/replication_summary.json"

# 4. 离线、结果盲预注册 assessor。不得手工改判定门。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1_selection_replication assess \
  --summary "$RUN_ROOT/replication_summary.json" \
  --output "$RUN_ROOT/assessment.json"

# 5. 轻量 final pack 只包含 target/status/summary/assessment/manifest；
# raw seed shards 不重复塞入 final zip，仍留在RUN_ROOT供复查。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1_selection_replication pack-final \
  --target "$TARGET" \
  --output-root "$RUN_ROOT" \
  --summary "$RUN_ROOT/replication_summary.json" \
  --assessment "$RUN_ROOT/assessment.json" \
  --output "$RESULT_ROOT/catalytic_feedback_network_incubation_f1_v15_causal_ancestry_selection_replication_final.zip"
```

不得由 assistant 在 target 冻结后的开发/测试阶段运行 `6201..6208` formal seeds。正式 panel 第一次执行由用户本地完成。
