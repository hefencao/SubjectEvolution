# FB-F1 本地 development 命令

本目录只提供执行入口；两条归因路径的设计权威仍是 `docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md`，不得从本文件反推新的局部实验树。

当前阶段是 **development，不是 formal preregistration**。clean-v5 是现有 scale8/1024 的干净 density1 对照。v6 的64-founder/64-cycle density2 bounded 结果仍可保留，因为32-object geometry未触发 scale-specific collision；但已上传的 v6 512-founder/256-object/1024-cycle long-run **不得作为 density2 证据**：256-object lattice 的 object0 与旧公共 helper staging 都位于 `(4,4)`，导致 response/access 出现大量意外 many-actor contact/contest。v7 只隔离这个 helper geometry，`<=128 objects` 保持历史 `(4,4)`，`256 objects` 使用 `(0,0)`，并在运行前 fail-fast 审计 staging 到普通 object contact geometry 的最小 periodic 距离。

2× candidate 的科学含义保持不变：responder/requester opportunities 从 founder 的1/4增至1/2，同时把每-object material减半，因此总 material/world-tick exact保持；contest probability、per-event damage/custody/maintenance 参数、learning、mutation、8 Action 与 reward/value 边界不变。注意这不等于 aggregate physical-cost exposure 固定：机会数增加本身可能增加 transition/damage/cost exposure，必须作为生态物理中介审计，不能把2×写成“纯粹多两倍训练样本”。

规模规则继续固化在 F1 harness：`founders < 500` 显式使用 CPU；`founders >= 500` 请求 `auto`，有 GPU 时走 hybrid GPU、无 GPU 时自动 CPU fallback。所有多 source 命令必须显式 `--max-workers`。

```bash
RESULT_ROOT="$(se-workspace path result)"

# F1-v7 corrected 2× attributable-experience 主 development：
# 512 founders / 256 objects，1024 cycles = 3072 ordinary world ticks。
# founders>=500 因而 backend 请求 auto；多 source 必须显式 --max-workers。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1 development \
  --output "$RESULT_ROOT/catalytic_feedback_network_incubation_f1_v7_density2_scale8_1024cycle_development.json" \
  --cycles 1024 \
  --population-scale 8 \
  --experience-density 2 \
  --seeds 5201 5202 5203 5204 5205 5206 5207 5208 \
  --max-workers 8
```

读取结果时按以下顺序判断，禁止先看 final alive 再反推学习成功：

1. `staging_geometry_audit.contact_clear == true`；`phase_physical_delta_audit.response.custody_contested_transition_losses == 0`；`phase_physical_delta_audit.access.custody_contested_transition_losses == 0` 且 `interaction_contested_access_losses == 0`。任何一项失败都先判实验 substrate 无效，不看人口或 mediation。
2. `response_cause_persistence_audit.different_nonzero_conditioning_event == 0`；允许 response provenance 对应 zero conditioning event 的自然消失，但不得出现 nonzero supersession 后仍解释为 exact response cause。
3. 检查 minimum alive、living founder lineages 与最大谱系占比，确认干净几何下搜索池是否仍发生深瓶颈。
4. 检查 topology / feedback / plasticity ecological mutation supply 与 learning-structure retention；8 Action 必须在普通 response 中继续全部出现，inherited strategy shortcut 必须全程为零。
5. 看 paired shared response Action divergence 的首次 onset、总数、比例和有 divergence 的 cycle blocks，而不是单独比较 arm fingerprint 或 final population。
6. 与既有 clean-v5 density1 的相同8 seed做严格 paired 对照：shared attributable experience 是否增加，Action mediation 是否更早/更频繁；同时审计 opportunity-dependent transition/damage/cost exposure，避免把生态负荷变化误称为学习样本效应。
7. 最后才比较 intact-write vs write-cut 的 alive / births / responder resource / lifecycle 方向，只有跨 source 一致且先通过前述机制门才允许讨论适应性。
8. 若 clean 2× 只改善 source health、未提高 Action mediation，或 mediation 增加却仍无跨 source 适应性方向，则停止4×/8× density与机械延长 tick；返回 effective experience、training distribution、credit identifiability、graph dynamics / accumulating eligibility / endogenous modulation / acquired-delta→Action-output mediation。禁止恢复 A7/Stage-3B/C/K3 selector/value、缩 Action 空间、调 seed/threshold 救结果。
