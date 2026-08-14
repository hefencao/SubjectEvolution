# SG-28 value-axis route recovery

SG-28 是 **retrospective observer-only 路线恢复**，不重跑世界、不新增 qualification gate，也不把已经看过的 SG-19 / SG-25 冻结结果伪装成预登记实验。

重新读取 `docs/迭代/v0.193_主体图统一能力实验重新对齐.md` 后，本门直接检查一个被前几轮局部归因遮住的上游前提：SG-19 为什么要求 `acquisition-positive + reproduction-positive`，以及这里的 `reproduction-positive` 是否真的已经被世界选择证明为稳定正确方向。

实际代码中的 reproduction readout 指向 ordinary feedback Objective-Fact `resolution_energy_cost`。这个 fact 只陈述 accepted Action 的客观能量成本；它没有 `good/bad` 语义。正/负 modulation 是 Subject Graph 对 fact 的解释，不是 fact 本身的标签。

本门只聚合两份冻结证据：

1. SG-19：逐 source 比较 acquisition / reproduction 两个轴的 mutation supply → final sign enrichment，以及 intact 相对 write-cut 的 learning-specific enrichment gap；
2. SG-25：读取已冻结的 `positive / negative / neutral-sham` rare-focal sign surface，不重新解释 near-miss。

路线判据不是新 formal gate，而是问题定义恢复：如果 reproduction static scalar sign 没有 source-independent winner，就不得继续把“positive sign 为什么没有转成 descendants”作为 VAL-01 的主问题。SG-26 / SG-27 的 later-turnover evidence 保留为真实 negative/localization 资产，但不再承担“救 positive sign”的职责。

下一合法 component 转为 unified Subject Graph 的 **context-conditioned graph-owned value interpretation**：同一个 Objective-Fact 可由 ordinary body/context state 改变其 modulation interpretation，再通过既有 eligibility / lifetime plasticity 改变未来行为。controlled-value middleware 只允许验证后半链；不能把某个 sign、生命周期 outcome、phase、正确 Action 或 observer selector 送回主体。
