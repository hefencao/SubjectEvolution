# Deep prediction shared-recall / latent-state alignment

> **LINE-SCOPED ALIGNMENT AUTHORITY.** Required when the active research line enters deep-prediction / recall work. Legacy target-bound source remains immutable at its old iteration path.

状态：**SUBJECT-NN-R1 ORDERED OPERATION + SUBJECT-NN-R2 ENTITY-RELATION REFERENCE + R4 BOUNDED MULTI-EVIDENCE ACTIVATION COMPONENTS SUPPORTED / ENTITY-LOCAL SOLVING CHAIN OPEN**。本文仍禁止新增语义 Goal/stop owner、planner/Q/rollout 或 hand-named goal coordinate。Goal 与 Desire 都可显化为 graph-produced latent state，却不应被假定具有相同动力学结构；request/operation 的当前权威边界见 `docs/alignment/GOAL_DRIVEN_COGNITION_ALIGNMENT.md`。

## 1. 核心修正：Goal/Desire 不新增 owner，但动力学职责不同

ThoughtEvent token 是 Subject Graph activation 的连续 latent readout。Goal、Desire、中间解、约束或候选状态若形成，都不得被复制成 hand-designed semantic port 或第二 memory owner；但“都能出现在 latent ThoughtEvent”不等于它们结构同一。

当前工作假设是：

1. **Goal** 更接近可寻址、可保持、反复因果回注并在任务完成后衰减的 latent cognitive state；
2. **Desire** 更可能是跨 Goal / 跨 context 的长期分布式吸引偏置，暂时只记录、不实现；
3. predictor / solver / future branch 继续共享同一个 ThoughtEvent recall owner；
4. request 是下一认知操作的低层 ABI，不是 Goal 本身；no-request 也不是已经资格化的 semantic stop。

不得把 Goal/Desire 外推成固定第 N 维语义。它们是否存在必须由 learned graph dynamics、memory/re-entry 和任务因果作用来识别。

## 2. 快速路径与深度路径都需要 recall

PRED-CTX0 已资格化 fast same-tick route：

```text
current fact
-> current-fact address
-> strict-prior ThoughtEvent
-> recalled token + current fact
-> one live graph activation
```

这条路径继续作为快速反应 / shallow mapping substrate。

深度预测不能只依赖这一次 fact-address。目标形态是 branch-neutral 的共享 recall service：

```text
current fact -> R0 fact-addressed recall -> live graph state
                                  |
                                  v
                         predictor / solver state
                                  |
                                  v
                       shared recall request ABI
                                  |
                                  v
                         same ThoughtEvent arena
                                  |
                                  v
                     selected prior token / evidence
```

branch 只产生 query / request / optional coordinate mask 或 latent summary；memory selection 与历史 token ownership 仍归 ThoughtEvent arena。不得让 predictor、solver、relation branch 各自维护独立 memory 网络。

## 3. 深度的第一处真实瓶颈：读取带宽 component 已接线，组合语义仍开放

源码审查确认：ThoughtEvent 已保存完整 continuous token。v0.230 已在不改变 legacy schema 的前提下，把 opt-in R4 的最多 K≤4 个 distinct strict-prior event token block 接到同一次 live activation；每个 block 仍通过动态宽度的 `node_recall_port/node_recall_gate` 进入同一 Subject Graph。该 component 只解决“多事件能否到达图”的 wiring gap，不解决跨事件的 visited/excluded、事实寻址、共同约束或下一 operation 形成。

v0.231 又让已有 pre-mask candidate/residual route 在 ordered microstep 的每个 activation
边界逐步 staging 到下一 activation，并使 natural runner 从 active schema 计算完整 input
width。这只修复 phase/width 暴露，不增加 candidate comparison、Goal、solver 或 semantic
stop；R2 same-tick view 仍 immutable，跨 activation visited/excluded 与
evidence→next-operation 仍是开放 owner 问题。

v0.232 panel 的 `capacity=12` fail-closed 与 `capacity=64` 完成结果只用于界定
ThoughtEvent bounded ancestry 生命周期；不把容量调节、target failure 或零 target-switch
解释成 prediction/recall 能力资格，也不改变 legacy/K=0 边界。

