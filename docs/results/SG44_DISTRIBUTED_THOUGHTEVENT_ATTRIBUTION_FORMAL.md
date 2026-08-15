# SG-44 bounded distributed ThoughtEvent attribution — formal

状态：`QUALIFIED-BOUNDED-DISTRIBUTED-THOUGHTEVENT-ATTRIBUTION`，7/8 source。

## 能力边界

本门保持 SG-38 原网络、48-episode物理抢夺fixture、两种 custody Action recoding与全部 causal/value/write/selector controls不变；没有新增 prediction layer、generalization layer 或 topology layer。

资格语义不是“选择唯一 ThoughtEvent”。主体内部允许 early/late 等多个历史表示同时保留非零 credit；probe只读取 relative contribution。formal 要求 world causality 从 exposure-causal 切到 defense-causal 时，learned-edge 与 physical behavior 的 relative distribution 同方向重排，同时保留 causal gain/edge 与 intervention controls。

正式8个source中7个全部通过两种recoding。唯一失败 source `2067587555` 的 `rest-contained / defense-causal` 仍保持正确 distributed reweight：edge reweight=`+0.865776`、physical reweight=`+1.166667`；但 defense causal edge=`0.229488 < 0.25`，并使 other-stage-cut preservation edge未过冻结floor。该 source 的 `signal-contained` recoding通过。

因此合法结论是：**现有 Subject Graph 在不增加新网络层时，已资格 bounded distributed ThoughtEvent attribution：多个历史 credit 可并存，并会随真实 world causal structure 系统性重排，最终经 ordinary policy/custody owner改变物理行为。**

## 不资格内容

本结果不资格：

- arbitrary unbounded historical-event retrieval / dense attention；
- explicit prediction model；
- generalization/topology evolution；
- evolved value；
- general reinforcement learning；
- inherited acquired causal content。

下一阶段先盘点归因后的 lifetime learned state 与 hereditary structure owner，验证 learning capacity / causal knowledge persistence / birth reset边界，再决定如何进入多代 catalytic selection；不为了当前 attribution benchmark增加预测层。
