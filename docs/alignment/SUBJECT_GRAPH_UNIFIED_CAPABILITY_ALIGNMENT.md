# Subject Graph unified capability alignment

> **ACTIVE ALIGNMENT AUTHORITY.** Promoted from the frozen/legacy `docs/迭代/v0.193_主体图统一能力实验重新对齐.md` source. The old path is retained byte-for-byte because frozen targets may bind its SHA; this file is the current cross-iteration direction owner.

状态：**SUBJECT-NN-R0 架构边界已冻结；SUBJECT-NN-R1 ordered operation 与 SUBJECT-NN-R2 entity/relation working-set 组件已支持；完整实体求解链未实现。**

## 1. 重新对齐的根问题

SubjectEvolution 当前实验的根本目的不是“实现一个能通过归因测试的算法”，而是验证**统一 Subject Graph 架构的能力边界**：

1. 同一个 Subject Graph 能否形成跨 tick 的思维过程；
2. 同一个 Subject Graph 能否从自身 Action 后的延迟客观反馈中形成归因；
3. 这种归因能否通过已有 lifetime plasticity 改变未来 graph computation / Action，即形成 reinforcement-like learning；
4. 在没有 designer scalar reward 的前提下，客观催化生命周期梯度能否通过演化筛选出有用的内生价值解释与学习结构；
5. response knowledge / communication 是否能作为同一 graph 的另一类低语义输入，被同一反馈闭环校正，而不是形成第二套 selector/价值系统。

过去路线在多轮实验中把“能观测 causal truth”“正确 locus 已知后的 write 能工作”和“主体自己会归因”逐渐混在一起；后期 candidate ledger、historical binder、current field 虽不断消除了 latest/winner/A7 等明显 oracle，但仍有把**实验要验证的归因能力提前实现为 sidecar**的风险。因此本轮撤销“R14→R16→current-field write 是下一主线”的授权。

## 2. 当前 Subject Graph 的真实架构

当前 runtime 已经存在统一闭环，而不是缺一套独立 learning network：

```text
current objective inputs ─────────────┐
retained previous node_state ────────┤
latest-prior ThoughtEvent recall ────┤
ordinary delayed feedback ───────────┤
incoming graph edges ────────────────┤
                                      ↓
                              Subject Graph
                              /           \
                    Thought token       Action residual
                         ↓                    ↓
                   ThoughtEvent      categorical Action
                         ↑                    ↓
                         └──── future ─ world consequence
                                              ↓
                                      delayed feedback
                                              ↓
                                  graph-state modulation
                                     × prior eligibility
                                              ↓
                         node/edge lifetime learned deltas
                                              ↓
                                      future Subject Graph
```

一个 node accumulator 可同时读 `node_input_port/gate`、`node_recall_port/gate`、`node_feedback_port/gate`、incoming edge、retained state 和 bias。遗传 base 参数与 lifetime learned deltas 分离；当前 feedback plasticity 已直接修改 `node_learned_bias_delta` 与 `edge_learned_forward_gate_delta`。

因此“feedback 增加为 Subject Graph 输入以后能否闭环”在架构上已经回答为**能**；接下来要验证的是闭环能做到什么，不是再旁接一套 attribution engine。

## 3. 当前 input / thought / feedback 边界

### 3.1 observation / state

普通 `node_input_port/gate` 负责当前 objective observation / body-state 类输入；图内部还有 retained `node_state`，delay edge 可读取明确的 previous state。独立 ENV-D / signal / interaction adapter 可以继续存在，只要它们先证明普通转导正确且不编码实验答案。

### 3.2 ThoughtEvent recall

普通 runtime 的 legacy 路径仍是单事件；v0.230 另提供一个显式 default-off bounded
multi-evidence component。当前边界是：

```text
retained ThoughtEvents
→ deterministic strict-prior selection
→ legacy: one event / one configured token coordinate；opt-in R4: K≤4 event token blocks
→ legacy: at most one ingress path；opt-in R4: bounded K×token_width recall width
→ same Subject Graph
```

v0.230 只把可寻址的多条 strict-prior token block 接到既有图输入，并逐条保留 event identity、parent DAG 与 provenance；排序仍是既有 deterministic similarity/tick/ordinal/event-id 规则，不是 priority/value。Subject Graph 自己的 recurrent state 可以延续旧信息，因此 single recall 不必然一轮即断；但跨 activation 的 visited/excluded、fact-addressed K 选择、多个 prediction evidence join、分支汇合与不同历史权重仍存在结构性限制。未来若证据表明这是瓶颈，应增加通用 bounded multi-history/read-head substrate；权重/addressing 必须属于可演化 graph 结构或通用计算规则，实验 harness 不能指定“正确 thought”。

