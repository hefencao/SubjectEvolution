# SubjectEvolution 当前项目状态
版本：**0.243.0**
当前状态的机器入口是 `state/governance_manifest.json` 及 capability / experiment / hypothesis / decision / evidence 五个 registry；本页只保留当前能力边界、活动任务与下一合法动作。冻结数字与历史叙事只查 `docs/results/`，长期规则只查 manifest 指向的 `docs/alignment/` owner。
## 1. 当前活动任务
- active experiment：`PRED-OA0`。
- machine status：`COMPLETE_DEVELOPMENT_SUPPORTED_BOUNDED`（用户明确恢复的 Goal 后继已完成 bounded objective-settlement assessor panel；不等于自然 Goal/实体求解能力）。
- **stage-b 已关闭**：canonical target（sha256 `2dcd2901…`）下 formal 面板 G6 于 fresh seeds `77201..77204` **4/4 全门支持**，runner 与独立 raw-only assessor 一致：
  - 深链 fixture：G1 学习发生；G2 probe ordinal 1 < 基线；G3 reversal 切换可行候选执行；G4 置换保持；G5-credit 方向成立；
  - G5M recall fixture：intact/credit-cut 48/48 完成，memory-cut 0/48——完成严格依赖 arena 内证据。
  - 边界：单主体 founder fixture 的 ordinals/completion 二维压缩测量；无 general solver/planning/value/topology 声明。
