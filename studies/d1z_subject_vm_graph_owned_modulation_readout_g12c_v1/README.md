# SG-12C — graph-owned modulation readout substrate control

SG-12B 已证明 `mean(all fact-causal descendants)` 仍把普通 downstream computation 自动并入 value-readout owner。本门只改变 **modulation readout ownership**，不修改 Action exposure、policy temperature、sampled-policy eligibility、temporal basis、learning rate、Objective-Fact 定义或历史 selector。

候选新增 `node_modulation_gate`：它是普通 Subject Graph 节点结构字段，默认 `0`，随结构遗传，并可由 generic topology birth mutation 改变。SG-12A 的 Objective-Fact causal-root / zero-delay causal mask 保留；最终 readout 为 causal mask 内所有非零 readout gate 的绝对权重归一化加权和：

`sum(gate_i * state_i) / sum(abs(gate_i))`

因此一个节点可以继续参与普通 fact-driven graph computation，而 readout gate=`0` 时不自动成为 modulation co-owner。Objective-Fact 仍只是客观 causal input；普通 feedback gate/operator/graph edge 与 readout gate共同决定内部解释和 modulation sign。

component control 比较 legacy mean、SG-12A causal-subgraph mean 与新 graph-owned readout，并包含 zero fact、±fact、普通 fact-ingress gate 反号、readout gate 反号，以及 SG-12B 的 output-disconnected mirror descendant。该门只资格化 substrate/ownership separation，不证明 evolution 已经选择出有效 value readout，也不恢复 SG-11 endogenous exposure 资格。