v0.231 又修复了 world-boundary 内的 phase wiring：ordered cognition 的每个 graph-emitted
candidate 都经已有 pre-mask evaluator staging 到下一 activation，observer 可按
`cognition_ordinal` 看到中间 candidate/residual；这不是 candidate comparison 或 winner
选择。自然 runner 同时使用 active schema 的真实 input width，使 candidate-result/R4 opt-in
segment 不会停留在 sidecar。R2 working-set view 仍在同一 world tick 内 immutable，result
fact 仍是下一 refresh 可见的 bounded neutral latest record。

v0.232 的 role-neutral panel 进一步做了生命周期 preflight：`capacity=12` 在长 horizon
上会因 active parent ancestry 保护 fail-closed，`capacity=64/retention=48` 才满足冻结的
bounded panel 合同。该差异属于 ThoughtEvent capacity/retention owner，不是主体能否生成
candidate 或 target-switch 的能力结果；已有窄 route 继续作为 fallback/control。

v0.232.0 已关闭 strict ordered row 的 ancestry owner 缺口：age eviction 采用
descendant-first 级联，`validate_internal()` 校验 active parent identity、invalid-slot
padding 与 `child_reference_count` 一致性；final-only T1–T8 的旧字节语义仍保留为
fallback/control。该修复只恢复 ThoughtEvent 生命周期完整性，不增加 Goal、candidate
comparison、relation inference 或自然 `X/Y→A→B` 求解能力。

v0.233 开始治理内容层缺口：复用同一个 R2 working-set owner 增加 bounded
ObjectiveItem 地址面，使持久中性 fact/residual 与多个 graph-emitted candidate 能按
emission order 共存，并为后续 ordered operation 保留 exact continuation address。v0.235
又把 configured exact item reference 的 live target sidecar 接入 ordinary candidate，并
将 exact item identity 保留为下一 item 的 parent provenance；stale/ambiguous/冲突/row-drift
仍 fail-closed。该设计不是第二 memory 或 GoalNetwork；graph 只看到
presence/feasible/signed residual/age，stable item/target/parent/Action/argument/ordinal 留在
structural sidecar。candidate comparison、winner、priority、semantic stop、通用 operator 与
自然 `X/Y→A→B` 资格仍开放。具体停止/支持条件只在
`docs/迭代/v0.235_实体ObjectiveItem普通候选推进治理.md` 维护；旧 one-latest result、
R3/E2/E3/E4/E5/R5、v0.224 与 recording-only 路径继续作为 fallback/control/对照。

当前实现已把该地址面接入既有 owner：item identity 与 emission sequence 由 owner 维护，
parent/target/Action/argument/ordinal 保留在 sidecar，容量不足按 oldest emission order
驱逐，stale/dead/remapped/expired 与失效 parent fail-closed；ordered pre-mask candidate
staging 可在同一 owner 内保留多个 item。objective-item schema 与旧 R2/candidate-result
schema 隔离；configured item-reference token port 经过 exactly-one 解析后可把 owner-issued
item identity 与 target sidecar 带入下一条 ordered operation，silent/ambiguous/empty item
仍 fail-closed；v0.235 已将该 exact target sidecar 接入 ordinary candidate，并把 item
identity 保留为下一 item 的 parent provenance。world operator 的通用语义与自然反馈闭环
仍开放，因而这仍不是 Goal、solver 或自然链能力结论。

### 3.3 feedback / response knowledge

FB-I1、A9/A6 carrier 与 K1/K2 response copies 都应只作为同一 Subject Graph 的低语义 ingress。raw physical sign、Action identity、objective fact 不具有 designer-defined good/bad 价值；K3 preference、best-response、Top-k 不得成为 active Subject-VM authority。

## 4. 内生价值与强化学习的正确含义

项目不是“没有 reward 所以没有强化”。准确说法是：**没有 designer-defined scalar reward；价值体系应由演化塑造。**

当前 baseline 的三因子 lifetime plasticity是：

```text
objective feedback
→ ordinary graph routing / activation
→ mean(expressed graph state) modulation
× prior local / sampled-policy eligibility
→ learned parameter delta
→ future behavior
```

`mean(graph_state)` 是一个固定 global-modulation baseline。它并不把某个 Objective-Fact 定义为好/坏；真正决定事实怎样影响 graph state 的 routing、gate、topology、operator 等仍可被遗传/演化塑造。本轮不因为 `mean` 看起来简单就替换它；以后可以在新的架构协议里将它作为固定 baseline，与 evolved weighted readout 或 local/distributed modulation 做对照。

这里所称 reinforcement-like learning 的最低合同是：主体自己的客观行为后果经同一 graph 的内生解释与 plasticity，使后续相同或相关 context 下的 Action 分布/物理结果持续改变。评价必须来自行为与因果消融，不要求 Q-value、reward scalar 或人工 value head。

