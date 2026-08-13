# SG-12B — fact-causal descendant ownership minimal diagnostic

SG-12A 已阻断 zero Objective-Fact 下 Action-only state 对 modulation 的越权，但当前 readout 对**全部 zero-delay fact-causal descendant state 求 mean**。G13 capacity-matched control 表明一旦增加由 fact 驱动的普通控制计算，forward learning geometry 仍会被改变，因此本门先做最小 ownership diagnostic，不继续 exposure 调参。

两臂保持同一 positive Objective-Fact、同一 G4 value interpretation gate、同一 categorical policy/eligibility/Action output path。实验臂只增加 1 个 output-disconnected、non-plastic、zero-delay mirror node：`mirror=-fact_interpretation`。如果仅此节点就能改变 modulation/lifetime write，则说明 SG-12A 的“causal-subgraph mean”仍把 downstream ordinary computation 隐式并入 value-readout owner。

该 diagnostic 不提出修复，也不授权 root-only selector。下一 architecture candidate 必须重新审查怎样让 Subject Graph 拥有明确的 modulation readout，而不是继续缩短/挑选某个因果位置。