v0.232.0 已在 strict ordered lifecycle 中按 descendant-first 清理 age-expired ancestry，
并由 `validate_internal()` 拒绝 dangling parent、padding 或 child-reference 漂移；
final-only legacy/K=0 路径继续作为 fallback/control。它只关闭共享生命周期 owner 风险，
不改变多事件语义、Goal/residual 并存、candidate comparison 或下一 operation 形成仍开放的边界。

v0.233 的下一 owner 只保留 bounded ObjectiveItem 的 neutral residual/fact 与 exact
continuation address；多个 item 由 emission order 共存，不在 middleware 里排名。v0.235
进一步把 exact item 的 live target sidecar 接入 ordinary candidate，并把 item identity
带入下一 item 的 parent provenance；v0.236 修复了 world-feedback fallback 在构造
residual 时遗漏 parent sidecar 的生命周期接缝。它们为后续 deep prediction/recall 检查
提供内容底物，但不预装 A/B、Goal、query 或 solver。stale、ambiguous、冲突与 row drift
仍 fail-closed，窄 fixture 继续作为 fallback/control；通用 world operator 仍开放。

当前已关闭的最小接线形态是：

```text
K selected strict-prior ThoughtEvents (K≤4, opt-in)
-> flattened bounded token block
-> declared graph recall ports/gates
-> same single live graph activation
```

要求：

- 旧 `single-latest-prior...` 与 `single-fact-addressed...` schema 继续严格 single-path，不修改其冻结语义；
- 新 R4 schema opt-in、bounded、默认关闭；K=0/legacy 仍是单事件；
- 事件选择仍由既有 deterministic rank 完成，不在本门引入 winner/priority/semantic merge；
- 多事件 token ingress 仍使用 `node_recall_port/node_recall_gate`，不引入 goal/desire semantic port；
- cost/accounting 按实际 active paths 计数；
- checkpoint/clone/branch identity 与 bounded parent DAG 保持显式；prediction evidence 目前仍只按 primary event join，等待独立 owner 审查。

## 4. branch-conditioned query：复用已有 token-similarity primitive

项目已有 `bounded-delayed-token-similarity-candidate-v1`：它能从 graph-produced current token 的部分坐标形成 query，并在历史 token 上做 bounded deterministic similarity selection，同时排除 request/control coordinates。

该能力当前位于 post-activation delayed association，不等于 live ThoughtEvent recall；但其 query 数学与治理边界可以复用。

后续 Shared Recall Request 应允许至少两种 query schema：

1. `current-fact-address`：PRED-CTX0 已资格化的 fast R0；
2. `latent-token-address`：predictor / solver / future branch 使用当前 graph token 的部分或完整坐标形成 query。

`request_source` 只能用于 provenance / audit，不得改变 selection semantics。相同 query 在不同 branch source 下必须得到相同 selection。

## 5. prediction failure evidence 与 recall

深度求解需要知道“为什么某个预测在过去失败”，否则 solver 只能无信息地换候选。但不新建 prediction memory。

首选 owner composition：

```text
ThoughtEvent / trace event identity
+ historical prediction snapshot
+ realized Objective-Fact
+ prediction error / physical failure evidence
```

Shared Recall 负责选择历史 event；predictor/solver 按同一 event identity 读取历史 prediction evidence。failure evidence 必须保持 value-neutral，不能硬编码 `ENERGY_TOO_LOW=bad`、`PARTNER_GOOD` 等 ontology。

## 6. feasibility residual 的正确位置

ordinary ParametricPolicy 已拥有 feasibility 物理语义。若为 solver 暴露 `observed / required / signed residual / satisfied`，它只能作为客观约束证据：

```text
candidate currently infeasible
-> objective residual evidence
-> latent thought / recall / solver may react
```

它不是 Goal 存储，不定义 desired state，也不能直接产生 utility。