## 5. 催化实验为什么仍然必要

如果 Subject Graph 初始随机、价值解释也是混沌的，仅有 lifetime plasticity 并不能保证更新方向有用。催化实验的任务是构造**客观、非 reward-coded 的选择压力**：

- random exploration 仍有低概率命中有效 response，避免学习前完全无经验；
- 不采取 context-effective response 会真实损失资源/生存/繁殖机会；
- context-effective response 的客观收益足以跨过随机 Action 稀疏性；
- response 成功对 requester 产生统一真实物理 consequence，使 responder 自身未来能通过普通 feedback 获得可筛选的后果相关信号；
- cheap/static/action-recoding controls 防止只筛 action frequency 或 helper shortcut；
- 环境不能读取 alive/population/lineage/outcome 来调资源保护目标谱系。

于是形成：

```text
lifetime learning
objective consequence → graph interpretation → plasticity → behavior

跨代 evolution
behavior consequence → survival/resource/reproduction difference
→ selection of graph value interpretation / learning structure
```

F1-v16/v17 的 negative 说明**当前缩窄 F1 配置**没有形成预注册跨 source 稳定选择/适应；它不说明完整统一 Subject Graph 的这个构想失败。F1 route 已冻结，不再通过 seed、density、horizon、epoch、contest、credit 或 selector 调参救援。

## 6. 探针、observer 与伪实现边界

统一规则：**探针可以非常强，但不能把正在被验证能力的答案回流给主体。**

| 实验问题 | 允许的探针 | 禁止的主体路径 |
|---|---|---|
| Action→world causal chain 是否可审计 | objective provenance / A7 / exact resolver | 无特殊限制，因为自主归因不是本实验结论 |
| 正确 locus 已知后能否安全 write | experiment-only selector | 不得把结果解释为 selector/归因已资格 |
| write 后能否改变 future policy/world | experiment-only selected target | 同上 |
| Subject Graph 能否自主归因 | A7/Thought ancestry 仅事后 observer | selector/binder/current-field 决定 candidate/target/update/write |
| Subject Graph 能否 reinforcement-like learning | objective causal truth 仅事后比较 | designer reward、good/bad label、oracle causal target |

adapter 与 probe 不因“默认关闭”就自动合法；是否合法取决于它是否替实验对象做了正在被验证的工作。

## 7. 既有实验的重新解释

### R9 / R10

保留：真实 ThoughtEvent→Subject Graph→Action→OA1/OI1→interaction reception 的 objective causal ancestry 可以被 observer 解析；early/late 不同真实 locus 可以被 ground truth 区分。

降级：这不等于主体已经自主把 delayed consequence credit 分给相应 ThoughtEvent。

### R11～R13

保留：当正确 historical locus/provenance 已知时，既有 guarded write/update safety/rollback/physical cost 可以安全修改 Subject Graph，且 change 可通过 ordinary policy 显化到真实物理 behavior。

降级：它们只验证 selected-locus 后半链，不能证明 select/归因。

### R14～R16

保留：它们揭示了 cumulative old-feedback head-start、own-action physical-effect exposure 与 distributed-current-field 等重要诊断事实；历史 frozen evidence 不删除。

暂停授权：candidate ledger/current field 若参与 write，就相当于一套显式 attribution substrate。原 handoff 的 `distributed current-field → guarded causal write` 不再作为自主归因主线。只有当实验明确验证“给定 field 后的 downstream write”时才可把它当探针。

### F1-v14～v17

保留：sampled-policy causal eligibility、lifetime learned delta、intact/write-cut cost-matched comparison 证明现有 graph feedback loop 有真实 Action mediation，并可被 evolution 实际暴露。

边界：F1 配置是被刻意缩窄的 feedback-driven recurrent graph，普通 observation ingress 与 Thought recall 没有构成完整统一 cognition loop；v16/v17 selection/adaptation 未资格。不得把 F1 negative 外推为完整 Subject Graph 不能思考/归因/学习。

## 8. 重新对齐后的实验门

后续不先审计所有其它能力，也不先重构 `mean`。当前顺序只允许：

1. **保持现有 adapters 正常工作**；发现真实 adapter/runtime 缺陷可以修，但不能为了实验结果增加答案编码。
2. **在现有统一 Subject Graph 上设计 graph-native delayed-learning 实验**：主体路径只用 observation/state、single recall、ordinary feedback、existing eligibility/plasticity；observer 独立计算 objective causal truth。
3. 首轮先问现有架构是否已经能学；若失败，根据结果区分：
   - single recall / temporal memory 断链；
   - eligibility 无法跨所需时间尺度；
   - feedback carrier 无信息；
   - `mean` modulation 表达不足；
   - 催化 experience / selection pressure 不足；
   - 任务 identifiability 问题。