- Git work type：`[EVOLVE-SUBJECT]`。
- `PRED-OA0` 已完成 `COMPLETE_DEVELOPMENT_SUPPORTED_BOUNDED`：canonical target `77b2404875e753999f37704a7437b478dd34ff0bf926d973b7b5e3cfe494915f` 下 fresh `74501..74508` 与 independent raw-only assessor 均 8/8 全门通过；objective 最大 MAE `2.7823448181196753e-05`、最小 route margin `0.7999721765518188`、shuffled 最小 MAE `2.7998536109924315`、settlement-cut MAE `0.8` 且 learned delta exact zero。该结果只支持 later Objective-Fact settlement→identity-bound process-credit transport，不声称 autonomous assessor、Goal/usefulness、自然实体求解、teacher/value/Q/planner/topology；详见 `docs/results/PRED_OA0_OBJECTIVE_ASSESSOR_DEVELOPMENT.md` 与完成态收口 `docs/迭代/v0.200_PRED_OA0_客观预测证据过程评价_完成态.md`。
- 当前治理从 v0.233 `SUBJECT-NN-OBJECTIVE-ITEM-PROGRESSION` 开始，并在 v0.235 完成普通候选推进接缝：在既有 R2 working-set owner 内，default-off、bounded、neutral 的 ObjectiveItem 地址面使持久事实/残差与多个 graph-emitted candidate 按 emission order 共存；configured exact item reference 现在可经 live target sidecar 进入 ordinary candidate，并把 exact item identity 保留为下一 item 的 parent provenance。v0.236 切换到 `SUBJECT-NN-WORLD-INTENT` source-first 治理：发现并修复 world-feedback fallback 遗漏 parent sidecar 的通用接缝；普通 world operator 仍未准入，必须先审查已有 resolver/settlement/ObjectiveEvent owner。v0.237 在既有 ObjectiveItem owner 上完成 default-off、schema-gated 的 neutral world-feedback context：settlement 的 exact event/tick/success 只写回已有 parent sidecar，新增 schema 才暴露 per-item present/success/age，旧 schema、SHARE 与所有窄 control 保持原宽度/行为。当前 recording-only runner 又补齐 observer-side 的 intent/candidate/parent/target/argument/ordinal provenance join，只改善证据链，不改变主体路径。新增独立 ObjectiveItem-enabled recording-only 面板后，16 个 paired role-neutral source 中 13 个自然出现 candidate parent provenance（889 条）与 13 个出现 residual parent provenance（754 条）；其余 source 的空/静默/冲突/drop 记录保留，未被重写为失败。面板只证明已有通用 owner 的结构暴露，不证明 Goal、comparison、solver 或自然 `X/Y→A→B`。面板运行还修复了无 target candidate 将 dense 空槽解析成非零 subject 的通用身份原子性缺口。它不加入 Goal 标签、比较/winner、priority、semantic stop、第二 memory、solver 或 world shortcut；旧的 one-latest result、R3/E2/E3/E4/E5/R5、v0.224 与 recording-only 路径保留为 fallback/control。v0.235 focused owner/lifecycle/runtime 回归、治理检查与 core bounded FULL（262 files、58/58 batches）已通过；v0.236 反馈 ancestry/observer 回归、ObjectiveItem 面板回归与 core bounded FULL（263 files、58/58 batches）已通过；v0.237 的新 owner focused 回归、治理检查与 shared-runtime bounded FULL（263 files、58/58 batches）已通过；`se-validate --baseline-ref main` 仍可能受分支历史既有 commit-cohesion 违规影响；v0.226/v0.232/新 ObjectiveItem 面板均不构成 `X/Y→A→B` 资格。
- v0.238 的后续 observer 对固定 ObjectiveItem 面板做 stable-proposer target-switch 诊断：使用唯一 `intent_id → ObjectiveEvent.entity_id` join，拒绝 dense row/owner row 回退。width-74 control 的 16×256 source 保留 1172 条 identity-bound ordinary targeted candidate、79 条失败与 1 条不可 join；接入 v0.237 `present/success/age` 的 width-86 paired treatment 保留 786 条 identity-bound candidate、84 条失败且无不可 join；两组都没有同一稳定 proposer 在失败后切换到另一个非零 target，也没有后续成功切换。该零结果仅是 exposure/owner/identifiability 观察，不是自然能力 negative 或资格门；不按计数调 graph/capacity/ports，不新增 A/B operator。详见 `docs/迭代/v0.238_实体WorldIntent中性换目标轨迹观察治理.md`、`docs/results/SUBJECT_NN_WORLD_INTENT_TARGET_SWITCH_OBSERVER.md` 与 `docs/results/SUBJECT_NN_WORLD_INTENT_FEEDBACK_TARGET_SWITCH_OBSERVER.md`。既有窄实现继续作为 fallback/control/对照。
- v0.239 开始更宽的 neutral candidate trajectory observer：不再只筛 `ordinary_route=true` 的失败后换目标，而是保留 ordinary/non-ordinary graph candidate，用显式 `policy_intent_id`/`intent_id → ObjectiveEvent.entity_id` 做唯一 proposer join，并按唯一 `(row, action, target, cognition_ordinal)` 匹配 residual；缺失/歧义仍 fail-closed。对两组各 16×256 frozen reports 的独立分析得到 17,431 条 identity-bound targeted candidate、6 条无法 join、16 条折叠后的不同-target transition（4 个 source），但 `negative residual → different target=0`、`ordinary failure → different target=0`，另有 1,885 条 residual sidecar unavailable。v2 analyzer 将这 1,885 条全部归为 source tick 无 residual sidecar，exact key 缺失/target mismatch/exact key 歧义均为 0；该原因仍不反推 birth/death，后续只审查 producer/lifecycle recording seam。该结果只证明有限 substrate 有少量中性 target 地址变化迹象，不能证明 X/Y→A→B、Goal、comparison、solver 或 failure-conditioned recovery；不按计数调参，不向主体回流，既有窄实现与 width-74 control 保留。治理源与结果见 `docs/迭代/v0.239_实体WorldIntent中性candidate轨迹观察治理.md` 与 `docs/results/SUBJECT_NN_WORLD_INTENT_CANDIDATE_TRAJECTORY_OBSERVER.md`。
- v0.240 已完成 `SUBJECT-NN-XYAB-NATURAL-TRAJECTORY` recording-only panel：独立 seeds `92101..92116`、每个 source 512 ticks，保留 ordinary/non-ordinary candidate、显式 relation event/source/target provenance、exact residual/ordinary feedback 与 birth/death lifecycle context。16/16 report checksum、seed/tick/合同独立复核通过，aggregate analyzer 重算一致。结果为 18,725 条 identity-bound targeted candidate、6 条 unjoinable、19 条 folded different-target transition（5/16 seeds），其中 3 条带 negative residual observer 字段；ordinary failure→different target 为 0；residual joined 17,297，lifecycle-marked absent 1,428，unknown absence/key mismatch/target mismatch/key ambiguity 均为 0；relation-bound candidate 2,626、relation bridge 0、relation context unavailable 15,675、invalid relation 0。生命周期可识别性仍是边界：19 条 transition 中 17 条至少一端 `target_present_after_step` 不可用，仅 2 条两端均可见，因此这里只记录 target-address variation，不称 live target switch。按当前治理口径，这已满足“出现粗粒度 target-address transition”这一最低 `X/Y→A→B` 观察条件；它不是完整语义链，也不构成 Goal、failure recovery、comparison、solver、value、selection 或深链压缩资格。不向 SubjectVM/world/generation/policy/settlement 回流，不按计数调 graph、capacity、ports、horizon、policy 或 learning。`cognition_ordinal`/emission order 只作因果顺序，不是 priority scalar。已有 R3/E2/E3/E4/E5/R5、SHARE/pre-mask、ObjectiveItem、provenance、ordered lifecycle 与旧 panels 保留为 fallback/control/对照。结果 owner：`docs/results/SUBJECT_NN_XYAB_NATURAL_TRAJECTORY_OBSERVER.md`。
- v0.241 开始治理 panel 暴露的下一层共享 carrier：显式 relation slot/event/source/target/subject provenance 现在沿 `candidate → residual → ActionIntent → ObjectiveSnapshot → ObjectiveEvent` 保持，仍只是 structural sidecar，不进入 neural float、selector、value、Goal 或 operator。新 route 对 self/partial/stale/dead/remapped identity fail-closed；旧事件仅带半配对 target provenance 时按历史语义视为 unavailable，不因新合同抛错。T1 integrity pin 已按 observer-only arena schema 扩展刷新。该工程 epoch 接受粗粒度 target-address exposure 作为最低观察现象，但不声称完整/语义 `X/Y→A→B`、relation inference、candidate comparison、Goal/residual persistence 或深链压缩；replay 的 23 条 transition 中 21 条至少一端 `target_present_after_step` 不可用，仅 2 条两端均可见，仍只作 address variation；既有窄实现继续作为 default-off fallback/control/对照。carrier 后按原 v0.240 合同完成 compatibility/replay 复核：16 seeds×512 ticks，18,725 条 identity-bound targeted candidate、6 条 unjoinable、23 条 folded different-target transition（5/16 seeds），其中 3 条带 negative residual observer 字段；ordinary failure→different target=0，residual joined=17,297，lifecycle-marked absent=1,428，relation-bound candidate=2,487，relation bridge=0，invalid relation=0。正式冻结 bundle 不被覆盖，replay 仅再次支持粗粒度 exposure。轻量报告见 `docs/results/SUBJECT_NN_XYAB_NATURAL_TRAJECTORY_LIGHT_REPORT.md`。
- v0.242 source-first 审查发现新的通用 carrier 缺口：ObjectiveItem owner 目前只从 graph-emitted Action candidate 写入 item；有认知内容但无 Action 的 ordered operation 虽有 ordinal/trace，却没有 owner-issued 持久地址，无法让 Goal-like state、residual 与 entity/relation evidence 在同一 bounded working set 中并存。按 `docs/迭代/v0.242_实体中性认知条目持久化治理.md` 先搁置新的自然 X/Y 报告，准入复用既有 ObjectiveItem owner 的 default-off neutral cognition-item persistence；无 Action 只保留 `Action=-1`、padding、neutral residual=0 与结构 provenance，不新增 Goal/selector/priority/stop/operator/第二 memory，不改变 ordinary policy/world。focused owner/lifecycle/legacy-equivalence 与 bounded FULL 通过前不得恢复实验。
- v0.243 完成 v0.242 P0 carrier 治理：复用既有 ObjectiveItem owner，使每个 emitted ordered cognition operation 最多获得一个 owner-issued item；无 Action operation 使用 `Action=-1`、padding、neutral residual=0，identity/parent/ordinal/emission order/target/provenance 仍为 structural sidecar。candidate 与 no-Action item 在同一 owner 写入中保持 emission order，same-tick view immutable，下一 activation 才可见；stale/dead/remap/expiry/row-drift/eviction/ambiguous 引用继续 fail-closed。focused mechanism/lifecycle/legacy-equivalence 回归与治理检查已通过；该实现只关闭 carrier/owner 子问题，不提升 Goal、comparison、solver、value、failure recovery 或深链压缩资格，新的自然 X/Y 实验与报告继续搁置。
R0 已冻结的生产观察锚点不变；它用于暴露能力边界，不是要求网络预先生成的固定步骤：
```text
persistent reproduction Goal(X,Y)
-> X.energy feasibility residual（Goal 不删除）
-> recall/address A 与 A—B evidence
-> parameterized candidate(target=A) predicted insufficient
-> recall/address candidate(target=B) predicted viable
-> ordinary Action/world feedback
-> repeated learning compresses deep chain into a shallower mapping
```
这些名称是 observer 可读描述；Subject Graph 不接收 correct A/B、Goal/satisfied、correct query/Action 或 fixed energy value。
## 2. R1 / R2 已关闭的能力切片

