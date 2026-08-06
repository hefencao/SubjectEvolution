# SG-04 one-proposal multi-history aggregation 冻结结果

本轮离线重建四个 source、20 个冻结 target，比较 top-1、duplicate-primary、zero-contrast-secondary、equal-fact mean 和 equal-proposal mean。两个中立控制及当前 runtime equal-fact 语义均 20/20 精确重建。

所有 profile 都保持每 event 一个 proposal output 与一个 event budget。Top-2 相比 top-1 至少新增一个 distinct history read 和 21 个 Objective-Fact coordinate reads；这些只是 count-only 操作量，尚未转换为实体能量 debit。

Equal-fact 与 equal-proposal normalization placement 在 16/20 target 的 vector 上不同，并在 2/20 target 改变 bounded-delta sign、3/20 target 改变 transaction availability；只有 2/4 source 结构稳健。因此 one-proposal 合同可表达，但 aggregation placement 未资格，且 runtime physical cost/source-health 尚缺失。不得从本 panel 选择一个“更好”的 profile或启用 runtime top-2/multi-head。