4. 只有证据指向某一真实 substrate 缺口时才增加通用能力。尤其 multi-head/multi-history 只有在 single recall + recurrent state 的能力边界暴露后才进入实现；不能为了让当前实验过门预装。
5. 完整 graph-native lifetime learning 成立后，才重新接回催化长期选择，验证演化能否塑造稳定的内生价值体系。

## 8.1 原始 ThoughtEvent 分层归因显化实验：不可被代理任务替代

这一实验是当前统一 Subject Graph 归因能力的**主问题锚点**。后续 value-selection、acquisition、reproduction、newborn、horizon 等 component 可以定位前置条件或失败根因，但不得把它们逐轮拆解后反过来替代本实验。

原始问题保持如下，不再重新命名成别的能力任务：

```text
直接持有物品
→ 被攻击
→ 失去物品
→ 存在性降低

实体能归因到哪一层，并因此改变什么行为？

若 credit 回溯到第一个 ThoughtEvent：
→ 后续提前改变“如何持有物品”，例如形成 contained / “放入口袋式”行为。

若 credit 回溯到第二个 ThoughtEvent：
→ 后续改变“受到攻击时如何响应”，例如形成 exposed→contained / “保护式”行为。
```

“口袋”“保护”“攻击”“物品价值”仍只是 observer 对普通物理状态/交互的描述，不成为 runtime 语义；实验真正检查的是**同一延迟客观后果能否由 Subject Graph 自主把 credit 落到不同历史 ThoughtEvent 层位，并通过普通 policy / 普通对象物理执行器显化成不同的未来行为**。

这个实验的一个关键优点是：它不要求先建成丰富多元生态。最小世界只需要对象 custody / exposure、普通抢夺或材料转移、延迟客观损失和后续重遇，就可以暴露 temporal attribution / ThoughtEvent addressing / eligibility / plasticity 的结构问题。

价值与归因必须分开诊断：

- 最终目标仍是由长期生命周期筛选形成内生价值解释；
- 但为了判断当前 Subject Graph **有没有归因能力、归因能到哪一层**，允许 controlled-value middleware 暂时固定“客观损失怎样进入 modulation”，前提是 middleware 不提供 causal locus、正确 ThoughtEvent、correct Action、historical target 或 write target；
- controlled-value 通过只能资格 attribution downstream capability，不能声称 evolved value；
- de-novo value selection 失败也不得再默认解释成 attribution network failure，反之亦然。

已有证据只覆盖本主问题的两个半边：

1. R10/R13 已经有 early/late 真实物理因果与“提前 contained acquisition / exposed→contained response”的重遇显化，但 A7 / selected-locus provenance 仍替主体选了要写的历史层位，因此不能证明自主归因；
2. SG-30 已在 controlled value 下去掉 A7/selector/binder/correct-Action write，资格了预分离 temporal loci 上的 graph-native delayed credit，但 outcome 仍是 component fixture，尚未重新接回原始对象抢夺/失去/重遇物理链。

因此当前归因主线的下一实验必须直接做：

```text
R10/R13 普通对象物理链
+ SG-30 无 selector 的 graph-native eligibility / feedback plasticity
+ controlled-value middleware（只固定损失解释）
→ early/late credit 分层
→ ordinary policy
→ ordinary custody re-encounter behavior
```

若失败，才根据同一实验的对照定位 single recall、历史 ThoughtEvent addressability、eligibility 时间几何、feedback carrier、modulation 表达或行为显化哪一层断裂；**不得在没有先运行这个主实验的情况下，再用 acquisition/reproduction/value-selection 代理任务取代它。**

## 9. 当前明确不授权

- 恢复 `distributed current-field → guarded causal write` 作为 autonomous attribution 主线；
- 用 A7、ThoughtEvent causal resolver、latest/best/argmax/Top-k/winner 选择主体应写的历史 locus；
- 把客观 requester damage、material delta 或 outcome 直接标成 reward/good/bad；
- 为通过实验直接替换 `mean(graph_state)` modulation；
- 把 single recall 的潜在断链用 experiment-only multi-history selector 掩盖；
- 把 F1-v17 negative 用 seed/density/horizon/epoch/contest/credit/selector rescue；
- 把“probe 选对后 write→world 成功”称为 autonomous attribution 或 reinforcement learning。

本记录与 `docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md`、`docs/PROJECT_GOVERNANCE.md` §1.2 共同构成本轮后续工作的解释边界；若后续设计与其冲突，必须先显式修改文档并说明为什么原边界失效，不能在实验实现中静默绕过。

## 10. 2026-08-16 再对齐：controlled-value 归因资格化不等于主实验关闭