`SUBJECT-NN-R1` 已实现 default-off ordered cognition operation carrier 与匹配 scheduler：

- 每次 activation 最多产生一条 row-aligned operation；successive graph emission 的实际因果顺序由 checked `cognition_ordinal` 保存；
- carrier 没有 `requested`、priority、stop、Goal、value 或 completion 字段；不增加 `priority_token_ports`、adapter `argmax` 或 winner；
- Shared Recall 只在 consumer boundary 把 emitted operation 适配到既有 request ABI；首个 consumer 仍只有 Shared Recall；
- 每个 active entity 固定执行完整 `max_microsteps`，operation silence 不做 row-gating，也不表示 Goal 完成；
- trace 正常记录 `cognition_budget_exhausted` / world-boundary yield 与 `stopped_no_request=false`；新 schema 不复用 legacy `requested_rows_by_step` 解释；
- ordered/legacy config schema 隔离，legacy carry 只接受 legacy request emission；QE0/QC0/MS0/MR0/IT0 行为保持原路径；
- ordinal 原值在 `uint8` 物化前检查，拒绝整数回绕。
组件结论与逐步例子见 `docs/results/SUBJECT_NN_R1_ORDERED_COGNITION_OPERATION_COMPONENT.md`。
`SUBJECT-NN-R2` 进一步实现 default-off bounded entity/relation working set 与 neutral ingress：

- current partner stable identity 与 energy 按最终 perception mask 在 CPU/GPU 一致产生；masked slot 的 identity/fact 同时归零；
- slot 0 固定 self；其它 slot 可保存 current observation 或 provenance-resolved identity-only reference，二者通过 `observed-current` / `objective-fact-present` 明确区分；
- stable entity/subject/event identity 只在 uint64 sidecar/lifecycle/provenance 中存在，graph float input 只有 mask、normalized energy、staleness 与 relation endpoint one-hot；
- explicit ordinary provenance 可写 A—B relation，即使 B 不是 current partner；identity-only B 不伪造 B.energy；
- graph operation 只在 exactly-one positive structural port 时解析 entity/relation，多激活 fail closed，不做 adapter ranking/`argmax`；
- initial activation 与同 world tick 的所有 ordered microstep 复用同一个 immutable view，先后仍只由 graph emission / `cognition_ordinal` 给出；
- bounded capacity/retention/eviction、death/remap、birth/compaction、checkpoint/restore/clone 与 dynamic input width 已接入；legacy 16D input 与 ThoughtEvent address key 保持不变。
组件结论与 A—B identity-only 示例见 `docs/results/SUBJECT_NN_R2_ENTITY_RELATION_WORKING_SET_COMPONENT.md`。

## 3. 仍然开放的真实神经能力缺口

R1/R2 不会让 X/Y→A→B 自动成立。当前仍缺：

