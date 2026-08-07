# COMM-C7 主体所有的角色中立 receiver target selection

C7 只解决 C6b 遗留的最后一个直接通信所有权缺口：receiver target 不再固定使用 `partners[:,0]`，而是由 Subject Graph 独立 target projection 在本 tick 已采样的 4 个 partner slots 中选择。

目标投影与三坐标 carrier projection 平行而独立：node state × heritable target gate 累加到 role-neutral slot score；无效候选被屏蔽，最大 score 的有效 slot 被选择，平局固定取最低 slot。runtime 不提供“朋友、敌人、发送者、接收者类别”等语义，只提供已有 sampled candidate slots。

正式短面板使用 `15401～15406`。6/6 seed 均通过：slot 选择精确、实际 direct-message receiver 精确、当 Subject Graph 选择非 0 slot 时能覆盖旧 fixed-first target、候选 identity 置换后 slot 选择不变、target projection 结构可遗传并发生有界突变、物理成本可重建。candidate discovery、partner sample count、carrier projection、Subject VM input ports、ST-0 均未修改。

因此 C7 资格化**receiver target selection 的主体所有权前置条件**。它不证明通信行为已经在生态中被自然选择。C5R + C6b + C7 现在只允许进入下一步 C8 的预注册：移除 study-assigned sender/receiver roles，在普通 birth/death 周转中观察 SIGNAL emission、carrier 内容和 target projection 是否能由遗传变异与环境后果共同筛选出来；禁止加入 communication reward、语言标签或单资源救援。
