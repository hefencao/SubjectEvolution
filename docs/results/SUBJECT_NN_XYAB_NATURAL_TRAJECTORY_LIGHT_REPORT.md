# Subject NN：X/Y→A→B 中性轨迹轻量报告

状态：**recording-only 已完成；仅接受粗粒度 target-address exposure，不构成主体语义能力资格。**

## 1. 摘要

本报告概括当前 Subject Graph 神经网络、`SUBJECT-NN-XYAB-NATURAL-TRAJECTORY`
实验及其评估结果。实验没有向主体注入 `X/Y/A/B`、Goal、正确 target、energy value、reward、
priority、selector、planner、solver 或 generic operator；observer 也不向运行时回流。

正式 v0.240 panel 在 16 个独立 role-neutral source 中观察到 19 条 folded
different-target transition（5/16 seeds），其中 3 条带有 negative-residual observer
字段。按已冻结的最低判定，这足以记录有限底物中的粗粒度 `X/Y→A→B` 类 target-address
exposure。它不是完整或语义化的 `X/Y→A→B`，也不是 failure recovery、relation inference、
Goal、comparison、solver、value、selection 或深链压缩能力。

## 2. 当前神经网络

当前生产主体是一个统一的、内部带工程分区的 Subject Graph / SubjectVM；本实验使用固定容量、
固定拓扑的默认路径，拓扑演化 substrate 未作为本能力实验启用。各分区共享 node/edge、activation、
retained state、ThoughtEvent、feedback 与 lifetime learned-delta 机制，不为 Goal、记忆、关系或
policy 创建第二套认知网络。

- **输入与状态**：objective/body-state 输入、保留的 graph state、strict-prior ThoughtEvent
  recall、普通 world feedback，以及可选的 bounded entity/relation structural view 汇入同一
  graph accumulator。Objective-Fact 仍是中性测量，不是 scalar reward。
- **有序认知**：R1 每次 activation 最多发出一条 row-aligned cognition operation；checked
  `cognition_ordinal` 保存 graph causal emission order。固定 cognition budget、world boundary
  与普通计算成本负责截断；没有 priority scalar、semantic stop 或 Goal completion。
- **实体/关系工作集**：R2 使用有界 working set；slot 0 为主体自身，其余 slot 可保存当前观察或
  provenance-resolved identity-only reference。同一 world tick 使用 immutable view。稳定
  entity/subject/event ID 只存在于 structural sidecar，不进入 neural float；relation endpoint
  必须来自 exactly-one 的显式 provenance，缺失、歧义、stale、dead、remap 或 row drift
  fail-closed。
- **候选与残差接线**：现有 ObjectiveItem/candidate/residual 扩展只暴露中性 presence、feasible、
  signed residual、age、target address、bounded arguments 与 feedback context。v0.241 的显式
  relation provenance 沿 `candidate → residual → ActionIntent → ObjectiveSnapshot →
  ObjectiveEvent` 传递，但仍是 structural carrier，不是 relation inference、比较器或 solver。
  通用 R4 上限为 `K≤4`，本 panel 使用 `K=2`。
- **输出与学习边界**：Thought token 与 Action potentials 仍由同一个图读出；最终 feasibility
  mask、sampling、intent execution、arbitration 与 settlement 由普通 action/world owner 掌握。
  普通 feedback 可通过既有 eligibility/plasticity 更新 graph lifetime delta，但当前没有通用
  candidate ranking、value/Q、Goal/residual owner、generic request/contest/transfer operator，
  也没有生产级多步轨迹压缩资格。

已有 R3/E2/E3/E4/E5/R5、SHARE/pre-mask、ObjectiveItem、ordered lifecycle 与旧 panel 等窄能力
保留为 default-off fallback/control/对照，不被本实验改写为主体 shortcut。

## 3. 实验设计

实验 ID 为 `SUBJECT-NN-XYAB-NATURAL-TRAJECTORY`，schema 为
`se-subject-vm-xyab-natural-trajectory-panel-v1`，设计类型为 role-neutral、recording-only。

| 项目 | 冻结设置 |
|---|---|
| source / horizon | seeds `92101..92116`；每个 source `512 ticks` |
| world | 初始实体 `24`，最大实体 `64`，CPU backend，role-neutral seeded Bernoulli graph |
| shared substrate | ObjectiveItem capacity `4`；reference ports `(6,7,19,21)`；R4 `K=2` |
| memory / lifecycle | ThoughtEvent capacity `64`、retention `48`；保留 birth/death、eviction、parent-drop 等状态 |
| candidate scope | 保留全部 non-zero-target ordinary/non-ordinary candidates，不按命中率筛选 |
| identity joins | proposer：`policy_intent_id/intent_id →` 同 tick `ObjectiveEvent.entity_id`；residual：exact `(row, action_id, target_entity_id, cognition_ordinal)` |
| relation observation | 只读取 live working-set 的显式 event/source/target sidecar；不从 row、slot 共现或 subject id 猜身份 |

