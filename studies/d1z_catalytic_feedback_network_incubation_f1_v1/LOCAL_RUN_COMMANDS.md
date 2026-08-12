# FB-F1 本地 development 命令

本目录只提供执行入口；两条归因路径的设计权威仍是 `docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md`，不得从本文件反推新的局部实验树。

v11 已修复 interaction-family positional routing；v12 dual-timescale long-run 仅为 `2725/160444=1.6984%`，因此停止 temporal 参数救援。上传的 v13 512-founder×1024-cycle×8-source long-run 在 post-sample sampled-policy owner 下达到 `3849/140642=2.7367%`，且7/8 source 的 divergence fraction 高于 v12，说明跨 categorical sample 的 causal owner 是真实能力增益；但 alive/birth/resource 仍跨 source 混合，不能资格化适应性选择。

源码复审确认 v13 只给 Action-output node bias 写 sampled-policy decision trace，不能把已 sampled Action 的 causal credit 传回产生该 logit 的上游 graph 参数。F1-v14 显式启用 `sampled-categorical-causal-ancestry-score-v1`：ordinary categorical sample 完成后，用同一 categorical score residual 沿当前 tick 实际执行的 SubjectVM causal Jacobian 回传到 eligible node bias 与 edge forward-gate。delay>0 edge 只可按其实际 previous-state input 获自身 gate credit，不跨 tick 追溯 source node；clip/饱和边界 fail-closed。该 commit 不读取 world outcome、feedback、response/contest phase、A7/K3、reward/value 或历史 selector，也不能回流当前 Action。

64-founder×64 三 source 与 512-founder×8 双 source bounded mechanism 已通过：三 source 的 upstream edge marks 为 `3209/3624/2809`、edge updates 为 `1828/1909/1398`；scale8 双 source edge marks 为 `2289/2870`、edge updates 为 `1406/1663`。v11 routing 继续 actual=exchangeable、slot mismatch=0、full shadow exact。该证据只资格化 sampled-policy causal ancestry seam，不资格化 RL、正确归因或适应性选择。

规模规则继续固化在 F1 harness：`founders < 500` 显式 CPU；`founders >= 500` 请求 `auto`，有 GPU 时使用 hybrid GPU、无 GPU 时 CPU fallback。所有多 source 命令必须显式 `--max-workers`。

```bash
RESULT_ROOT="$(se-workspace path result)"

# F1-v14 scale8 / density2 / 1024-cycle paired long-run：
# 512 founders / 256 objects / 3072 world ticks / 8 independent sources。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1 development \
  --output "$RESULT_ROOT/catalytic_feedback_network_incubation_f1_v14_sampled_policy_causal_ancestry_scale8_1024cycle_development.json" \
  --cycles 1024 \
  --population-scale 8 \
  --experience-density 2 \
  --seeds 5201 5202 5203 5204 5205 5206 5207 5208 \
  --max-workers 8
```

解释顺序固定：

1. 先过既有 geometry / response-cause / 8-Action 硬门；污染时停止 science interpretation。
2. `sampled_policy_causal_eligibility_audit.schema` 必须是 v2，并确认 ancestry decision schema；`commit_after_categorical_sample=true`、`sampled_action_fact_consumer=true`，但 `current_policy_reentry_consumer=false`、`world_outcome_consumer=false`、`feedback_consumer=false`、`phase_or_event_identity=false`、`reward_or_value_semantics=false`。
3. intact 必须有非零 `marked_causal_edges`，且 `feedback_plasticity_accounting.updated_edges > 0`；这证明 v14 真正把 sampled-policy causal owner 扩到上游 graph 参数，而不是退回 v13 output-bias-only。
4. v11 routing 合同必须保持：actual direct=exchangeable、slot mismatch=0、full-shadow Action/modulation exact=1，direct route 后 modulation/Action potential 改变=1。
5. 与 v13、v12、clean-v7 同8 seed比较 paired shared-response Action divergence 的 onset/count/fraction/block/source stability，并比较 intact-vs-cut alive、births、original-responder resource gain；不得以单一 source 改善资格化。
6. 若 v14 mediation 继续提高但 ecology 仍混合，执行 `STOP-CREDIT-STRUCTURE-EXPANSION`：不再增加 ancestry depth、时间尺度、score 变体或 selector，下一步转向 selection/world-consequence identifiability，检查当前世界是否缺少必须依赖 lifetime learning 的可辨识 tradeoff。
7. 禁止 score residual/temperature/temporal decay/mix、seed/horizon/density rescue；禁止 A7/K3/value、response-specific slot、历史 event selector、Action-space 缩减。
