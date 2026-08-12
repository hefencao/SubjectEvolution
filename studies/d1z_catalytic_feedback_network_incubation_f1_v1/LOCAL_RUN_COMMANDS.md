# FB-F1 本地 development 命令

本目录只提供执行入口；两条归因路径的设计权威仍是 `docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md`，不得从本文件反推新的局部实验树。

当前阶段是 **development，不是 formal preregistration**。v5 已获得 clean phase 长程；v6 不修改 shared plasticity，而新增 observer-only temporal/cause audit，并新增一个由原催化构想直接导出的 2× attributable-experience density candidate。2× candidate 把 responder/requester opportunities 从 founder 的1/4增至1/2，同时把每-object material减半，因此总 material/world-tick exact保持；contest probability、custody/requester consequence、learning rate、mutation、8 Action 与 reward/value 边界不变。

规模规则继续固化在 F1 harness：`founders < 500` 显式使用 CPU；`founders >= 500` 请求 `auto`，有 GPU 时走 hybrid GPU、无 GPU 时自动 CPU fallback。所有多 source 命令必须显式 `--max-workers`。

```bash
RESULT_ROOT="$(se-workspace path result)"

# F1-v6 2× attributable-experience 主 development：
# 512 founders / 256 objects，1024 cycles = 3072 ordinary world ticks。
# founders>=500 因而 backend 请求 auto；多 source 必须显式 --max-workers。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1 development \
  --output "$RESULT_ROOT/catalytic_feedback_network_incubation_f1_v6_density2_scale8_1024cycle_development.json" \
  --cycles 1024 \
  --population-scale 8 \
  --experience-density 2 \
  --seeds 5201 5202 5203 5204 5205 5206 5207 5208 \
  --max-workers 8
```

读取结果时按以下顺序判断，禁止先看 final alive 再反推学习成功：

1. `phase_physical_delta_audit.access.custody_contested_transition_losses == 0` 且 `interaction_contested_access_losses == 0`；`response_cause_persistence_audit.different_nonzero_conditioning_event == 0`；否则先处理 phase substrate。
2. 检查 minimum alive、living founder lineages 与最大谱系占比，确认干净几何下搜索池是否仍发生深瓶颈。
3. 检查 topology / feedback / plasticity ecological mutation supply 与 learning-structure diversity；8 Action 必须继续全部可达，inherited strategy shortcut 必须全程为零。
4. 看 paired shared response Action divergence，而不是单独比较 arm fingerprint 或 final population。
5. 将 divergence 与 delayed-interaction presence/signed-delta → Action-output direct mass、output local plasticity、modulation/acquired-parameter mediation 同时解释。
6. 与既有 clean-v5 1×density 的相同8 seed结果比较：先看 paired mediation onset 与 source/lineage health，再看 lifecycle方向；2×density若只改变人口而不提高稳定行为中介，不得继续增加density。
7. 若 2× clean longrun 仍只有稀疏/非适应性 mediation，才进入通用 credit/output substrate 根因分析；不得恢复 A7/Stage-3B/C/K3 selector/value、缩 Action 空间、机械增加 tick、调 learning rate 或降低 contest consequence。

在 v5 的 clean 1024-cycle source-health/mediation 结果出来前，不运行 2048/4096-cycle replication。