对每个 candidate 记录 target episode、exact residual、ordinary feedback、显式 relation provenance、
source tick 的 birth/death 与 residual-stage presence，以及 empty/silent/stale/dead/eviction/
parent-drop/unjoinable/ambiguous 状态。更晚 tick 的不同非零 target 只记为 `target_transition`；
只有同一显式 relation event/source/target sidecar 连接两端时才另记 `relation_bridge_observed`。
这些字段用于事后评估，不成为 generation、policy、settlement 或主体输入的目标。

## 4. 评估结果

### 4.1 正式 v0.240 bundle

| 观测量 | 合计 |
|---|---:|
| identity-bound targeted candidate | 18,725 |
| unjoinable targeted candidate | 6 |
| folded different-target transition | 19（5/16 seeds） |
| 带 negative-residual observer 字段的 transition | 3（1/16 seeds） |
| ordinary failure → different target | 0 |
| residual joined / unavailable | 17,297 / 1,428 |
| unavailable 中 lifecycle-marked absent / unknown absence | 1,428 / 0 |
| exact-key missing / target mismatch / key ambiguity | 0 / 0 / 0 |
| relation-bound candidate | 2,626 |
| relation bridge transition | 0 |
| relation context unavailable | 15,675 |
| invalid relation record | 0 |

生命周期可识别性是本 panel 的明确边界：19 条 transition 中 17 条至少一端的
`target_present_after_step` 不可用，仅 2 条两端都可见。因此这里的 transition 只能解释为
稳定 provenance 下的 **target-address variation**，不能解释为两个仍存活 target 之间已经
完成的 live target switch 或 A→B 语义链。

16/16 reports 均完成 512 ticks，seed/tick/合同与 report checksum 独立复核通过；独立 analyzer
重算一致。正式 aggregate SHA-256：
`8f0ddbe616d2e357c1b9bf4b741f72f393ab3de10d5cd79b85710b44b28abd7b`。

### 4.2 v0.241 carrier compatibility/replay

显式 relation carrier 接入后，按相同冻结合同独立 replay 得到：18,725 identity-bound targeted
candidate、6 unjoinable、23 folded different-target transition（5/16 seeds）、3 条带
negative-residual observer 字段、ordinary failure→different target 为 0、residual joined/
unavailable 为 17,297/1,428、relation-bound candidate 为 2,487、relation bridge 为 0、
invalid relation 为 0。proposer/residual identity ambiguity 为 0。

replay aggregate SHA-256：
`fcdd76c948c54e6b3240957783dfabd62d95932de0232d4695db7ab3a09c6b27`。replay 与正式 bundle
分开保存，不覆盖正式结果；它只复核 carrier 兼容性，并再次支持粗粒度 exposure。

replay 的生命周期字段同样要求保守解释：23 条 transition 中 21 条至少一端
`target_present_after_step` 不可用，仅 2 条两端都可见；因此 replay 不提升 target-address
variation 的语义强度。

## 5. 结论与边界

1. 有限随机底物确实出现了非零 target-address variation，因此按本轮最低条件可报告粗粒度
   `X/Y→A→B` 类现象。
2. `ordinary failure → different target = 0` 不是主体 negative；本 panel 不是 failure-conditioned
   recovery 实验。`relation bridge = 0` 也不是 relation 能力 negative，只表示没有观察到由显式
   relation sidecar 连接的 transition。
3. residual 符号不是 value，`cognition_ordinal`/emission order 只是因果顺序，不是 priority。
   本结果不支持 Goal 持续、候选比较、求解、价值、选择、规划、泛化或深链压缩结论。
4. 后续若继续推进，应只审查可复用的 relation consumer、Goal/residual 并存与 ordinary-feedback
   owner；不为提高 transition 命中率增加 X/Y/A/B 专用网络、selector、priority scalar、
   semantic stop 或 generic operator。现有窄实现继续作为 fallback/control/对照。

权威实验治理：`docs/迭代/v0.240_实体X_Y_A_B中性轨迹实验治理.md`；完整 observer 结果：
`docs/results/SUBJECT_NN_XYAB_NATURAL_TRAJECTORY_OBSERVER.md`。