SG-44 已资格化 controlled-value 条件下的 bounded distributed ThoughtEvent attribution，但 §8.1 的最终目标仍要求长期 lifecycle selection 形成 endogenous value interpretation 后重新接回原始抢夺链。因此：

- `ATTR-01` 的 **controlled-value attribution component** 已资格；
- 完整“分层归因显化主实验”仍是 `EVOLVED-VALUE-INTEGRATION-OPEN`；
- `VAL-01` 重新成为当前主线；
- SG-51 暴露的 direct Action-binding representation boundary 保留，但 PRED/GEN/TOPO 在 value integration 关闭前重新 parked。

恢复后的催化设计不再使用 same-tick observable context，也不允许固定64-cycle节律成为 inherited clock shortcut。新 authority 见 `docs/迭代/v0.193_内生价值催化不可见随机时序恢复.md`：source-specific hidden aperiodic persistent regime只改变 ordinary contest statistics；subject只能从过去 ordinary consequences推断当前 regime；always-contained在 quiet段支付维护/机会成本，always-exposed在 high-contest段承担损失；长期实验使用 matched `intact` / `plasticity-write-cut` 隔离 retained feedback-causal learning与固有/应激 Action。

## 11. SG-57 后阶段切换：归因主实验 bounded closure 与 P0 解锁

SG-57 whole-population formal 以 fresh selection source 为唯一重复单位，最终 `7/8` 达到预注册门；8/8 source 的 resource0 population-selection gate 与 whole-population signed physical aggregate均成立。唯一失败source是 frozen SG-44 physical fixture 的 edge-floor health failure，而不是 evolved carrier selection或whole-pop direction failure。

因此 §8.1 所要求的“长期 lifecycle selection 形成 endogenous hereditary value interpretation 后重新接回原始 SG-38/44 抢夺 ThoughtEvent 物理链”已在 **resource0 sign-carrier compositional integration** 边界内关闭。不得把该结论扩大为完整 evolved graph 迁移、连续 value magnitude 或一般价值体系。

该关闭解除此前对 PRED / GEN / TOPO 的阶段性 PARK：后续严格按已有 authority `v0.193_预测 / 泛化 / 拓扑阶段启动.md` 执行 `P0 → P1 → G0 → T0`。当前只允许 P0 ownership/storage contract；不得因为阶段解锁就同时新增 prediction layer、generalization benchmark 与 topology evolution。

## 12. 2026-08-21 实体神经认知能力恢复

PRED-PC0/PRED-GOAL-PC1 与 PRED-OA0 diagnostic 说明若干 transport/assessor component 可工作，但不能替代统一图真正求解一个带实体地址、失败 residual 与多步 candidate 的任务。当前 active anchor 改为：

```text
persistent Goal
-> infeasible candidate 的客观 residual（Goal 不删除）
-> addressed recall / entity-relation working set
-> Action + target + bounded arguments prediction
-> ordered next cognition operation
-> viable ordinary Action / world feedback
-> trajectory learning and depth compression
```

图的 causal emission order / `cognition_ordinal` 是 operation 优先顺序；不新增 priority scalar 或 adapter winner。低成本 cognition 通常持续，由 fixed cognition budget/world boundary 截断；不新增 semantic stop。`X/Y reproduction -> energy deficit -> A insufficient -> B viable` 是当前最小可读验收链，详细 owner/gap/切片边界见 `docs/迭代/v0.201_实体神经认知架构恢复.md`。

在这条 production chain 建成前，assessor、probe、selector、read-only candidate study 或 threshold/no-request 学习都不得声称实体已具有相应神经认知能力。

R1 已关闭最窄的调度/载体断点：default-off operation carrier 保存 successive graph activation 的 checked `cognition_ordinal`，fixed-budget scheduler 不因 carrier silence/no-request 提前停止或筛掉 row，首个 Shared Recall consumer 才做 legacy request 适配。R2 又关闭 bounded neutral address 断点：current masked partner identity/energy、provenance-resolved identity-only reference 与 explicit relation endpoint 可进入统一图，stable ID 不进入 float feature，graph structural reference 以 exactly-one emission 解析且不做 adapter ranking。