`SUBJECT-NN-WORLD-INTENT` v0.223.0 只把 graph candidate 的 stable target、bounded
argument values 与 cognition provenance 作为中性 sidecar 送入 ordinary world
intent/settlement；v0.228.0 复用 R2 bounded entity owner 把 candidate target 作为
identity-only address 保留到下一 activation，v0.229.0 又在 opt-in schema 中保留
presence/feasible/signed residual/age 这组 neutral result facts，但不提升为 current fact。
它不把 residual 变成 value，也不提供 request/contest/transfer operator、candidate ranking
或 Goal owner。
stale/dead target 与 active-row drift 必须 fail closed，已有 R3/R5 窄 route 继续只是
default-off control。

## 7. cognitive depth 与 world tick 已分离，但 ordered operation loop 尚未解决

PRED-MS0/MR0 已提供 bounded same-world-tick cognitive microstep 与 per-requesting-row selective execution；PRED-IT0 已提供 intermediate ThoughtEvent persistence/ancestry。因此“能不能在一个 world tick 内多想一步”已经不是主要缺口。

当前缺口不是再定义一个“为什么停止”的 bit，而是：额外 cognition **按什么因果顺序处理哪些持续 Goal/residual/entity/relation item**。PRED-LS0 只证明 request carrier 可被直接 request-contingent consequence 塑形；它不证明 useful cognition-control。后续不得把 `request_token >= threshold` 直接解释成 learned need-to-think，也不得把 `requested=false` 直接解释成 Goal satisfaction。

Goal-driven cognition 应把 continuing request 置于以下因果链中：

```text
latent Goal / unresolved constraint
-> Shared Recall / solver / predictor
-> graph-ordered content-bearing next operation
-> bounded cognition
-> later Action/world consequence
-> delayed credit to Goal formation/re-entry routes
```

低成本 configuration 下 operation/request 通常持续，由 `cognition_ordinal` 与 graph causal emission order 表达优先顺序；fixed cognition budget / world boundary 负责 yield。不得新增数值 priority slots、adapter `argmax` 或 semantic stop。

详见 `GOAL_DRIVEN_COGNITION_ALIGNMENT.md`。

## 8. 当前实现顺序（post-LS0 修正）

已完成的 bounded substrate 保留：RBW0 -> LRQ0 -> PFE0/FEI0 -> QE0 -> QC0/MS0 -> MR0 -> IT0。

当前**不**直接进入“LS0 request -> natural-task reward”的后继实验。`SUBJECT-NN-R0` 先恢复 entity-local production cognition contracts：

1. 明确 Goal 与 feasibility/prediction residual 必须并存；
2. 建立 graph-emission-order-preserving cognition operation carrier，不用 stop/priority sidecar（R1 已支持）；
3. 让 current/provenance-resolved entity 与 relation references 进入 bounded working set（R2 与 v0.225 selected identity-only ingestion 已支持；v0.227 又支持 explicit relation sidecar 的 selected consumer；v0.228 复用同一 owner 保留 graph candidate target address，v0.229 的 opt-in schema 再保留 neutral result facts，v0.241 沿 candidate/residual/intent/snapshot/event 保留 explicit relation sidecar，但 relation inference/operator 仍缺）；
4. 让 prediction 在 feasibility mask 前评估 `Action + target + bounded arguments` 并回传 residual（R3 待准入）；
5. 完整深链成立后，再检查 delayed/process credit 能否把它压缩为浅映射；
6. 只有 concrete owner gap 通过 governance gate 后才准入对应 runtime slice；Desire 继续 parked。

## 9. 非目标

当前不授权：

- 新 Goal/desire owner；
- hand-named goal/desire token coordinate；
- 直接给 request/stop 奖惩的 cognition-control claim；
- planner/Q/action-value/rollout network；
- 每 branch 独立 recall network；
- friend/enemy/trust ontology；
- 把 feasibility residual / prediction error 直接定义为 value；
- Desire 专门实现/实验；
- `TOPO-T0`。

## 14. v0.243：无 Action cognition operation 的中性 carrier 已治理

