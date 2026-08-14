# SG-16：季节性繁殖机会 selection-leverage 资格

## 问题

SG-15 已证明 fixed reproduction value 的 feedback write 能发生，但普通 REPRODUCE 一旦具备 `fertility>=0.5` 后资格窗口长期保持，seed 26001 中 `86/86` 与 `83/83` 次 REPRODUCE attempt 全部成功，accepted-birth leverage 只有 `1.0361×`。因此不能直接把 joint value-selection negative 解释为 value-system 或 feedback learner 失败。

SG-16 只资格一个更上游的生态前置：**如果繁殖资格是短暂、会真正错过的普通生理机会，REPRODUCE preference 是否能显著改变 accepted offspring / lifecycle result。**

## Fixture

- shared runtime/config/checkpoint semantics 不变；只新增 study fixture。
- 每 4 tick 一个 1-tick reproduction season：season tick 把当前存活主体 fertility 设为 `0.5`，其余 tick 设为 `0.0`；schedule 只读 tick，不读 outcome/population/value。
- resource0 仍按固定全局 energy budget `5.6/tick` 提供；resource1/2/3 为 0，因此 fertility eligibility 只来自季节窗口。
- 普通 policy mask / REPRODUCE resolver / birth allocator / birth commit 全部不改。
- controlled-value middleware **只**把 reproduction Objective-Fact readout 暂置为正；acquisition readout gate 固定为 0，避免 HARVEST learning 与 REPRODUCE 竞争同一 categorical probability mass而污染“机会是否有杠杆”的诊断。
- write-cut arm 使用完全相同的环境与 readout，但每 tick 清 acquired lifetime deltas。
- middleware 永远不是最终 value authority；SG-16 不做 neutral-founder de-novo value selection。

## Development

第一版 seed `27001` 曾把 acquisition + reproduction 两个 controlled readout 同时设正，HARVEST learned bias 约 `+1.97`、REPRODUCE learned bias 约 `-0.019`，births=`26 vs 73`。这是**诊断变量混淆**，不用于机会 leverage 科学结论，也没有据此调 period/阈值。

随后冻结 reproduction-only diagnostic，使用新 development seeds：

- `27011`：birth / season-REPRODUCE leverage=`1.7895×`，reproduction learned bias=`+0.1096`，cut=`0`；
- `27012`：leverage=`1.5075×`，reproduction learned bias=`+0.1294`，cut=`0`。

在这两个结果后冻结 formal target，不再改变 season period/duration、learning rate、readout gate、reproduction threshold/cost、horizon 或资格门。

## Formal

正式 seeds：`27101..27108`，development seed 不复用。每个 source 两臂可以独立运行/持久化，再严格按 target 汇总。

预注册 source gate：

- resource budget 每 tick exact；
- off-season REPRODUCE attempt=`0`；
- intact reproduction learned bias `>0`；write-cut `=0`；
- accepted births intact/cut `>=1.25×`；
- season REPRODUCE attempts intact/cut `>=1.25×`；
- 需要 `7/8` source。

结果：`8/8` source 通过；birth / season-REPRODUCE leverage=`1.3472～2.3286×`，intact reproduction learned bias=`0.1196～0.1665`，write-cut 全为 `0`。

正式状态：`QUALIFIED-SEASONAL-REPRODUCTION-OPPORTUNITY-SELECTION-LEVERAGE`。

## 解释边界

资格化的是：**SG-15 的 reproduction 轴可以在不改变 feedback/plasticity 学习规则的情况下，通过 outcome-blind、time-limited ordinary fertility opportunity 获得真实 accepted-offspring selection leverage。**

不资格：

- de-novo reproduction value；
- joint acquisition+reproduction value system；
- context-general value；
- designer scalar reward；
- G4 reversal / exposure / temporal-credit 修复。

下一门应在同一已资格化 reproduction opportunity 上，重新构造 multi-context acquisition + reproduction value-system formation；controlled middleware继续只作健康诊断。
