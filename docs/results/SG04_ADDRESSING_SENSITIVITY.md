# SG-04 fixed-bootstrap addressing sensitivity 冻结结果

四个独立 source、20 个冻结 aligned target events 在 `latest/oldest × top-1/top-2` 四种 read-only addressing profile 下保持物理轨迹精确一致。

`latest` 与 `oldest` 的 top-1/top-2 proposal 在 20/20 target 中完全一致；top-2 也在 20/20 target 中保持当前 top-1 primary historical event。然而加入第二个历史候选并等权聚合 Objective-Fact 后，15/20 modulation signal、14/20 bounded delta、3/20 transaction availability、2/20 target identity 和 3/20 delta sign 发生变化，4/4 source 都存在结构变化。

因此当前 SG-09/SG-03 证据不依赖 latest/oldest tie-break，也不依赖 primary winner identity 的改变；它依赖 top-1 allocation。不得将当前结果直接推广到 top-2、multi-history 或 multi-head，也不得从本轮选择一个“更好”的 profile。任何 multi-history 实现都需要独立的一-proposal aggregation、成本、健康与控制合同。
