# SG-04：One-proposal 多历史聚合合同

本轮将候选数量、历史内容和 normalization placement 分离。Duplicate-primary 与 zero-contrast-secondary 控制证明“逻辑上有两个输入”本身不会改变 top-1 proposal；真正变化来自第二历史内容及 normalization 放置。

Facts-first 与 proposal-first 都能保持一个 proposal 和一个 event budget，但在冻结 panel 中并不结构等价。当前只冻结 count-only 附加读取量：第二历史增加一个 distinct reference read 和 21 个 Objective-Fact coordinate reads。尚未定义物理能量换算和 source-health，因此不授权 runtime 实现。