source-first 审查发现，现有 `ObjectiveItem` owner 只在 graph emission 形成
Action candidate 时分配 item identity。一个有认知内容、但没有 Action candidate 的
ordered operation 虽然保留 `cognition_ordinal`/trace，却没有 owner-issued 的持久地址，
因而不能在下一 activation 与 residual、entity/relation evidence 组成同一 bounded
working set。该缺口属于内容寻址与生命周期 owner，不是 Goal、request、priority 或
solver 语义。

治理只准入既有 owner 的 default-off neutral persistence：每个 emitted operation 至多
产生一个 owner-issued item；无 Action 使用 `Action=-1`、参数 padding 与 neutral
residual=0，parent、ordinal、emission order、target/identity/provenance 保留在结构
sidecar，图仍只看既有 `present/feasible/residual/age` 中性字段。同 tick working-set
view 保持 immutable，新 item 最早下一 activation 可见；stale/dead/remap/expiry/
row-drift/eviction/ambiguous 引用必须 fail-closed。不得新增第二 memory、GoalNetwork、
selector、priority scalar、semantic stop 或 ASK/CONTEST/TRANSFER/REPRODUCE operator。

该 carrier 已通过 focused lifecycle/legacy-equivalence 与 bounded FULL；只关闭
carrier/owner 子问题，不恢复自然实体实验和报告，也不提升 Goal、candidate comparison、
solver、value 或深链压缩资格。已有窄 route、recording-only panel 与 OA0 保留为
fallback/control/对照。

## 10. PRED-RBW0 后 source review：Shared latent-token query

PRED-RBW0 已关闭 selected-token 读取带宽问题；下一真实断点是 branch 如何请求 memory。源码审查确认无需新的 recall network：Stage-3B-2 已有 token cosine / control-coordinate exclusion / deterministic tie-break，ThoughtEvent arena 已有 strict-prior token owner。当前实现把 token-similarity 数学抽为共享 value-neutral primitive，并增加 opt-in branch-neutral request：`requested + partial/full query token + coordinate mask + request_source provenance`。

重要边界：`request_source` 不进入 selection；coordinate mask 不是语义标签；R0 fact-addressed recall 继续独立；Goal/desire 若存在仍属于 graph-produced latent ThoughtEvent state，不新增 Goal owner。PRED-LRQ0 尚未资格化 predictor 自动 query、prediction-failure recursion 或 cognitive microsteps。

## 11. PRED-PFE0 source review：prediction failure evidence 不新增 memory owner

PRED-LRQ0 后的 owner audit 确认 ThoughtEvent / trace / ObjectiveEvent 已共享 action-event identity。prediction settlement 已生成 exact predicted / realized / error，但 prediction owner 只保留 latest error。当前实现因此把 settlement 作为 existing trace event 的 value-neutral sidecar：仅存 commitment identity、predicted 21D 与 clipped error 21D；realized facts 与 physical failure 继续从 trace 既有 raw fields 重建/读取。legacy Shared Recall 仍按一个 selected event join evidence；v0.230 multi-evidence token block 的 primary event join 是显式兼容边界，多个 event 的 prediction-evidence 聚合尚未准入。

这仍不定义 fixed failure/goal coordinate。`failure_reason` 是 ordinary physical execution fact，error coordinate 是 neutral prediction residual；二者都不等于 utility。旧 trace v10 checkpoint 恢复时 sidecar invalid/zero，不伪造历史预测。

## 12. PRED-FEI0 后时序审查：先补 query emission，再谈 microstep

PRED-FEI0 已证明 historical prediction-error residual 能进入同一次当前 graph activation。源码审查确认 zero-delay/phase-ordered fixed-topology computation 可以继续变换该 evidence，最终 ThoughtEvent token 又是在全部 node 执行结束后才投影。因此“单 activation 能不能形成新的 latent query representation”在结构上并未被排除。

真正更前置的 wiring gap 是：LRQ0 Shared Recall selection 在 `execute_activation()` 之前发生，而 `thought_event_recall_request` 当前来自 caller；activation 末尾新形成的 graph token 没有 production-neutral route 自动生成下一 Shared Recall Request。Stage-3B-2 已有 graph-token request-control + token-similarity 先例，但 owner/timing 是 post-world delayed association，不能直接替代 pre-action ThoughtEvent recall。

