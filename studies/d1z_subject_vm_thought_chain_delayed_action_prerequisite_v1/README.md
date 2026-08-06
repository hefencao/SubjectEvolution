# P2 多步 delayed chain-to-action 前置资格

该研究在 4、6、8 个当前输入为零的 hidden ticks 中，只允许 latest-parent ThoughtEvent 继续传播，最终进入真实 categorical policy。普通 policy memory 为零，非 retained graph operators 且每次激活前清空 node state。它不使用环境结果、reward、communication，也不授权长程有效性。
