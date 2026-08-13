# 当前科学问题

## 1. 职责

本文档只登记**当前仍未解决、会改变下一科学决策的问题**。已冻结结果、已关闭问题和历史负结果不保留正文；它们只存在于 `docs/results/`。当前任务进度见 `PROJECT_STATUS.md`。

## 2. 活动问题注册表

| ID | 问题 | 当前证据边界 | 下一合法动作 |
|---|---|---|---|
| SG-10 | single-latest/single-coordinate Thought recall 的一般容量是否足够 | 已能支持受控 delayed chain，但未资格 multi-history、branch merge、旧 thought 重调用 | 只有在独立能力失败表明确认 recall capacity 是瓶颈后，才设计 bounded multi-history/multi-head ingress；禁止 oracle 选“正确 thought” |
| SG-11 | high-confidence policy 下 dynamic reversal 的可撤销 action/credit geometry | G6 精确重放 G4 trajectory：exposure/confidence `7/8`、hidden-history interference `8/8`、downstream realization clean `8/8`；因此是 mixed bottleneck，不是单一 history 或写入故障 | 一次只测试一个通用 graph-owned 候选；优先 exposure/confidence 调节，不得读 reversal phase/correct Action，不得把固定 temperature 提升或 temporal mix 与之混成同一候选 |
| SG-12 | `mean(expressed graph state)` 作为 global modulation readout 是否限制价值表达 | G0～G4 证明 fixed mean baseline 可形成多种受控/演化价值效应，但不是最优性证据 | 暂不修改；未来只有独立架构问题需要时，与 evolved/local modulation readout 做对照 |
| ENV-01 | 环境多元性是否足以支撑更一般主体能力 | 已有 multi-axis object/process/niche/custody substrate，但正式多元资格仍 parked | 先继续主体能力与 opportunity network；不得根据 alive/谱系结果闭环调单资源 |
| LANG-01 | signal/communication 何时资格为语言或认知 token | transport 与部分 communication substrate 已有，language selection/general language 未资格 | 必须先有跨情境组合、指称、未见组合与因果使用证据；禁止把路标码直接叫词义 |
| LANG-02 | 不同 seed/区域的对象指称如何比较 | node ID/token 不能直接对齐 | 使用功能/因果/结构/成本层级映射；observer mapping 不反馈给主体 |
| LANG-03 | 基础认知/语言是否出现结构同态 | 目前仅为研究假设 | 需要多世界独立样本、符号置换、未见组合与成本控制 |

## 3. SG-11：当前核心问题

当前统一 Subject Graph 已经具备：

```text
observation/state + retained graph state + Thought recall + ordinary feedback
→ same graph
→ Thought / Action
→ sampled-policy eligibility
→ feedback plasticity
→ learned deltas
→ future behavior
```

G0～G3 已经分别关闭 post-value delayed learning、heritable value locus、lifecycle leverage 和 de-novo static value selection 前置。**G4 static recoding 已资格**，并证明同一 positive value 可以跨不同 Action recoding 工作，因此当前核心缺口不是“有没有 feedback/value/learning loop”，而是**旧策略已高置信后，系统能否重新暴露替代 Action，并让 delayed credit 不被旧 thought-period Action history 持续干扰。** G5 排除了 cumulative history 作为唯一根因；G6 又在完全相同 G4 trajectory 上把两类因素正式拆开：exposure/confidence `7/8`，hidden-history interference `8/8`，而 downstream realization clean `8/8`。

任何下一实现都必须满足：

- 不读 outcome identity 来挑历史 Action；
- 不读 evaluator causal event/ThoughtEvent ID；
- 不使用 terminal flag/fixed response window；
- 不把 experiment task 的 reversal 边界写进 runtime；
- 默认旧机制保持兼容，若改变 shared semantics 必须 FULL；
- observer 可以分解 policy probability、eligibility、modulation、learned delta，但只读。


当前 root-cause 资格与优先级：

1. **有效 reversed-Action 暴露 / policy confidence（已资格，7/8）**：16 个 scheme 的 pre-reversal reversed-correct probability 均值约 `0.0488`，实际 reversal terminal correct exposure 均值约 `0.0916`，old mapping probability 均值约 `0.7432`。seed `279780215` 的一套 recoding 是预注册 exposure gate 的明确例外，因此不是 8/8 绝对规律。
2. **thought-period ordinary Action accumulation（已资格干扰，8/8）**：terminal-only credit 正向 row 比例 `0.819～0.906`，加入 hidden history 后降到 `0.667～0.778`，gap `0.115～0.177`；约 `0.146～0.188` 的 positive terminal signal 被 history 翻成 non-positive。它是稳定次级干扰，但 G6 不证明单独修它足以 reversal。
3. **downstream realization / parameter bound（当前排除，8/8 clean）**：actual update 与 combined linear signal 符号一致率 `0.993～1.0`，parameter-bound fraction 全为 `0`，zero-update-with-signal 最高约 `0.0035`。当前不要在 write/bound 上打补丁。
4. **temporal basis / modulation geometry**：existing dual basis 仍只是 substrate；G6 明确要求不要与 exposure 候选同轮混合。
5. **Thought recall**：仍无独立证据指认为瓶颈，SG-10 保持 blocked 条件。

## 4. SG-10：Thought recall 容量问题

当前 recall 是有界 bootstrap，而非 multi-head：最近 strict-prior ThoughtEvent 的有限 coordinate 进入 graph；graph 自身还有 retained node state。是否“容易断链”不能只凭结构直觉下结论，应以链长度、分支、旧信息重调用、两历史组合和干扰任务的能力边界为证据。

若未来引入 multi-history，应优先采用通用 bounded read heads / weighted aggregation；权重/addressing 属于主体结构，实验不得指定正确历史项。

## 5. Objective-Fact 不是价值

Objective-Fact 只描述客观发生了什么。价值解释必须来自 Subject Graph 的遗传/发育结构并接受生命周期选择；固定 value sign 只能作为 downstream component fixture。

## 6. 不属于本文档的内容

- 冻结面板数字/SHA：`docs/results/`；
- 当前任务状态：`PROJECT_STATUS.md`；
- 机制实现：`PARTITIONED_SUBJECT_GRAPH_VM.md`；
- Thought/语言长期研究设计：`THOUGHT_EVENT_LANGUAGE_COGNITION.md`；
- workflow/test/replay 命令：`WORKFLOW_PROFILES.md`、`TESTING.md`。