v0.225 已让 selected ThoughtEvent 的 explicit identity provenance 通过 exact `(row,event_id)` lookup 进入 bounded working set；v0.227 又让 ObjectiveEvent 显式 source/target/event relation provenance 经同一 exact lookup 写入 relation slot，v0.228 再复用既有 entity owner 保留 graph candidate target 的 identity-only address，v0.229 在 opt-in schema 保留 neutral candidate result facts，v0.230 再把最多 K 个 distinct strict-prior event token block 接入一次 graph activation，v0.241 又让 explicit relation slot/event/source/target/subject sidecar 沿 candidate/residual/intent/snapshot/event 保持，仍不从 tags 共现推断端点或写 current fact。relation inference 与通用 consumer 仍未实现；也没有通用 `Action + target + bounded arguments` operator、Goal/residual semantics、candidate comparison、A/B autonomous candidate loop 或深链压缩。0.223.0 的 `SUBJECT-NN-WORLD-INTENT` 补了 default-off candidate-compatible target/argument/provenance transport；0.224.0 只增加事实型 pre-mask residual 与 signed energy/raw SHARE control，stable target 仍在 immutable world snapshot 中解析，stale/dead fail-closed，普通 policy 仍掌握 Action/arbitration；因此本节 production chain 的总体门仍然开放。

v0.242 source-first 审查进一步定位一个不依赖 X/Y 语义的 carrier 缺口：ObjectiveItem owner 只在
Action candidate 经过 pre-mask staging 时分配 item identity；有内容但无 Action 的 ordered operation
虽保留 ordinal/trace，却不能在下一 activation 继续寻址。v0.243 已复用同一 owner 完成 default-off
neutral cognition-item persistence：无 Action 只保存 owner-issued identity、parent/ordinal/emission
order 与结构 sidecar，图仍只读既有 `present/feasible/residual/age` 中性字段，失效引用、row drift、
eviction、death/remap 与旧 schema 全部 fail-closed。该切片只关闭 carrier/owner 子问题，不恢复
自然实验，也不声称 Goal、comparison、solver、value 或深链压缩。

## 13. v0.244 source-first：多证据 recall 生命周期是下一通用 owner 缺口

v0.243 只完成了 ObjectiveItem carrier；重新盘点统一图的 recall 入口后发现，R4
`K≤4` token block 的**一次 activation 接线**与**跨 activation evidence 生命周期**是
两个不同问题。当前 `SubjectVMThoughtEventRecallRequest` 每行只有一个
`excluded_event_id`，`SubjectVMCarriedRecallRequest` 只保存上一条 source event，
ordered microstep 只排除上一轮结果；已有 `SubjectVMRecallVisitedSet` 还不是生产 runtime
owner。因此下列通用链不能被宣称已实现：

```text
current fact → strict-prior evidence[0..K-1]
             → next operation → further recall(exact visited/excluded)
```

治理必须先在现有 arena/request/carry/working-set 边界内择一 bounded、default-off、
按 entity/subject 隔离的 lifecycle carrier，冻结 strict-prior、same-tick immutability、
stable identity、row drift、death/remap、expiry、eviction、overflow、checkpoint/clone、
cost 与 legacy schema-equivalence；不得新增第二 memory、Goal/priority/selector/stop、
X/Y operator 或把 request 归零解释为完成。治理完成前自然 X/Y 实验与报告继续 HOLD，
既有窄实现和 recording-only 面板只作 fallback/control/对照。

## 14. v0.245：bounded recall evidence lifecycle 治理落地

本轮选择方案 A，在既有 request/carry 边界实现
`bounded-evidence-lifecycle-next-activation-recall-carry-v1`，不把
`SubjectVMRecallVisitedSet` 升级为第二 runtime owner。carry 按 stable entity/subject
映射复原 row，保存 bounded oldest-to-newest exact event-id history、source tick 与
serial；同一 activation 的全部 selected R4 evidence 可进入下一 operation 的 recall
filter。arena 仍拥有 strict-prior selection，graph emission order 仍只是因果顺序，
history 不进入 neural value/priority/selector。capacity eviction、expiry/drop、owner
remap/death、same-tick/future、tick gap、checkpoint/clone 与 cost 均 runtime-owned，
不确定时 fail-closed；legacy single-exclusion、`K=0`、disabled route/旧 snapshot 保持
等价。该治理只关闭 carrier/lifecycle 缺口，不提升 Goal、comparison、solver、failure
recovery、value 或自然 X/Y 报告资格。

## 15. v0.246：中性 cognition-item 生产路由与 residual 解耦

source-first 复查发现 v0.243 的 `ObjectiveItem` persistence 入口被窄的
`pre_mask_candidate_evaluation`/candidate-residual route 提前门控；关闭该 route 时，
无 Action 的 graph operation 没有 owner-issued 地址。这是通用 carrier 的 owner/route
缺口，不是 Goal、comparison 或 X/Y solver 缺口。现已让同一 ObjectiveItem owner 在
objective-item schema 开启时独立记录合法无 Action operation；pre-mask residual 仍是
独立 default-off Objective-Fact route，二者不互相赋予 value 或优先级语义。same-tick
immutability、sidecar provenance、stale/dead/remap/row-drift/eviction fail-closed 与
窄 fallback/control 全部保持不变；自然 X/Y 报告继续 HOLD。

## 16. v0.247：复合中性 working-set ingress