PRED-QE0 因此只准入 default-off ephemeral `graph token -> Shared Recall Request` adapter；request 作为 activation output 留给未来 consumer，本门不自行消费、不第二次 activation。只有该 emission route 资格化后，如果 same-world-tick deep cognition 的明确 assay 仍需要消费刚生成的 request，才有结构依据审查 bounded cognitive microstep scheduler。

## 13. SUBJECT-NN-R0：从单 query recursion 转为实体寻址求解链

QE0/MS0/IT0 证明了 request carrier、bounded microstep 与 ordered ThoughtEvent identity 的局部机制；R1/R2 又分别补上 fixed-budget ordered operation 与 bounded neutral entity/relation reference。v0.225 已提供 exact selected-event identity-only ingestion，v0.227 又提供 explicit relation sidecar 的 selected consumer，v0.228 再保留 graph candidate target address，v0.229 的 opt-in schema 可保留中性 result facts，v0.230 让 opt-in production loop 一次可读最多 K 个 selected event token block；但 legacy/primary evidence join、relation inference 与通用 parameterized candidate solver 仍不存在。v0.224 的 default-off pre-mask residual/resource exchange 只是普通事实回流与 world control，不是 deep recall 或 Goal owner。`X/Y reproduction -> energy residual -> A -> B` 说明，deep recall 的目标不是简单增加同一 query 的次数，而是让每次 recall/prediction result 改写下一 operation 的结构引用，同时保留原 Goal。

当前最小顺序是：R1 ordered operation carrier（已支持）→ R2 bounded entity/relation references（组件已支持）→ R3 pre-mask candidate/residual prediction → R4 multi-evidence working-set update（v0.230 仅关闭 activation 接线 component，visited/fact-addressed/next-operation 仍开放）→ R5 trajectory-depth compression。详细字段与切片 claim boundary 由 `docs/迭代/v0.201_实体神经认知架构恢复.md` 负责。

其中第一项已由 R1 以 default-off component 关闭：每 activation 一条 operation，successive activation 以 checked ordinal 排序；全 active-row fixed budget 不由 operation silence 截断；Shared Recall 只在 consumer boundary 适配 request。R4 的 v0.225/v0.227 组件已能保留 selected event 的显式 entity/relation provenance，v0.228 又能保留 graph candidate target address，v0.229 可在 opt-in schema 保留 neutral result facts，v0.230 再让最多 K 个 distinct event token block 真正进入同一 activation，但不提供 relation meaning、candidate comparison、跨 chain visited/excluded 或通用 candidate consumer。后四项仍开放。尤其“R1 会继续 activation”或“R4 能读 K 个 event”都不等于 Goal/residual 已并存，也不等于同一 selected event 或 retained target/result 足以完成 A transfer 与 A—B relation 的求解。

v0.248 的 source-first 复查确认，R2 operation address 虽已在 graph 后由 working-set owner
解析，旧 `as_recall_request()` 却没有把该 sidecar 交给 Shared Recall；因此“组合未形成”与
“address exposure 缺失”不可区分。default-off addressed-operation route 只复用同一
ThoughtEvent arena，以 entity tag/relation event ID 做 strict-prior 交集并对无效地址
fail-closed，不添加第二 memory、read head、selector 或 semantic priority。该 route 只关
闭 consumer 可识别性，不提升 Goal/residual、candidate comparison 或自然 X/Y 资格。

## 14. v0.244：多证据 recall 的跨 activation 生命周期尚未闭合

v0.230 的 R4 component 已能在一次 activation 读取最多 `K≤4` 个 distinct
strict-prior ThoughtEvent token，并由同一 arena 记录 parent/provenance；v0.243 又让
没有 Action 的 ordered operation 拥有中性 ObjectiveItem 地址。这两项不能合并解释为
“证据可以跨 activation 继续被使用”。source-first 审查确认：request 每行只有一个
`excluded_event_id`，`SubjectVMCarriedRecallRequest` 只保存上一条 `source_event_id`，
ordered microstep 只临时排除上一轮结果；`SubjectVMRecallVisitedSet` 仍是 helper/test
组件，尚未成为按 entity/subject 隔离、可 checkpoint/clone 的 runtime owner。

