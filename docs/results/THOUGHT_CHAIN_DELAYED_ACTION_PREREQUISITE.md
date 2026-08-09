# P2 多步 delayed ThoughtEvent chain → policy 前置资格

在六个 seed、16 subjects、4/6/8 hidden ticks 的五臂面板中，intact-chain 的 cue-consistent action 为 `288/288`；shuffled 为 `88/288`，zero-content 为 `54/288`。复审发现历史源码把 `cut-chain` 从初始化起关闭 recall，因此旧结果中的 cut 只能解释为 whole-run no-recall，不能解释成单次中点中断。现已修正为 identity recall + 仅在 `cut_tick` 将 ingress gate 置零一次，并以相同 6-seed formal panel 重跑；P2 仍通过且上述 intact/shuffle/zero 数值不变，修正版 cut 的指定 generation `parent_count=0`、随后 recall 恢复。机器修正决定见 `subject_vm_thought_chain_cut_control_semantics_correction_v1.json`。

所有 hidden 与 decision tick 的当前输入为零，ordinary policy memory 为零，每次激活前清空 node state，图只使用非 retained operators。因此该结果资格化多步链内容到真实 policy 的前置桥，但不证明环境或长程生态有效性。
