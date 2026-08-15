# SG-38 原始物理 ThoughtEvent 分层归因 formal

状态：`NOT-QUALIFIED-ORIGINAL-PHYSICAL-THOUGHTEVENT-LAYERED-ATTRIBUTION`。

## 完整性

- frozen panel：8 source × 2 physical causal world × 2 custody recoding × 5 arm = 160 records；
- 用户本地 160/160 完成；
- frozen target verifier通过；
- authority assembler 从原始160 records独立重组；
- 上传 `formal_report / formal_assessment / execution` 与独立重组结果 byte-exact；
- 0/8 source通过要求“同一source四个 world×recoding 全部资格”的正式门。

## 这不是“没有学会 causal layer”

32 个 intact source×world×recoding 组合中：

- causal physical gain：32/32 达到 `>=0.20`；范围约 `0.2083..0.5833`；
- causal edge alignment：32/32 达到 `>=0.25`；范围约 `0.2622..0.5902`；
- physical causal ground truth / causal Thought ancestry / pre-delayed carrier isolation / Action exposure / no-selector / ordinary physical manifestation 全部健康；
- causal-recall-cut、noncausal-recall-cut、zero-value、plasticity-write-cut 的正式 controls 全部通过。

真正失败只出现在层位特异性：

- `noncausal_physical_gain_bounded`：17/32 失败；
- `attribution_margin`：7/32 失败；
- 15/32 combination完整资格，但没有任何source能同时让四个combination全部资格。

因此合法结论是：**当前网络在 controlled value 下能够把延迟失物后果写入真实 causal ThoughtEvent，并通过 ordinary custody policy 显化成“提前 contained / 攻击时 contained”行为；但在单实体48-episode formal 中，非因果历史层位经常同时获得可观的 retained behavior change，尚未资格成稳定的分层 attribution。**

这不是 value middleware、A7、physical actuator 或 causal-history availability failure。

## 下一分流

按 `docs/迭代/v0.193_思维链分层归因主实验链路.md` 第7节，只允许进入“feedback到达但历史 eligibility 不够分层”的根因诊断。

SG-39 首先区分：

1. 单实体48次经验中，非因果 Action 与 loss 的偶然相关被普通 plasticity 学入；
2. 即使经验增加、偶然相关收敛，当前 eligibility 仍系统性把 credit 写入非因果层。

不得回到 acquisition/reproduction/value-selection 代理路线，也不得事后放宽 SG-38 的 noncausal/margin formal 门。