当前真实边界是：

```text
current fact → one-activation evidence block → next operation
```

而不是可复用的：

```text
current fact → evidence[0..K-1] → next operation
             → further recall excluding exact consumed ids
```

因此本轮先治理 bounded evidence-lifecycle owner、strict-prior/same-tick 时序、stable
identity/remap/expiry/eviction/overflow 与 legacy schema-equivalence；不引入第二 memory、
Goal/priority/selector/semantic stop 或 X/Y 专用 solver。低成本 request 可持续产生，
emission order 仍只是因果顺序。治理完成前，自然 X/Y 实验与报告保持 HOLD。

## 15. v0.245：request/carry bounded evidence lifecycle 已落地

本轮选择方案 A，而不是把 `SubjectVMRecallVisitedSet` 升级成第二个 runtime owner。新增
default-off `bounded-evidence-lifecycle-next-activation-recall-carry-v1`，在已有
`request/carry` ABI 上携带按 entity/subject 映射的 exact event-id history、`source_tick`
与 `carry_serial`；R4/ordered continuation 传递同一 activation 的全部 selected IDs。
history 只参与 arena 的中性过滤，选择、排序、emission order 与 ordinary policy/world
owner 不变。容量、eviction、expiry/drop、tick-gap、remap/death、checkpoint/clone 与
cost 均由 lifecycle accounting 记录并在不确定时 fail-closed；legacy single-exclusion、
`K=0`、disabled schema 与旧 snapshot 保持等价。该实现只关闭 evidence carrier/lifecycle
子问题，不提升 Goal、solver、failure recovery 或 X/Y 报告资格。

## 16. v0.246：evidence/carrier producer 的路由独立性

跨 activation evidence 能否形成下一 operation，首先要求 graph operation 有稳定的
owner-issued carrier；该 carrier 不应被 candidate residual 的窄 ingress 隐式拥有。v0.246
让 ObjectiveItem persistence 与 pre-mask residual evaluation 分离：无 Action operation
仍保存中性 item 地址，residual route 关闭只意味着没有该类 Objective-Fact，不意味着
operation 被删除。该切片不增加 recall bandwidth、prediction head、selector 或第二 memory，
自然 X/Y 与深链压缩仍未资格化。

## 17. v0.247：复合中性 ingress 只补齐可识别性

source-first 审查进一步发现，single-segment input schema 会把 owner 已保存的
`ObjectiveItem`、candidate-result 与 entity/relation evidence 互相排斥。新增的
default-off composite schema 只复用同一 working-set owner 并拼接三段 neutral facts；它
不引入第二 memory、Goal/selector/comparison、priority、semantic stop 或专用 operator。
因此 composite 使
`persistent item + candidate residual + entity/relation evidence` 可被同一 graph activation
同时看见，但不表示 graph 已比较 candidate、保持 Goal、推断 relation 或完成自然
`X/Y→A→B`。旧 schema 与 fallback/control 继续保留。

v0.249 的跨 tick source-first 复查进一步确认，address transport 的可识别性还依赖当前
working-set 生命周期：carried request 若只按 owner row/subject remap，会在 target death、
subject remap、relation endpoint 清除或 slot eviction 后继续读取旧 address。现在既有
consumer 在 activation 边界复用 immutable view 重新校验 entity/subject 与 relation-event
存在性；缺失、row drift 或不唯一匹配只生成 `address_invalid`，不回退 latest-prior、不
猜测 target。该修复不增加 memory/read-head、process credit、priority、Goal 或 solver，
只让 exposure/owner/identifiability controls 可解释；自然轨迹和轻量报告仍 HOLD。

v0.250 在同一条 source-first 链上补充一个更前置的输入接缝：ObjectiveItem 的 neutral
residual 若没有 target-slot binding，A/B target permutation 对 graph 是不可见的，不能
判断后续 recall/operation 是否真正消费了对应实体。新增 route 只把当前 view 中唯一
target entity 的 slot 以 one-hot 送入既有 item segment；不新增 memory/read-head、Goal、
priority、comparison 或 deep-recall operator，失效地址保持全零。
focused、治理检查与 shared-runtime core FULL 已通过；该结果只关闭中性输入可识别性接缝，
不提升 Goal、solver 或自然 `X/Y→A→B` 资格。