1. selected ThoughtEvent 的 bounded identity provenance 已可通过 exact `(row,event_id)` lookup 自动写入 working set（v0.225，默认关闭）；v0.227 又让显式 objective source/target/event 及 endpoint-subject relation sidecar 通过同一 exact lookup 消费到 working set；relation endpoint 仍只能由 explicit provenance 提供，不能从 tags 共现推断，R2 view 在本 world tick 内 immutable；
2. operation 还没有通用 consumer route，只能在 Shared Recall seam 使用；entity/reference 与显式 relation provenance 已可在 candidate-compatible ordinary Action seam 作为 stable target transport，但尚无通用 request/contest/transfer operator；
3. policy feasibility mask 在 sample 前仍拥有最终 Action 权；default-off pre-mask route 可以把普通 supply/demand residual 暴露给下一 activation，但不维持 Goal、不绕过 mask，也不把 residual 变成 utility；
4. R3 candidate projection 与 parameterized SHARE/resource exchange 仍是窄的 feasibility/control 评估面；production 最小 transport 已保留 target/argument，但尚无通用 candidate comparison、operator 语义或 solver；
5. legacy Shared Recall 一次仍只返回一个 selected event；v0.230 新增 default-off bounded multi-evidence token block，可在一次 activation 送入最多 K 个 distinct event，但跨 cognition chain 的 visited/excluded update、fact-addressed K 选择与证据共同约束下一 operation 仍开放；
6. persistent Goal、candidate residual 与 entity/relation evidence 尚无通用 multi-item 并存合同；v0.229 仅在 opt-in R2 扩展中保留每个 entity slot 一个 neutral result fact，不提供 Goal 语义、比较或优先级；v0.243 已关闭“有认知内容但无 Action candidate 的 operation 没有 owner-issued item 地址”的 carrier/owner 缺口，但尚未形成 Goal、comparison、solver 或自然实体求解能力资格；
7. 配置允许的 `node_state_width > 1` 执行仍只使用 coordinate 0；
8. production runtime 尚无完整 multi-operation trajectory → shallow mapping 的可验证学习闭环；有限随机 substrate 已出现稀疏的粗粒度 target-address variation（可记录为最低 `X/Y→A→B` 现象），但尚无 failure-conditioned recovery、完整语义链或可资格化的 X/Y→A→B 能力；这只是 recording-only 边界，不授权按命中率增加 selector/operator。v0.231.0 已让 pre-mask candidate residual 在 ordered activation 边界逐步 staging，并把中间 candidate 以 observer trace 保留；v0.232 panel 在 `capacity=64/retention=48` 下完整运行，`capacity=12` 的 fail-closed 已被区分为 panel preflight；v0.232.0 又让 strict ordered row 的 parent expiry 进行 descendant-first cascade，并以 `validate_internal()` 检查 active parent 与 child-reference 一致性，final-only T1–T8 fallback/control 字节语义保持不变。该生命周期修复仍不提供 relation inference、candidate comparison、Goal/residual semantics 或自然多步链。

R1 关闭 carrier/order 子项，R2 关闭 current partner fact 与 bounded neutral entity/relation reference 子项；其余 A exposure、B candidate/residual owner、C value/relevance、D learning/selection 与完整链 E identifiability 仍开放。

### 3.1 X/Y→A→B 当前可执行位置

以 R0 验收锚点为坐标，逐段给出今天真正可执行的位置（防止从组件数量误推系统能力）：

| 链路步骤 | 当前位置 | 关闭切片 |
|---|---|---|
| persistent Goal 与 `X.energy insufficient` residual 并存 | **已通（fixture 级）**：R3 candidate ABI + pre-mask residual 回流；stage-b 面板中 REPRODUCE 残差与 Goal 并存 | R3 |
| recall/address A 与 A—B evidence 进入 working set | **部分**：v0.225 已关闭 selected-event exact identity/provenance ingestion 与 stale-tag 生命周期面；relation 仍需 explicit provenance，且本 fixture 求解路线消费 residual facts 而非 recalled evidence（G5-memory 未证明的根因） | R4 |
| `candidate(target=A)` prediction → insufficient residual | **已通（fixture 级）**：E2 route 图产候选 + R3 评估，A 不足残差回流下一 activation；0.222.0 起 candidate ABI 保留稳定 target sidecar 与实际 `cognition_ordinal` | R3/E2 |
| 排除 A 后 address B、viable candidate 进 policy | **已通（fixture 级）**：失败残差经 staged ingress 释放 B；训练后首 activation 直发 B（G2） | E2/R3 |
| ordinary world feedback 更新 prediction/relation/credit | **transport 与 exact parent-context 接缝已通（sim-level，default-off）**：candidate-compatible intent 进入普通 resolver，stable target 在 immutable snapshot 解析，ObjectiveEvent 保留 target/argument provenance；v0.236 修复 fallback residual 遗漏 ObjectiveItem parent sidecar，v0.237 又把 settlement event/tick/success 按 exact parent 写回既有 ObjectiveItem，并由新 schema 暴露 per-item present/success/age。ObjectiveItem-enabled recording-only 面板已观察到部分 source 的自然 parent continuation。default-off pre-mask residual 与 signed energy/raw SHARE control 可进入同一普通 settlement，但通用 request/contest operator 与自然 E6 消费仍开放 | E3/E4/E5/WORLD-INTENT |
| 重复训练后深链压缩为浅映射 | **开发支持（fixture 级）**：[2×5]→[1×7]，held-out probe ordinal 1；G3 reversal 恢复未证明 | R5-b |
整体判读：链路已在确定性单行 fixture 内越过 ordinal 0 并可被二元符号证据压缩；有限随机 panel 另已出现粗粒度 target-address variation，因此最低“存在 X/Y→A→B 类现象”的观察条件已满足，但所有结论仍不等于语义 Goal、relation inference、candidate comparison 或 solver。identity-conditioned negative evidence 与 recall-content 参与决策是当前两个已定位的机制面缺口。该 fixture 继续作为窄能力对照保留，不反向规定生产网络必须生成 A/B、固定 Action 或固定参数。

