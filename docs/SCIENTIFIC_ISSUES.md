# 当前科学问题

## 1. 职责

本文档只登记**当前仍未解决、会改变下一科学决策的问题**。已冻结结果、已关闭问题和历史负结果不保留正文；它们只存在于 `docs/results/`。当前任务进度见 `PROJECT_STATUS.md`。

## 2. 活动问题注册表

| ID | 问题 | 当前证据边界 | 下一合法动作 |
|---|---|---|---|
| SG-10 | single-latest/single-coordinate Thought recall 的一般容量是否足够 | 已能支持受控 delayed chain，但未资格 multi-history、branch merge、旧 thought 重调用 | 只有在独立能力失败表明确认 recall capacity 是瓶颈后，才设计 bounded multi-history/multi-head ingress；禁止 oracle 选“正确 thought” |
| SG-11 | high-confidence policy 下 dynamic reversal 如何内生产生替代 Action exposure，并与 delayed credit geometry / retained temporal state 协同 | G6：exposure/confidence `7/8`、history interference `8/8`、downstream clean `8/8`；G8 oracle exposure 证明 downstream component sufficiency；SG-12C 后 G14～G20 对 output lifetime plasticity、lose-shift、binary affordance、existing temporal basis、factorial 与 effect-bearing eligibility 的 development controls 均不足或拮抗 | 暂停继续叠加 exposure/temporal knob；SG-13 retained-state evolvability owner 已关闭，下一步做 G4 episode-boundary/retained-state continuity task-identifiability control；不得读 phase/correct Action，不得用 oracle/fixed epsilon/latest/terminal selector |
| SG-13 | unified Subject Graph 的 retained-state substrate 是否具有自然可演化 owner，并且 G4 reversal 是否事实上排除了跨 episode retained state | runtime/storage 已支持 retained operators 与 `node_retention`，但 generic birth topology evolution 原先不能从 zero lineage 产生非零 retention；SG-13 component 已证明 role-neutral birth mutation 可产生 retention=`0.25` 并形成真实跨 tick state，shared config/lifecycle bounded FULL `16/16` 已通过 | 做 episode-boundary/retained-state continuity task-identifiability control。不得把当前 G4 negative 直接扩张为 retained-memory failure，也不得手填 task-specific memory answer |
| SG-12 | fact-causal value modulation 如何获得明确 graph-owned readout owner，而不是由所有 causal descendants 自动共同拥有 | SG-12A 已隔离 zero-fact Action-only leakage并通过 FULL；SG-12B 证明普通 fact descendant 仍会隐式 co-own；SG-12C 已用可遗传/可变 `node_modulation_gate` 解除 zero-gated descendant ownership，并保留 graph-controlled sign；shared config/storage/lifecycle bounded FULL `16/16` 已通过 | 在该 opt-in architecture control 下重新审查 SG-11 endogenous exposure；不得把 readout control 冒充 evolved value 或 autonomous exposure |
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

G0～G3 已经分别关闭 post-value delayed learning、heritable value locus、lifecycle leverage 和 de-novo static value selection 前置。**G4 static recoding 已资格**，并证明同一 positive value 可以跨不同 Action recoding 工作，因此当前核心缺口不是“有没有 feedback/value/learning loop”，而是**旧策略已高置信后，系统能否重新暴露替代 Action，并让 delayed credit 不被旧 thought-period Action history 持续干扰。** G5 排除了 cumulative history 作为唯一根因；G6 又在完全相同 G4 trajectory 上把两类因素正式拆开：exposure/confidence `7/8`，hidden-history interference `8/8`，而 downstream realization clean `8/8`。G7 的 graph-owned slow policy-gain 在 development `4/4` scheme 未过冻结 reversal 门并 HOLD；G8 则用只允许做 component test 的 oracle exposure，在完全不改变 hidden-history geometry 的前提下取得 `7/8` source qualification、`16/16` oracle scheme reversal 通过，并在无 oracle 的 post evaluation 中保留强 reversed policy。

