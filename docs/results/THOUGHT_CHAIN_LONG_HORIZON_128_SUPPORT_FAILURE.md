# 1920-tick 思维链主面板：128-founder 支持规模失败边界

本地 60 分片正式面板使用的生态 source 初始人口为 `128`，`max_entities=2048`；短程任务模板中的 `world.initial_entities=32` 在合并 source 时被生态配置覆盖，不参与正式生态初始化。任务运行时固定为 16 个 reservoir slot，这也不是生态总人口。

正式 assessment 的 Study SHA 为 `4dc3efe38420db85b8a61010feb12df9f2de840408d015d074e7f28b3904e5e2`，Assessment SHA 为 `e7bffb1cc87647278a4ed93d4cf88985ce10171cda88e0ba8244c409f1a46ae2`。四个 480-tick block 的 task-demand mechanism、reactive/delayed causal-validity、thought cost、环境匹配与注册 integrity consequence 均通过；唯一失败门是十臂共同 founder-reservoir support：冻结门槛为 `8`，实际最低为 `6`。

共同 support 随时间由 block 1 的最低 `15`、block 2 的 `9`，下降到 block 3/4 的 `6`。因此历史 128-founder 结果保持 `long-horizon-ordered-thought-chain-effectiveness-not-qualified`。不得把 support floor 从 8 事后降到 6，也不得因为其余机制门通过而把旧结果重新分类为通过。

下一步只改变支持底物尺度：生态 founder `128→256`，固定 16 个 reservoir 的宽度 `8→16`。六 seed、world geometry、max population、四资源环境、任务时点、hazard、thought cost 与 support floor 全部保持不变。该 paired scale repair 即使通过，也只资格化 256-founder 支持底物，并要求新 seed 独立复制后才能考虑长程有效性结论。