v0.246 只解除 cognition-item persistence 对 candidate-residual 窄路由的依赖；四种旧
input schema 仍使 entity/relation evidence、candidate-result 与 ObjectiveItem 不能同时
进入一次 activation。v0.247 的 default-off composite schema 复用同一 owner，按
`entity → relation → candidate-result → ObjectiveItem` 拼接既有中性 segments，并保持
stable identity、Action、target、arguments、parent、ordinal、provenance 的 sidecar 边界。
这只是 signal exposure/可识别性机制，不是 Goal、comparison、priority、selector、第二
memory、generic operator 或自然 `X/Y→A→B` 求解；旧 schema、窄实现与报告 HOLD 状态均保留。

## 17. v0.249：addressed recall 跨 tick 生命周期复核

v0.248 让 addressed-operation 的 entity/relation sidecar 到达既有 Shared Recall
consumer，但 source-first 复查发现 carried request 仍只按 owner entity/subject 做 row
remap。target death、subject remap、relation endpoint 清除或 capacity eviction 后，旧
address 若继续参与 recall，会把生命周期失效误当作 signal exposure。

v0.249 在 `SubjectVMRuntime.activate()` 边界复用 immutable
`SubjectVMEntityRelationWorkingSetView` 做中性复核：entity address 必须仍与同一
entity/subject 对匹配，relation address 必须仍有当前 relation event；view 缺失、row drift
或不唯一匹配只置 `address_invalid`，随后 Shared Recall 零选择。没有新增 request 字段、
memory、selector、priority、Goal、comparison 或 generic operator；legacy request、旧
schema、same-tick view immutability 与 `cognition_ordinal` 因果顺序保持不变。该治理只
关闭跨 tick lifecycle/可识别性接缝，不提升 Goal/residual、failure recovery 或自然
`X/Y→A→B` 资格，报告继续 HOLD。

## 18. v0.250：ObjectiveItem target 与 fact 的中性 slot binding

继续审查发现 ObjectiveItem 的 target identity 虽在 sidecar 保存，但旧 neural segment
只给出 residual/fact/age；当 entity A/B 同时存在时，交换 item target 不改变 graph
input，导致组合失败与 exposure 不可区分。新增的 default-off addressed ObjectiveItem
input 只追加当前 entity slot 的 one-hot binding，并要求 `(entity_id, subject_id)` 唯一
匹配；失效或歧义全零。它不把 identity 转成 float、不增加 Goal/comparison/priority/
selector/operator，旧 schema 与自然报告 HOLD 边界保持不变。focused、治理检查与
shared-runtime core FULL 已通过；该组件仍只提供中性输入可识别性，不提升 Goal、solver
或自然 `X/Y→A→B` 资格。

## 19. v0.251：ObjectiveItem parent ancestry 的中性 slot binding

v0.250 关闭 target sidecar 与 neutral item fact 之间的 entity-slot 接缝后，source-first
复查发现 parent ancestry 仍不可见：同一 `present/feasible/residual/age + target-slot`
item 若来自不同 retained parent，graph input 仍完全相同。准入 default-off
`objective-entity-relation-objective-item-ancestry-input-ports-v1`，复用既有 ObjectiveItem
与 working-set owner，在 target segment 后追加逻辑 emission-order item slot 的 parent
one-hot。只对当前 parent identity 的唯一 exact match 置位；parentless、过期、驱逐、死亡、
重映射、row drift 或歧义保持全零。

该 route 仍是结构可识别性，不把 item identity、parent identity、ordinal、Action 或
provenance 转成语义值，也不创建 Goal、completion、priority、winner、comparison、第二
memory 或 ASK/CONTEST/TRANSFER/REPRODUCE operator。旧 schema、checkpoint/clone、disabled
payload、same-tick view、emission order 与生命周期语义保持不变。focused builder/runtime
回归、治理检查与 bounded FULL 通过前，自然 X/Y、OA0 live rerun 与轻量报告继续 HOLD；即使
组件验证通过，也只说明 ancestry exposure，不说明 Goal persistence、candidate comparison、
failure recovery、solver 或深链压缩。

## 20. v0.252：ObjectiveItem candidate context 的中性绑定

v0.251 后，ObjectiveItem 的 target 与 parent slot 已进入图，但 Action identity、bounded
argument coordinates/value 仍是 sidecar。source-first 的最小置换显示：在相同 facts、
target、parent、residual 下改变候选描述，旧 graph input 不变，因而不能把
`candidate(A/B) → prediction/residual` 的不可见性与网络未组合区分开。准入既有
working-set owner 内的 default-off candidate-context schema，在 target/parent segment 后
追加 bounded Action one-hot 与逐 argument coordinate one-hot/value；按 emission order
逐项编码，非法 Action/coordinate 或失效 sidecar 全零。

