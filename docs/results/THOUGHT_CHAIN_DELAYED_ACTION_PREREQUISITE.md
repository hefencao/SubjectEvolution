# P2 多步 delayed ThoughtEvent chain → policy 前置资格

在六个 seed、16 subjects、4/6/8 hidden ticks 的五臂面板中，intact-chain 的 cue-consistent action 为 `288/288`；shuffled 为 `88/288`，zero-content 为 `54/288`。Intact、shuffled 和 zero 的 search/read/ingress 成本精确相同；完整 parent DAG、latest-parent identity 和中点 cut 均精确。

所有 hidden 与 decision tick 的当前输入为零，ordinary policy memory 为零，每次激活前清空 node state，图只使用非 retained operators。因此该结果资格化多步链内容到真实 policy 的前置桥，但不证明环境或长程生态有效性。
