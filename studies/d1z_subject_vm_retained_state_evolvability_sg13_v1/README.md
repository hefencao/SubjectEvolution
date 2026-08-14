# SG-13：retained state 可演化参数 owner（QUALIFIED-COMPONENT）

当前 Subject VM 早已把 `node_retention` 作为结构字段保存，并支持
`OP_RETAINED_LINEAR / OP_RETAINED_TANH`；activation 也真实读取上一 tick
`node_state`。但 SG-06A generic topology birth evolution 过去只能突变 node
expression/operator/phase/input/output/modulation 与普通 edge 参数，**没有任何
owner 能从零产生非零 `node_retention`**。因此一个普通 operator 即便突变成
retained operator，只要祖先 retention 为零，仍然没有跨 tick retained state。

本轮只补这个 role-neutral 参数 owner：

- `node_retention_probability` 默认 `0`；旧 topology 配置与 canonical identity 不变；
- 只有显式启用时才要求 `retention_mutation_std/min/max`；范围固定在 runtime
  原有合法区间 `[0, 1]`；
- mutation 只由 stable parent/child identity 派生，不读 Action、feedback、value、
  outcome、node role 或实验标签；
- `node_retention` 仍是原有 structural field，出生结构继承不变；
- mutation 成本进入现有 topology birth-mutation accounting，没有新成本旁路。

确定性 component 中，control child retention=`0`，首次输入 state=`1`，下一
zero-input tick state=`0`；treatment 由 generic birth mutation 得到
retention=`0.25`，下一 zero-input tick 保留 state=`0.25`。零 mutation 下手工存在的
非零 retention 仍精确遗传。

该结果只资格化 **retained-state evolvability substrate**，不资格化 G4 reversal、
记忆策略、价值解释或 autonomous exposure。下一科学门应先重新审查 G4 episode
reset / retained-state continuity 的任务可识别性，再决定是否需要新的 policy-control
机制；不得把本 component 手工 retention 值当成 G4 答案。