该机制是 signal exposure/identifiability 组件，不是 Goal、value、comparison、priority、
selector、solver 或 generic Action operator。stable identity、semantic role、ordinal、
provenance 与 lifecycle 仍留 structural sidecar；request 在低成本 cognition 下仍可持续，
`cognition_ordinal`/graph emission order 仍只表达因果顺序。focused、治理检查与 shared
runtime bounded FULL 完成前自然 X/Y、OA0 live rerun 与轻量报告继续 HOLD。

## 21. v0.253：ObjectiveItem relation context 的中性绑定

v0.252 之后，ObjectiveItem 的 facts、target、parent、Action 与 bounded arguments 已可在
opt-in schema 中进入图，但显式 relation provenance 仍只在 candidate/result/operation 与
working-set sidecar 中。source-first 置换表明：只改变 relation event、保持其它 item 字段
不变时，旧 graph input 仍相同，因而 relation-context exposure 缺口与网络未使用 relation
无法区分。

v0.253 在既有 `SubjectVMEntityRelationWorkingSetOwner` 内新增 default-off
`objective-entity-relation-objective-item-relation-context-input-ports-v1`。它复用已有
target/parent/candidate/fact segments，在其后追加 bounded relation-slot one-hot；仅当当前
relation table 中 `(slot,event_id)` 精确匹配时置位，mismatch、stale/dead/remapped/evicted、
越界、空或 ambiguous sidecar 全零。relation event、端点、subject、Action、arguments、
ordinal、parent 与 provenance 仍为 structural sidecar；slot 顺序只表达结构位置，不是
priority、winner、语义类别或 relation inference。

relation clear/eviction 会同步清理绑定 item sidecar，snapshot/clone、旧 schema、disabled
payload、retention、emission order、policy 与 world settlement 保持原语义。该切片只关闭
neutral relation-context 的 exposure/identifiability 接缝，不提供 Goal persistence、residual
relevance/value、candidate comparison、failure recovery、solver、generic operator 或自然
`X/Y→A→B` 资格；自然轨迹、OA0 live rerun 与轻量报告继续 HOLD，已有窄能力继续作为
fallback/control/对照。

## 22. v0.254：ObjectiveItem 来源身份的 source-first 审查

v0.253 后继续沿真实生产链检查来源身份：`_record_objective_item_operations()` 将 graph
operation 写入 ObjectiveItem working-set，而 `commit_internal_thought_events()` 与
`commit_objective_events()` 分别提交 ThoughtEventArena 的 internal/final event ID、token
与 ancestry。当前没有通用 exact ObjectiveItem→ThoughtEvent/latent-operation identity；
相同 facts/target/parent/Action/arguments/relation/residual 的 item 可能对应不同 latent
provenance。

source-neutral 对照已完成：legacy 与全部 opt-in ObjectiveItem features、完整 activation
input 在不同 latent provenance 下保持相同；`as_recall_request()` 也不携带 ObjectiveItem
identity。ThoughtEventArena 可独立按 query 召回，但不能 exact join 回 retained item；已有
ordinary candidate feedback 只覆盖 parent item→final event，no-Action/internal ThoughtEvent
仍无通用 join。因此 generic source identity gap 已确认，但这不是 Goal 或主体失败结论。不得
把 raw token、semantic role、Goal、priority、正确 target/query/Action 或实验答案送入 neural
float，不得新增第二 memory、read-head、selector/comparator、semantic stop 或专用 operator；
bounded carrier 只进入独立设计审查。自然 X/Y、OA0 live rerun 与轻量报告继续 HOLD，详见
`docs/迭代/v0.255_实体ObjectiveItem来源身份generic-carrier准入治理.md`。

## 23. v0.261：E6 per-match lifecycle 组件支持，不恢复催化筛选

v0.261 在既有 E3/E4/E5 owner 之间实现 default-off 的 per-match emission-credit lifecycle
envelope：只有 settlement 已精确匹配的 subset 才能形成 support，下一 activation 必须满足
`staged_tick + 1`、完整 row、`cognition_ordinal` 与 owner identity 校验；overflow、过期、
same-tick、remap 与 stale 引用 fail-closed。该切片只关闭共享 runtime 的 carrier lifetime
owner/identifiability 子问题，不提供参数化 Objective-Fact evaluation context、natural E6
consumption、emission learning 或 Goal/value/comparison/selection。

因此 v0.220 的 natural `missing_context=60`、`matched=0` 仍是当前边界。催化主线要求的
“普通世界客观后果下可识别的 retained feedback learning”与“长期 lifecycle selection
能筛出有用学习结构”仍不能由该组件替代；`TOPO-T0` 与自然实体求解边界继续保持原状。
