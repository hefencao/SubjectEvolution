# P3 temporal-contingency environment 前置资格

Reactive 与 delayed 条件拥有相同左右对称 geometry、相同四资源总量、相同 hazard 总量、相同 terrain 和移动距离。Delayed 决策 observation 对两种 latent cue 完全相同；reactive 决策重新显示 cue。

Reactive 五臂均 `288/288` 正确；delayed intact 为 `288/288`，shuffled 为 `88/288`，zero/cut/no-thought 各 `54/288`。Delayed-minus-reactive 的 intact-minus-shuffled 交互为 `0.6944444444`。环境 consequence 与注册 choice 精确对应，不使用 scalar reward、单资源反馈或谱系反馈。

该结果只资格化短程受控任务环境。双 cue XOR generator 已实现且单 cue marginal 不含答案，但尚未运行 policy panel；480/1920-tick 生态集成与 source health 仍未资格。
