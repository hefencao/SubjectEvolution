# ATTR-LQ1F retained-context temporal-identifiability root-cause audit

状态：**POSTHOC ROOT-CAUSE SUPPORTED / no rescore**。

本审计使用冻结 LQ1F target/source identity 重放 eligibility 生命周期，只解释 `6/8 NOT_SUPPORTED` 的机制，不改变 formal gates、source qualification 或既有 SG-44/SG-57 capability。

## Source-first finding

LQ1/LI0 为了让 ordinary stage context 穿过 same-tick internal activation，使用现有 `OP_RETAINED_LINEAR(retention=1.0)`。ordinary learned edges 0..3 从 retained early/late context进入最终 Action；internal learned edges 10..13 从 transient internal recall carrier进入 Action。

关键区别是：retained ordinary context 在原 stage Action 后仍然是后续普通 policy decision 的真实 causal input。sampled-policy eligibility 每次 ordinary Action 后都按当前 graph causal ancestry重新 commit，因此这些 retained ordinary edges 会被**合法重新标记**，而不是保存“原 early/late ThoughtEvent 决策发生时”的唯一时间戳。

对 formal critical failure `73806/rest-contained` 的 unchanged-source first-episode replay：

| world | feedback 前 ordinary early age | ordinary late age | internal early age | internal late age |
|---|---:|---:|---:|---:|
| exposure-causal | 0 | 0 | 2 | 0 |
| defense-causal | 0 | 0 | 3 | 1 |

同一结构在 qualified comparison source `73801` 也完全复现：ordinary 两个 stage 在 delayed feedback 时都 age=0，而 internal transient path仍保留 early/late recency separation。说明这是 fixture/owner composition 的结构属性，而不是 73806 特有 wiring bug。

在 exposure-causal 中，early Action 后发生 attack/loss settlement 的普通 `Simulation.step()`；early retained context仍进入 responder policy，因此 ordinary early edges在 loss 已发生后重新 age=0。late Action 后 early+late retained context共同参与 Action，两个 ordinary stage又一起 age=0。defense-causal 的 late Action与随后 attack settlement同样刷新 retained ordinary causal ancestry。

所以 LQ1F 实际把两个不同问题混在一个 cross-world stage gate 中：

1. **持续状态当前仍在因果上影响后续 Action吗？** —— 是，因此重新 mark eligibility 是 runtime 正确行为；
2. **哪一次历史 ThoughtEvent 是原始 delayed outcome 的 early/late causal decision locus？** —— 单靠持续参与后续 Action 的 retained ordinary edge 当前 eligibility age不能唯一回答。

这使“retained ordinary context = 原 ThoughtEvent 时间层标签”在 delayed feedback 时不可识别。73806 中 ordinary relative reweight `-0.16527` 恰好压过 internal `+0.10880`，形成 combined `-0.05647`；不是 Action mapping断路。

## Competing-explanation disposition

- `A_signal_exposure_insufficient`：不是主要根因；96 episodes固定且多数 source/per-world path健康，不准加 experience rescue。
- `B_owner_missing`：反证。BM0/LQ1/LQ1F mapping、per-world causal physical path与 exact cuts 均存在。
- `C_value_system_absent`：本 fixture 使用 controlled-value scaffolding；不能外推 general value，但不足以解释 retained ordinary time identity collapse。
- `D_selection_pressure_insufficient`：不适用，本 study不是 lifecycle selection。
- `E_task_not_identifiable`：**SUPPORTED**，具体为 retained-context temporal credit geometry conflates original stage identity with later legitimate causal participation。

## Why not temporal-mix tuning

SG-11G5 已证明 existing dual temporal basis可形成 observer-side recency geometry，但不授权 fixed temporal mix/latest/terminal selector；SG-11G14–G20 后又明确冻结继续调 temporal mix、decay、terminal ownership 的局部 rescue。LQ1F 因此不能把同一已否决路线重新包装成修复。

## Boundary / next action

当前没有证据支持新增 selector、DAG credit walker、Q/value/planner、第二 memory 或 topology mechanism。LQ1F 应关闭为 bounded formal negative；SG-44/SG-57 与 ATTR-IE0保留各自原 claim。

若未来自然任务明确要求区分“持续状态当前因果贡献”与“最初历史 decision locus”的 learned credit，必须先提出一个新的、可由现有 owners 不能解释的 observation，再经过 new-mechanism gate；不得从本次 negative 自动派生新 credit owner。
