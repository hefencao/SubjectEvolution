# FB-F1 本地 development 命令

本目录只提供执行入口；两条归因路径的设计权威仍是 `docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md`，不得从本文件反推新的局部实验树。

当前阶段是 **development，不是 formal preregistration**。v1～v4 的结果全部保留，但 v5 已发现并修复一个足以污染旧 population-collapse 的 phase-geometry bug：quiet contest slot 在公共 far staging 后没有恢复 incumbent carrier/object 位置，导致 access tick 出现本不应存在的 unrelated many-actor contest。v5 同时把反馈网络 recurrent dynamics 本身纳入 SG-06A role-neutral topology evolution（operator/phase/edge routing/parameter），固定 node/edge expression 与 8 个 Action output identity。shared selector-free plasticity、world leverage、contest schedule、resource budget、learning rate、Action 集合与 reward/value 边界均未修改。

规模规则继续固化在 F1 harness：`founders < 500` 显式使用 CPU；`founders >= 500` 请求 `auto`，有 GPU 时走 hybrid GPU、无 GPU 时自动 CPU fallback。所有多 source 命令必须显式 `--max-workers`。

```bash
RESULT_ROOT="$(se-workspace path result)"

# clean-v5 主 development：512 founders / 128 objects，1024 cycles = 3072 ordinary world ticks。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1 development \
  --output "$RESULT_ROOT/catalytic_feedback_network_incubation_f1_v5_scale8_1024cycle_development.json" \
  --cycles 1024 \
  --population-scale 8 \
  --seeds 5201 5202 5203 5204 5205 5206 5207 5208 \
  --max-workers 8
```

读取结果时按以下顺序判断，禁止先看 final alive 再反推学习成功：

1. `phase_physical_delta_audit.access.custody_contested_transition_losses == 0` 且 `interaction_contested_access_losses == 0`；若不满足，先处理 phase substrate，不解释为学习结果。
2. 检查 minimum alive、living founder lineages 与最大谱系占比，确认干净几何下搜索池是否仍发生深瓶颈。
3. 检查 topology / feedback / plasticity ecological mutation supply 与 learning-structure diversity；8 Action 必须继续全部可达，inherited strategy shortcut 必须全程为零。
4. 看 paired shared response Action divergence，而不是单独比较 arm fingerprint 或 final population。
5. 将 divergence 与 delayed-interaction presence/signed-delta → Action-output direct mass、output local plasticity、modulation/acquired-parameter mediation 同时解释。
6. 只有在 clean-v5 长程仍出现“consequence path + 大量 lifetime write，但 shared response mediation 接近 0”时，才进入 credit/output substrate 根因分析；不得恢复 A7/Stage-3B/C/K3 selector/value、缩 Action 空间、机械增加 tick、调 learning rate 或降低 contest consequence。

在 v5 的 clean 1024-cycle source-health/mediation 结果出来前，不运行 2048/4096-cycle replication。