任何下一实现都必须满足：

- 不读 outcome identity 来挑历史 Action；
- 不读 evaluator causal event/ThoughtEvent ID；
- 不使用 terminal flag/fixed response window；
- 不把 experiment task 的 reversal 边界写进 runtime；
- 默认旧机制保持兼容，若改变 shared semantics 必须 FULL；
- observer 可以分解 policy probability、eligibility、modulation、learned delta，但只读。


当前 root-cause 资格与优先级：

1. **effective alternative-Action exposure（已由 component oracle 建立因果充分性）**：G8 natural arm 与冻结 G4 max diff=`0.0`；oracle exposure 在 `16/16` recoding scheme 中达到 post-reversal `0.824～0.924` / gain `0.693～0.915`，完整 source qualification=`7/8`。oracle phase 中干预前的 ordinary policy sample correct fraction 已回升到 `0.410～0.628`，随后无 oracle post evaluation 仍维持强 reversed policy。因此 exposure 不再只是 G6 相关性定位，而是在 unchanged downstream loop / hidden-history geometry 下的 causal-sufficiency component condition。**非资格边界**：主体尚不会自主生成该 exposure；oracle/correct Action/phase label/forced exploration 均不是合法机制。
2. **slow lifetime confidence-control 作为 exposure mechanism（development HOLD）**：G7 给 Subject Graph 一个通用、zero-preserving 的 policy-gain control，并让它通过同一 lifetime feedback loop 学习；标准化接口尺度后 `2 seeds × 2 recoding` 仍只有 post-reversal `0.047～0.127`、gain `0.035～0.115`，4/4 未过冻结门。该 shared-runtime candidate 未晋升 main，当前不要继续调 gain curve、learning rate、horizon 或 fixed temperature 救援。
3. **thought-period ordinary Action accumulation（已资格干扰，8/8）**：G6 terminal-only credit 正向 row 比例 `0.819～0.906`，加入 hidden history 后降到 `0.667～0.778`，约 `0.146～0.188` 的 positive terminal signal 被翻为 non-positive。G8 没有修改这条 geometry 却仍在 oracle exposure 下学回去，所以 history interference 是真实次级干扰，但**不是 effective exposure 充分时的绝对阻断条件**。
4. **downstream realization / parameter bound（当前排除，8/8 clean）**：actual update 与 combined linear signal 符号一致率 `0.993～1.0`，parameter-bound fraction 全为 `0`。G8 强学习进一步支持当前不要在 write/bound 上打补丁。
5. **post-SG12C local-route evidence（development HOLD）**：G14 lifetime output-coupling plasticity 实际发生但 reversal 更差；G15 adverse lose-shift 有局部改善但不足；G16 二元 affordance 仍锁死旧 mapping；G17 `slow+fast` 与 G18 fast-only temporal basis 都是部分有效而不足；G19 两轴 factorial 出现拮抗；G20 effect-bearing eligibility ownership 只强化 forward。现阶段不得继续通过加大 self-inhibition、temporal mix、改 decay、缩 Action surface 或 effect selector 调到通过。
6. **retained temporal state / task identifiability（当前优先）**：G4 每 episode 清空 graph node state / ThoughtEvent transient，且现有 G4 graph 没有非零 retained node。runtime 虽已有 retained operator 与 `node_retention`，generic birth mutation 原先却不能从 zero lineage 产生非零 retention。SG-13 retained-state evolvability owner 已通过 bounded FULL `16/16`；下一步独立测试 episode-boundary continuity 是否改变 reversal identifiability。
7. **modulation ownership 已有 architecture control**：SG-12C graph-owned `node_modulation_gate` 已通过 bounded FULL `16/16`，zero-gated fact descendant 不再自动 co-own readout；后续 SG-11/SG-13 实验应使用/对照这一显式 opt-in control，但不得把它冒充 evolved value。
8. **Thought recall**：仍无独立证据指认为瓶颈，SG-10 保持 blocked 条件；retained-state continuity 与 multi-history recall 必须分开验证。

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