v0.251 继续 source-first 检查同一 bounded item carrier：target slot 可见后，parent
ancestry 仍只留在 sidecar，使同一 neutral residual 在不同 chain 上对 graph 不可识别。
新增 default-off ancestry input 只在 target segment 后暴露 exact retained parent 的
logical item-slot one-hot；它不是第二 memory、read-head、visited set、priority 或
candidate comparison。parent 无法唯一匹配时全零，旧 schema/legacy/fallback 保持等价；
该组件仅关闭 ancestry exposure，不能外推 Goal relevance、multi-step solving 或 trajectory
compression，报告继续 HOLD。

v0.252 再沿该 carrier 检查 candidate context：Action identity 与 argument
coordinate/value 若继续只在 sidecar，则相同 residual/target/parent 的候选无法被 latent
prediction context 区分。candidate-context schema 复用现有 owner，在 target/parent 后
追加 bounded Action one-hot 和 per-argument coordinate/value；它不增加 recall memory、
read-head、semantic query、selector 或 comparison，非法/过期/歧义输入全零。该切片只解除
候选描述的 graph exposure seam，不把 Action 语义或 residual 变成 value，也不证明深链召回、
failure recovery 或浅映射压缩。

v0.253 继续检查 relation sidecar 是否真正能进入 ObjectiveItem 的 latent context。不同
explicit relation event 在旧 schema 下产生相同 facts/target/parent/candidate input，因此
还不能判断是 relation exposure 缺失还是后续网络没有组合 relation。治理复用既有 bounded
entity/relation working-set owner，在 target/parent/candidate 段之后追加 default-off
relation-slot one-hot；只接受当前 `(slot,event_id)` exact match，stale/dead/remapped/
evicted、mismatch、越界、空或 ambiguous 绑定全零。

该 one-hot 是结构地址，不是 relation priority、endpoint 类别、支持度或价值；relation event
identity、endpoint、subject、ordinal 与 provenance 仍是 sidecar。clear/eviction 同步清理
item binding，旧 schema、snapshot/clone、legacy recall 与 emission order 不变。它只关闭
latent input 的 relation-context 可识别性接缝，不创造第二 memory、read-head、relation
inference、Goal、comparison 或 solver；自然 `X/Y→A→B`、OA0 live rerun 与轻量报告继续 HOLD。

v0.254/v0.255 的 P1 source-first 对照确认 latent provenance 与 ObjectiveItem 不能 generic
重入对齐。`_record_objective_item_operations()` 先写 bounded item owner，ThoughtEvent 的
internal/final event ID、token、parent DAG 随后由既有 arena commit；legacy 与全部 opt-in item
features、完整 activation input 以及 Shared Recall request 都无法区分仅 provenance 不同的
item。ordinary candidate feedback 只覆盖 parent item→final event，no-Action/internal 路径仍
缺 exact join。不能把 raw token 直接变成 ObjectiveItem neural feature，也不能从 ordinal、
emission sequence、row 或 residual 猜来源；后续只按 `v0.255` 设计 bounded structural
provenance carrier。该审查不授权 Goal、selector、第二 memory、semantic stop 或 X/Y 专用
operator。

## v0.261：E6 per-match carrier lifetime 仍是中性 transport

v0.261 在既有 E3/E4/E5 owner 之间加入 default-off 的 per-match emission-credit lifecycle
envelope。它只保留 settlement 已精确匹配的 subset，并在下一 activation 以
`staged_tick + 1`、row、`cognition_ordinal` 与 owner identity 做 fail-closed 校验；source
event ID、serial 与 owner identity 仍是 structural sidecar。该 envelope 让跨 activation 的
credit carrier 生命周期可审计，但不增加 recall memory、Goal channel、prediction
comparison、candidate selector 或 current Objective-Fact evaluation context；`matched=0`
natural probe 仍不能改写为 exposure 或 learning 证据。