## 4. 下一合法动作

**stage-b 已关闭（`DEC-SUBJECT-NN-R5-STAGE-B-FORMAL`：formal G6 4/4 fresh seeds 全门支持）；CAP 条目已入册；emission-learning 学习策略已准入（v0.220）**。当前开放问题按序：

1. **P0 evidence integrity 已关闭（0.222.0）**：candidate route 保留 graph operation 的 stable target sidecar 与实际 `cognition_ordinal`；E6 binding 只接受 ObjectiveEvent 的显式 target provenance，owner ID 不再回退，合法 settlement subset 按 row 绑定。v0.226.0 又让真实 world rows 贯穿 candidate derivation、emission-credit snapshot、structural capture 与候选对齐的 trajectory sidecar；非连续/稀疏 rows 回归通过，缺失 row 只 fail-closed，不猜测 dense index。自然 E6/world 结果仍未因此自动获得能力晋升；已有窄实现继续保留为 default-off 对照。
2. **P0 R4 selected relation provenance 已关闭（0.227.0）**：ObjectiveEvent 的显式 source/target/event relation provenance 以 bounded ThoughtEvent sidecar 保存；selected event 经 exact `(row,event_id)` 查找后，端点先走 identity-only working-set owner，再写入 relation slot。缺失、未来 tick、死/重映射端点或 rebind 一律不写；没有 relation inference、Goal、candidate comparison 或 operator 语义。
3. **P0 candidate result identity persistence 已关闭（0.228.0）**：graph-emitted candidate 的 stable target 经 live entity→subject 校验后写入既有 bounded entity slot；下一 tick refresh 保留地址但不写 `observed`、`fact_present` 或 energy，self 不占槽，dead/unknown/remapped/owner-stale/row-drift fail-closed，容量驱逐沿既有 relation 清理语义。candidate residual 仍是 one-shot Objective-Fact，未形成 Goal/residual 并存、candidate comparison 或 priority owner；不把该组件解释为自然 `X/Y→A→B`。
4. **P0 candidate-result fact persistence 已关闭（0.229.0）**：仅 opt-in `objective-entity-relation-candidate-result-input-ports-v1` 增加每个既有 entity slot 一个最新 result；graph 只读 presence/feasibility/signed residual/age，Action/argument/ordinal 留在 sidecar；retention、entity eviction、dead/remap、旧 checkpoint 与 legacy R2 schema 均 fail-closed/隔离。它不实现 Goal、value、comparison、priority、通用 operator 或自然 `X/Y→A→B`。
5. **P0 R4 bounded multi-evidence activation 已关闭 component 接线（0.230.0）**：新增 opt-in `bounded-multi-evidence-token-block-prior-thought-event-recall-v1`，K≤4 的 distinct strict-prior event block 进入图；旧 schema/K=0 不变，selected identity、parent DAG、provenance ingestion 与动态 recall-port 宽度按既有 lifecycle fail-closed。它不提供 Goal、candidate comparison、priority、通用 operator 或自然 `X/Y→A→B`；跨 activation visited/excluded 仍开放。
6. **P0 有序 candidate fact 回流与 input width 已关闭 component 接线（0.231.0）**：每次初始/内部 activation 的 graph candidate 都经既有 pre-mask evaluator staging 到下一 activation；ordered trace 保留每个 ordinal 的中性 candidate/residual 记录；自然 runner 改用 `subject_vm_input_port_width()`，candidate-result/R4 opt-in segment 不再被旧 literal 遗漏。policy mask、sampling、arbitration、immutable same-tick working-set 与 legacy 行为保持边界；不构成 natural target-switch、Goal、comparison 或 solver 资格。
7. **P0 R4 selected provenance 生命周期已关闭（0.225.0）**：selected event 以 exact `(row,event_id)` 查找，全部 bounded tags 经既有 identity-only working-set owner 写入；ObjectiveEvent target provenance 只作为中性 sidecar；槽位回收/re-tag 会清除旧 tags，missing/stale/不对齐 fail-closed。该组件不提供 relation 推断、Goal、solver 或自然链证据；R3/E2/E3/E4/E5/R5 与 v0.224 窄能力继续保留为 default-off fallback/control。
8. **E6 Part A 已冻结为不可准入**（`DEC-SUBJECT-NN-E6-PART-A-SOURCE-REVIEW`，v0.221）：canonical Action 的执行 seam 与既有掩码同源冗余；参数化候选无生产 intent 对应物——需 world-substrate 层面的参数化 intent 合同（TOPO-T0 相邻准入域）。**连续仿真探针仅作 recording-only**（v0.220.0）：自然模式 60 ticks 候选 60/60 发射、`missing_context=60`/`matched=0`；原 `carrier_consumption_ticks=71` 已改为 `ordinary_feedback_updated_targets=71`，runtime-owned `carrier_accounting` 的 staged/consumed batches/rows 均为 0，因此仍无自然消费证据。P0 E3 行约定、候选 target/ordinal 与 settlement target provenance 已分别治理；v0.227 的 relation sidecar、v0.228 的 candidate target persistence 与 v0.229 的 result-fact persistence 只补 selected/candidate provenance/fact 边界，不改变 E6 natural-consumption 边界；下一步进入 P1 per-match staging/context 生命周期与参数化 world intent 实现审查；
9. **P1 world-intent 最小 transport 与 control 扩展已实现（0.224.0），完整 operator 仍开放**：`SUBJECT-NN-WORLD-INTENT` 的 default-off candidate route 可保留 stable `target_entity_id`、bounded argument coordinates/values、`cognition_ordinal` 与 candidate/policy provenance；world owner 在 immutable snapshot 中解析 live target，stale/dead fail-closed，并把 target/argument provenance 带入 ObjectiveEvent。新增的 pre-mask route 只计算普通 objective supply/demand residual；parameterized `SHARE` 只作为 role-neutral signed energy/raw-resource exchange control，受 source/receiver capacity arbitration 约束，并保持 legacy/disabled 等价。v0.228 另以 R2 bounded owner 保留 candidate target identity，v0.229 以 opt-in result schema 保留中性 result facts，仍不把不一致 Action 隐式提升为 selector；尚无通用 request/contest/transfer operator，不能把这段 transport/control 解释成 X/Y→A→B 或通用 solver。v0.226 recording-only panel 只观察这些中性 seam 在随机 substrate 中的稀疏暴露；`X/Y→A→B`、固定 Action、target permutation/reversal 只作自然轨迹出现后的可选诊断，不是生成或资格硬门；不新增主体网络或 fixture-specific solver。
10. `SUBSTRATE-01` 保持关闭；`TOPO-T0` 继续 hard-blocked。
11. **P0 panel lifecycle 与 strict ordered ancestry owner 已关闭（v0.232.0）**：v0.232 在固定 role-neutral panel 中冻结 `ThoughtEvent capacity=64`（`retention=48`）并完成 16×256 ticks；`capacity=12` 的 fail-closed 只登记为容量对照，不作主体负结果。strict ordered row 的 age eviction 现在按 descendant-first 级联清除，`validate_internal()` 拒绝 dangling parent 与 child-reference 计数漂移；final-only T1–T8 窄路径保留旧 fallback/control 字节语义。不得按 `X/Y→A→B` 命中率调容量。
12. **P1 persistent Goal/residual、candidate comparison 与通用 operator 仍开放**：生命周期 owner 修复只保证 ThoughtEvent ancestry 完整性；它不把 result fact 变成 Goal、不增加 priority/stop/selector/solver，也不把 `X/Y→A→B` 变成生成或资格硬门。继续按 A/B/C/D/E 竞争解释推进，既有窄实现保留为 fallback/control/对照。
13. **v0.237 World-Intent source-first 治理继续**：P0 已关闭 candidate residual/world feedback 的 exact parent/target/argument/ordinal 生命周期遗漏，并开始治理 `ObjectiveItem` 的 exact settlement feedback-context owner；新 schema 只暴露 per-item `present/success/age`，不引入 value/Goal/selector/第二 memory。P0/P1 继续审查普通 resolver 是否已有可复用的通用 operator owner。现有 `SHARE` 仅作 fallback/control，继承的 `SubjectObjectIntentSystem` 不是 Subject Graph consumer；不得为自然链写 ASK/CONTEST/TRANSFER/REPRODUCE 专用逻辑。feedback-context owner 通过后仍不等于自然 `X/Y→A→B`。
14. **observer provenance join 已补齐但不提升能力资格**：natural recording-only runner 仅在 observer 侧按 stable `intent_id`、真实 world row 与 candidate row 连接 parent/target/argument/ordinal、candidate/policy provenance 及记录时刻的 world-presence；重复、stale、空和无法 join 的记录保留为缺失证据，不从 owner row 猜测，不把 post-step presence 反推为 resolver 成功，也不把 join 计数当 `X/Y→A→B` 生成或资格硬门。既有窄实现继续作为 fallback/control/对照。
15. **ObjectiveItem-enabled recording-only 面板已完成但不提升能力资格**：复用旧 ordered panel 的 16 个 paired seeds×256 ticks，只切换已有 objective-item ABI（width=74、capacity=4、reference ports `(6,7,19,21)`）；13/16 source 出现 candidate parent provenance（889 条）、13/16 出现 residual parent provenance（754 条），零/静默/冲突/eviction/parent-drop 全部保留。面板仅证明 generic owner 在有限 substrate 中有时能暴露结构 continuation；不证明 Goal persistence、candidate comparison、通用 operator 或自然 `X/Y→A→B`。无 target 的 target/subject sidecar 原子性修复已加入 shared runtime 回归，旧窄实现仍保留为 fallback/control/对照。v0.238.0 另修复 neural logical emission address 与物理 slot reuse 的错位，继续保持同一窄范围边界。
16. **v0.243 P0 carrier 治理完成、实验仍暂缓**：复用既有 ObjectiveItem owner 实现 default-off、owner-issued、同 row/parent exact 的 neutral cognition-item persistence；无 Action operation 只保留 `Action=-1`、padding、neutral residual=0 与结构 sidecar，focused 回归、治理检查与 bounded FULL 完成后仍不恢复自然 X/Y 报告。该实现只关闭 carrier exposure/owner 子问题，不提升 Goal、comparison、solver、value、失败恢复或深链压缩资格；不按 transition 数调 graph/capacity/ports/horizon/policy/learning。
## 5. 当前可复用能力与冻结边界

