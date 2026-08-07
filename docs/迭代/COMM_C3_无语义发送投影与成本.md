# COMM-C3 无语义发送投影与显式成本

## 设计边界

发送侧不新增独立“通信认知网络”。在统一 Subject Graph 节点上增加角色中立 `signal carrier port + gate` readout，与 action output、ThoughtEvent trace 并列。三 carrier 坐标仅是物理坐标，没有设计者语义。

物理成本为 active projection path 数 × 固定 cost units × 冻结 energy scale；不依赖内容幅值、符号、receiver、正确性或生态 outcome。只有存在有效 direct receiver、实际计算 direct projection 时结算额外成本。

## 正式机制结果

- seeds：15021～15026；
- 12 sender/receiver pairs / seed；
- ThoughtEvent recall → node state：精确；
- node state → carrier：精确；
- pending physical payload：精确；
- C1 neutral receiver batch：精确；
- content / zero-content projection cost：精确相等；
- 公共环境 signal field：不变；
- projection structure inheritance：精确；
- gate mutation：有界且确定性身份驱动。

## 下一边界

C4 必须把 sender content、physical transport、receiver availability 与内部 ThoughtEvent continuity 分开对照。只有 C4 才能讨论 communication 是否对 delayed/asymmetric information task 有因果作用；仍不能直接讨论语言或自然选择。
