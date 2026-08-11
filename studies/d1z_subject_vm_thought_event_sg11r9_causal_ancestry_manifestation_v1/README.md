# SG-11R9 因果 ThoughtEvent 祖先显化

SG-11R9 重新打开此前在 R8 后暂停的 SG-11，但不复用旧 synthetic scorer/null 任务。CAT-A0～A9 已把普通 runtime 的 Action effect、延迟 interaction consequence、next-tick reception 与 non-oracle historical binding 收口；本研究把这条归因链重新接回 ThoughtEvent 本身。

ordinary runtime 在同一 tick 对 canonical Action objective event 与 emitted ThoughtEvent 使用同一个 immutable event ID。因此 A7 已绑定的 `source_action_event_id` 可以无 token/value oracle 地定位该 Action 的 ThoughtEvent，再只沿 retained `parent_event_id` DAG 向历史思维链上层解析。

本研究不是再次询问“ThoughtEvent 能影响多少 graph 层”。正式路径要求 ThoughtEvent 内容先经普通 recall/Subject Graph 改变真实 categorical policy Action，再由 OA1 改变 custody world state，下一 tick 经普通 OI1 产生 delayed consequence，再经 A9/A6/A7 回到 causal Action，最后才解析 ThoughtEvent ancestry。

冻结 hidden delay 为 `4/6/8`，每个 delay 配对 root cue `-1/+1`，比较四臂：

- `intact-chain`：identity recall；
- `mid-chain-cut`：只在冻结中点 tick 关闭一次 recall ingress，随后恢复；
- `zero-content-equal-cost`：保留 ThoughtEvent/DAG/recall 成本但 recall 内容置零；
- `no-thought-no-cost`：完全关闭 ThoughtEvent。

预注册前 development `12345/12346`（tick offsets `9911345/9911346`）均通过全部 7 个机制门。intact 中 `cue=-1 → SIGNAL/exposed`、`cue=+1 → REST/contained`；hidden=4 在 consequence reception 时仍可解析到 root（depth 5），hidden=6/8 受冻结 `retention=8` 与两 tick delayed interaction/reception 约束，只能解析到 depth 6，下一 parent 已过期。mid-cut 精确截断 cut tick 之前 ancestry，并使 cue-paired final Action 差异坍缩；zero-content 保留结构却消除 cue→Action 内容因果；no-thought 仍保留普通 Action/effect/A7 binding，但 ThoughtEvent ancestry fail-closed。

通过只资格化：**延迟普通 consequence 已真正绑定到 thought-mediated Action，且归因在 consequence 到达时只能沿仍保留的真实 ThoughtEvent parent DAG 上溯到冻结生命周期允许的层位。** 不资格化 ancestor credit 已传播、learned weight 改变、credit sign/magnitude、reward、graph modulation/live-write 或 chronic selection。
