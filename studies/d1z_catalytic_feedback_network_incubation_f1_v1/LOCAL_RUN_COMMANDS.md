# FB-F1 本地 development 命令

本目录只提供执行入口；两条归因路径的设计权威仍是 `docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md`，不得从本文件反推新的局部实验树。

clean-v7 density2 已触发 density stop rule；v11 已修复 interaction-family positional routing；v12 dual-timescale temporal basis 在 512-founder×1024-cycle×8-source long-run 中只把 aggregate paired Action divergence 从 v11 的 `2706/160354=1.6887%` 变为 `2725/160444=1.6984%`，仍低于 clean-v7 的 `1.8295%`，生态方向也继续混合。因此停止第三时间尺度、decay/mix、seed、density 与 horizon rescue。

源码 ownership 复审确认旧 local eligibility 在 Subject-VM activation 内、ordinary categorical Action sample **之前**提交，无法表达哪一个 stochastic policy decision 实际跨过 policy→world 因果边界。F1-v13 显式启用默认关闭的 `sampled-categorical-output-score-v1`：ordinary categorical sample 完成后，以 `(one_hot(sampled_action)-p)/temperature` 的 score residual 乘 Action-output node 的局部可微贡献写独立 slow/fast decision eligibility；commit 不读取 world outcome、feedback、response/contest phase、A7/K3 或 reward/value，也不能回流当前 Action。F1-v13 的 feedback plasticity 只读取 prior `sampled-policy-decision-v1` output-node trace，edge/local-activity eligibility 不参与本轮 parameter update，用于隔离检验缺失 owner。

64-founder×64 三 source 与 512-founder×8 双 source bounded mechanism 已通过：每 source/arm 都有大量 post-sample decision marks，`updated_edges=0`；temporal observer 读取 decision source；v11 routing 继续保持 actual=exchangeable、slot mismatch=0、full shadow exact，direct route 后 modulation/Action 仍改变。该证据只资格化 sampled-policy causal eligibility seam，不资格化 RL、正确归因或适应性选择。

规模规则继续固化在 F1 harness：`founders < 500` 显式 CPU；`founders >= 500` 请求 `auto`，有 GPU 时使用 hybrid GPU、无 GPU 时 CPU fallback。所有多 source 命令必须显式 `--max-workers`。

```bash
RESULT_ROOT="$(se-workspace path result)"

# F1-v13 scale8 / density2 / 1024-cycle paired long-run：
# 512 founders / 256 objects / 3072 world ticks / 8 independent sources。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1 development \
  --output "$RESULT_ROOT/catalytic_feedback_network_incubation_f1_v13_sampled_policy_causal_eligibility_scale8_1024cycle_development.json" \
  --cycles 1024 \
  --population-scale 8 \
  --experience-density 2 \
  --seeds 5201 5202 5203 5204 5205 5206 5207 5208 \
  --max-workers 8
```

解释顺序固定：

1. 先过既有 geometry / response-cause / 8-Action 硬门；污染时停止 science interpretation。
2. `sampled_policy_causal_eligibility_audit` 必须显示大量 post-sample marks；`commit_after_categorical_sample=true`、`sampled_action_fact_consumer=true`，但 `current_policy_reentry_consumer=false`、`world_outcome_consumer=false`、`feedback_consumer=false`、`phase_or_event_identity=false`、`reward_or_value_semantics=false`。
3. `temporal_eligibility_mixing_audit.eligibility_source_schema` 必须是 `sampled-policy-decision-v1`；intact 的 `feedback_plasticity_accounting.updated_edges` 必须为 0，证明本轮只读 Action-output decision trace。
4. v11 routing 合同必须保持：actual direct=exchangeable、slot mismatch=0、full-shadow Action/modulation exact=1，direct route 后 modulation/Action potential 改变=1。
5. 与 v12、v11、clean-v7 同8 seed比较 paired shared-response Action divergence 的 onset/count/fraction/block/source stability，并比较 intact-vs-cut alive、births、original-responder resource gain；不得以单一 source 改善资格化。
6. temporal decomposition 此时必须解释 **decision-conditioned eligibility** 的 response/contest/older contribution，而不是旧 local-activity trace；observer component 仍不得进入 runtime。
7. 若 v13 仍不能形成跨 source 更稳定的 mediation/生态方向，不得调 score residual、temperature、temporal decay/mix、seed/horizon/density，也不得再加 credit selector。下一步优先重审 F1 selection identifiability/world consequence distribution：当前生态是否可被静态遗传策略近似解决、是否缺乏必须依赖 lifetime learning 的 regime-dependent tradeoff。