- PRED-CTX0 / RBW0 / LRQ0 / PFE0 / FEI0 / QE0 / QC0 / MS0 / MR0 / IT0：Shared ThoughtEvent addressing/read/query/evidence/request/microstep/persistence 的 bounded substrate保留；不自动构成 entity solver。
- PRED-PC0：exact cognition-identity process-credit transport 已 supported；真实 trajectory/assessor validity 仍未自动成立。
- PRED-GOAL-PC1：bounded Goal-like re-entry × process-credit composition 已 supported；不支持 Goal 与真实 infeasible candidate residual 的生产闭环。
- P1 / PRED-G0 / BIND-G0 / PRED-ERR-I0：neutral prediction、fixed-topology generalization、sampled-Action binding 与 settled-error consumption 已 bounded-supported；parameterized pre-mask candidate 与 signed resource exchange 仅作为 default-off fixture/control，world transport 已最小接通但通用 operator 未形成。
- SG-11G4：static recoding qualification 与 reversal boundary 保留；不得把 oracle/correct-Action exposure 当成 A/B entity selection 或当前 cognition owner。
- `12b18282` 引入的 bounded-FULL impact guard 继续管理 shared runtime/config/checkpoint 影响；focused pytest 不能替代 impact-required FULL。
- `TOPO-T0` 继续 hard-blocked；Objective-Fact 是事实，不是 designer reward。
## 6. 类型化任务进度树
```text
SubjectEvolution
├── [MAIN-EXP] SG-57 / PRED-GOAL-PC1 已冻结 bounded 结论
├── [BRANCH-EXP] 历史竞争分支保留为 HOLD/ARCHIVE evidence
├── [PARAM-EXP] 冻结参数证据；不得用扫描救既有 negative
├── [EVOLVE-ENV] multi-axis substrate retained；当前不以扩环境替代主体门
├── [EVOLVE-SUBJECT]
│   ├── [DONE] SUBJECT-NN-R0 entity-local cognition architecture boundary
│   ├── [DONE] SUBJECT-NN-R1 ordered operation carrier / fixed-budget scheduler
│   ├── [DONE] SUBJECT-NN-R2 bounded entity/relation working set / neutral ingress
│   ├── [DONE] SUBJECT-NN-E1 read-only emission observer (v0.206.0, 4/4 supported)
│   ├── [ADMITTED] SUBJECT-NN-E2 candidate production route
│   │   └── [DONE] v0.207.0 组件实现：三组结构端口 exactly-one 解析 + fail-closed 计数 + 只读 last_emitted_action_candidates（bounded FULL 通过）
│   ├── [ADMITTED] SUBJECT-NN-E3 emission-local credit carrier
│   │   └── [DONE] v0.208.0 组件实现：emission 键控快照捕获 + apply_emission_credit exact-binding（bounded FULL 通过）
│   ├── [ADMITTED] SUBJECT-NN-E4 settlement→emission credit binding
│   │   └── [DONE] v0.209.0 组件实现：join key 绑定 + 二元符号一致性证据 + 三重 cut（bounded FULL 通过）
│   ├── [ADMITTED] SUBJECT-NN-E5 carrier→delayed-feedback consumption gate
│   │   └── [DONE] v0.210.0 组件实现：plasticity owner 支持集掩码 + 一次性 staging（bounded FULL 通过）；E 线机制底座完成
│   ├── [ADMITTED] R3 pre-mask candidate / feasibility residual
│   │   └── [DONE] v0.204.0 组件实现：candidate ABI + evaluate_action_candidates + gated residual ingress + 6 项 mechanism tests（bounded FULL 55/55 通过）
│   ├── [ADMITTED] SUBJECT-NN-R4 multi-evidence recall + entity addressing
│   │   └── [DONE] v0.211–v0.213 visited set / entity tags / ordered K ingress；v0.225 exact selected-event provenance ingestion + recycled-tag fail-closed 生命周期治理 ✅（默认关闭）
│   ├── [ADMITTED] SUBJECT-NN-R5 trajectory credit / 深链压缩
│   │   ├── [STAGE A DONE] v0.214.0 轨迹记录组件（carrier 键/指纹/端口/残差补录；bounded FULL 通过）
│   │   ├── [STAGE B DEV PARTIAL] v0.215.0 sim-level credit-consumption loop：G1/G2/G4/G5-credit 4/4 seeds 支持；G3/G5-memory 未证明（机制面边界，诚实记录）；formal 待 target freeze
│   │   ├── [REVIEW] v0.216 G3 源审查：B/owner 主因（无身份通道/无遗忘面/反馈永续），三个恢复切片候选冻结
│   │   ├── [ADMITTED] v0.217 G3R identity-tagged rejection ingress（v2 face 合同）
│   │   ├── [DONE] v0.218.0 G3R 组件实现：v2 拒识面 + 自产 action one-hot + 三态宽度核算（7 项 mechanism tests；focused 回归全绿）
│   │   └── [G3 CLOSED / DEV] 身份条件恢复接线：4/4 seeds G1/G2/G3/G4/G5-credit 支持——reversal 后切换到可行候选并执行
│   ├── [ADMITTED] SUBJECT-NN-G5M recall-content fixture（v0.219：可行身份一次性入 arena、单步预算、memory-cut 方向确定性化）
│   └── [STAGE CLOSED ✅] G5M fixture + formal G6：intact/credit-cut 48/48 vs memory-cut 0/48；target freeze 后 fresh seeds 77201..77204 全门 4/4 支持（raw 入 studies/formal/）
├── [EVOLVE-SUBJECT] E-line 后续
│   ├── [DONE] CAP 入册：CAP-SUBJECT-NN-R5-STAGE-B-DEEP-CHAIN-COMPRESSION（fixture-scoped 边界）
│   └── [PART B DONE / A BLOCKED] E6 production credit scheduling：v0.219.0 调度落地；v0.221.0 完成 metric/row-integrity，v0.222.0 完成 candidate target/ordinal 与 settlement provenance P0；Part A 经 v0.221 审查不可准入（参数化 intent 属 world-substrate 准入域）
├── [IN PROGRESS / MINIMAL TRANSPORT] SUBJECT-NN-WORLD-INTENT
│   └── [IN PROGRESS / SOURCE-FIRST GOVERNANCE] v0.223.0 candidate-compatible target/argument/provenance transport 接入 ordinary resolver；v0.224.0 default-off pre-mask factual residual + signed energy/raw SHARE capacity path；v0.228.0 candidate target identity-only persistence 复用 R2 bounded owner；v0.229.0 opt-in neutral candidate-result facts persistence（输入只读四个中性事实，sidecar 保留结构字段）；粗粒度 target-address exposure 已作为最低观察现象接受，但语义 X/Y→A→B、通用 request/contest/transfer operator 与通用求解仍不声称；v0.226 recording-only fixed role-neutral random-substrate natural trajectory observation 保留命中/未命中，不作能力资格或生成硬门；v0.231.0 ordered candidate residual 每个 activation 边界回流至下一 activation，observer trace 保留 cognition ordinal，natural runner 按 active schema 计算 input width，避免 opt-in segment 被旧 literal 遗漏；v0.232 panel-local capacity governance 完成 16 seeds×256 ticks，capacity/retention 差异仅作生命周期证据；v0.232.0 strict ordered ancestry eviction/validation owner 完成，final-only legacy fallback 保留；v0.233.0 ObjectiveItem owner/lifecycle 与 ordered pre-mask staging 接入；v0.234.0 configured exact item-reference sidecar binding 接入；v0.235.0 item target→ordinary candidate→child parent provenance 接入，focused 回归与 core bounded FULL 通过；v0.236.0 修复 settlement fallback 的 parent provenance 遗漏并启动通用 world owner source-first 审查，当前 recording-only runner 补齐 observer-side intent/candidate/parent/target/argument/ordinal join；v0.238.0 修复 ObjectiveItem neural emission-order logical port 与 physical slot reuse 错位；v0.241.0 补齐 explicit relation provenance 在 candidate/residual/intent/snapshot/event 间的中性 carrier 与 legacy half-pair compatibility，focused 回归与 shared-runtime bounded FULL（266 files、58/58 batches，source `ab923077dfa7…`）通过；v0.242.0 发现无 Action cognition-item carrier 缺口并先搁置实验，v0.243.0 复用既有 ObjectiveItem owner 完成 default-off neutral cognition-item persistence，focused 回归、治理检查与 bounded FULL 完成；新的自然报告仍保持搁置，普通 `SHARE`/one-latest/R3/E2/E3/E4/E5/R5 与 recording-only 路径继续作为 fallback/control；不新增 selector、Goal、comparison 或 solver
├── [COMPLETE / BOUNDED] PRED-OA0 objective assessor development (8/8 + independent 8/8)
└── [BLOCKED] TOPO-T0
├── [ENGINEERING] state-first governance / bounded FULL impact guard retained
│   ├── [DONE] cognition 观测性守卫（v0.203.0）：working-set 歧义遥测聚合、microstep 每 tick 激活成本汇总、`scripts/check_cognition_budget.py` ingress/token 静态预算报告
│   ├── [DONE] v0.205.0 working-set 热路径向量化：normalized()/neural_input_values 视图内 memoization、bind_operation_references 2D 化、refresh slot 扫描掩码化（插入循环语义逐字节不变）
│   ├── [DONE] v0.215.0 route 静默/歧义 emission fail-closed 修复：route-enabled activation 无 candidate 时清空 emission-credit 快照，不再解引用 null batch（E2/E3/E5 focused 回归全绿）；v0.226.0 又关闭 candidate/credit/trajectory active-row provenance 错绑（非连续 rows 保持真实身份，stale mapping fail-closed）；v0.227.0 补齐 selected relation provenance sidecar/consumer（exact identity、端点生命周期 fail-closed）；v0.228.0 补齐 candidate target identity-only persistence；v0.229.0 补齐 opt-in candidate-result fact sidecar（复用既有 retention/eviction 生命周期）
│   └── [DONE] SUBSTRATE-01 关闭：node_state_width>1 为冻结遗留声明容量（非可遗传变异），GOVERNANCE §4.5 增补 legacy-pin 规则；多坐标执行留待独立准入切片
```
## 7. 交付与验证边界（[DOC-GOV]）
- shared runtime 变化（v0.226.0 active-row provenance、v0.227.0 relation provenance sidecar/consumer、v0.228.0 candidate target persistence、v0.229.0 candidate-result fact sidecar、v0.230.0 bounded multi-evidence activation、v0.231.0 ordered candidate-fact carry、v0.232.0 strict ordered ThoughtEvent ancestry lifecycle、v0.233.0 ObjectiveItem owner/lifecycle/staging、v0.234.0 exact item-reference sidecar binding、v0.235.0 ordinary candidate continuation、v0.236.0 world-feedback parent provenance preservation、v0.237.0 schema-gated ObjectiveItem world-feedback context、v0.238.0 ObjectiveItem logical emission-address/physical-slot alignment、v0.241.0 relation provenance carrier/legacy compatibility）相对基线必须完成 bounded `FULL`，不能用 focused pytest 替代；实质进度与本页、machine registries、alignment、active iteration source 必须同 commit；stage-b 的任何资格 claim 只在 governance/docs/version/focused regression、bounded FULL 与 canonical target freeze 同时满足后成立；`.codegraph/` 是本地未跟踪索引，不进入提交。
