# Prediction context alignment

> **LINE-SCOPED ALIGNMENT AUTHORITY.** Required when the active research line enters prediction-context work. Legacy target-bound source remains immutable at its old iteration path.

状态：**SUBJECT-NN-R1 ORDERED CARRIER + SUBJECT-NN-R2 NEUTRAL ENTITY-RELATION CONTEXT COMPONENT SUPPORTED / PARAMETERIZED CANDIDATE CONTEXT GAP ACTIVE**。本文不把 reference component 外推为完整 candidate context，也不预授权新的 formal experiment。

## 1. 背景与重新定位

PRED-OW0 / PRED-OE0 已分别关闭 production prediction commitment wiring 与三个直接 actor-local consequence coordinate 的重复 ordinary experience learning。当前未解释问题不应再概括为“预测器只能一步，因此必须增加多 horizon rollout”。更准确的拆分是：

1. **prediction input state 是否足够长**：历史信息是否能通过既有 ThoughtEvent / retained graph state 在当前事实出现时，于同一 tick 进入 prediction context；
2. **prediction input / target facts 是否足够广**：actor-external、interaction、target/entity-addressed 的客观后果是否存在 value-neutral 暴露；
3. **关系状态是否仍被硬编码低维字段限制**：是否需要把关系表示迁移为统一拓扑上的可寻址局部状态，而不是增加预设 `friend/enemy/trust` 语义；
4. **不同 Objective-Fact coordinate 的数值尺度是否由 ingress adapter 正确处理**，而不是让 prediction/value 层用同一 raw physical scale 承担归一化职责。

因此当前首选方向是**扩大 prediction context 的状态充分性**，不是先扩大 prediction head 的 horizon/深度/参数规模。

## 2. “长”优先由 memory state 提供，不保存事实时间窗

不采用以下固定历史窗口作为默认长期预测方案：

```text
fact[t], fact[t-1], ..., fact[t-k] -> prediction
```

较长期历史继续由统一 ThoughtEvent arena、retained graph state 与未来允许的 bounded recall/read-head 承载。目标形态是：

```text
current fact
    -> same-tick bounded recall query
    -> recalled prior ThoughtEvent(s)

current fact + recalled prior state + retained graph state
    -> prediction / thought / Action computation
```

形式上，prediction 仍可保持局部 consequence readout：

\[
\hat F = P(C_t, A_t),\qquad
C_t = \Phi(F_t, M(F_t), H_t, R_t)
\]

其中 `F_t` 是当前事实，`M(F_t)` 是由当前事实触发的 bounded prior-memory recall，`H_t` 是 retained internal state，`R_t` 是与当前可寻址实体/交互有关的关系局部状态。是否能由这种局部学习在长 tick / 生命周期筛选下形成长程有效行为属于后续能力问题；不得把“局部 predictor”自动写成“显式预测未来 k tick”。

## 3. same-tick recall 的时序合同

当前长期合同已经要求 recall 只能读取 strict-prior ThoughtEvent。下一审查要进一步确认 **query 是否真正由 current fact 在本 tick 先产生**。目标时序是：

```text
sense / current Objective or sensory fact
-> neutral fact adapter
-> bounded recall query/read over strict-prior memory
-> prediction-context assembly
-> ordinary Subject Graph activation / prediction / thought / Action potential
-> ordinary policy arbitration
-> final Action
-> prediction commitment
-> world mutation
```

必须避免两种错误：

1. **一 tick 等待**：本 tick current fact 先完成整轮 thought/action，产生 recall token，直到下一 tick prediction 才能使用该 recall；
2. **future leakage**：prediction 读取本 tick Action/world result 之后才产生的新 ThoughtEvent 或结果附件。

如果现有 runtime 已在同 tick 实现 observation-driven Phase-A query + Phase-B activation，应复用而不是新建 memory owner；如果当前仅为无 query 的 `latest strict-prior` bootstrap，则下一实现应优先扩 addressing/ingress，而不是创建多步 predictor。

## 4. “广”允许 value-neutral relational Objective Facts

Objective-Fact 与 value 已经解耦，因此“有关系实体参与的事实”本身不再因为可能涉及社会关系而禁止。允许的事实必须仍然是客观、可审计、value-neutral 的，例如：

```text
source_entity = A
target_entity = B
A resource0 delta = -2
B resource0 delta = +2
transfer amount = 2
signal source/target/event identity
attack source/target/event identity
offspring emergence / parent linkage
```

禁止直接把下列人工语义作为 Objective-Fact/value 输入：

```text
friend=...
enemy=...
trust=...
important-person=...
```

`entity identity / source / target / interaction` 只允许作为**可寻址客观结构**；主体对这些结构形成何种关系意义，必须由统一 Subject Graph / memory / selection 学得。

## 5. 关系表示方向：shared operator + edge-local relational state

现有硬编码低维 relationship 表示需要 source audit。若其维度/语义限制 prediction context，首选设计方向不是“一条关系一套独立网络”，而是：

```text
shared relational computation substrate
        +
addressable edge-local state R(A,B)
        +
relation-specific memory references / provenance
```

即共享计算规则处理不同实体关系，局部边/子图保存 A-B 特有的动态状态。该状态不预定义为 trust/hostility 等人类语义。

为解决 latent relation “不可解释”问题，优先要求 **causal/provenance interpretability**，而不是给 latent coordinate 人工命名：

- 哪些 ObjectiveEvent / ThoughtEvent / SignalEvent / transfer / conflict 更新了 `R(A,B)`；
- 哪些历史 memory address 被当前关系 read 使用；
- relation-local state 对 prediction / recall / Action potential 的贡献；
- 不同 update owner 对同一 relation-local learned delta 的贡献。

是否真的需要新的 relation-local substrate 必须由现有硬编码关系无法解释的 source observation 打开；在 source audit 前保持 `HYPOTHESIS_ONLY`。

## 6. Fact Adapter ownership：尺度转换不是 value

不同 Objective-Fact coordinate 的 raw physical scale 不应由 prediction/value 层隐式承担。目标 ownership：

```text
raw Objective-Fact (审计权威、保留物理单位)
        -> coordinate-local neutral Fact Adapter
        -> normalized neural fact channel
        -> Subject Graph / prediction learning
```

首版 adapter 只允许：

- 单位转换；
- coordinate-local scale normalization；
- 单调 bounded compression / clipping；
- missing/present indicator；
- sign-preserving transform（对有方向的 delta）。

不得：

- 根据“好/坏”放大某坐标；
- 把 resource/energy/fertility 等坐标预先加权成 scalar utility；
- 在 adapter 内做跨 coordinate value-like mixing；
- 根据 relation semantic label 改 scale。

因此后续若观察到 21D prediction 的 clip/update imbalance，应先审计 adapter 的 per-coordinate scale、error RMS、clip-hit ratio 与 update magnitude，再讨论 predictor capacity。

## 6.1 PRED-CTX0 后的深度预测修正

PRED-CTX0 证明 current fact 可以在同一 live activation 前选择相关 strict-prior ThoughtEvent，但它只解决“选哪条 memory”的 fast-path addressing，不等于深度预测已经具备。v0.230 已把 opt-in R4 的 K≤4 distinct event token block 接到同一 live activation，但这只是读取带宽 component，不提供 candidate comparison 或多事件 prediction-evidence join。后续架构修正见 `docs/alignment/DEEP_PREDICTION_RECALL_LATENT_ALIGNMENT.md`。关键修正是：goal/desire 若已存在于 graph-produced ThoughtEvent token，应继续作为 latent thought state 保存，不新增 Goal owner；当前更直接的 source gap 是跨 activation visited/excluded、事实寻址与 predictor/solver 对同一 ThoughtEvent arena 的 branch-conditioned latent query。

## 6.2 SUBJECT-NN-R0：context 必须包含 candidate binding

`X/Y reproduction -> X.energy residual -> candidate(A) -> candidate(B)` 暴露出比 prediction horizon 更前置的 context gap：v0.225 已把 selected event 的 explicit identity provenance 通过 exact event lookup 写回 bounded working set，v0.227 又把显式 source/target/event relation provenance 经同一 exact event lookup 写入 relation working-set slot；v0.228 再把 graph-emitted candidate target 作为 identity-only address 保留到下一 activation，v0.229 的 opt-in schema 进一步保留 presence/feasible/signed residual/age 事实，但不写 current fact。v0.241 又让显式 relation slot/event/source/target/endpoint-subject sidecar 沿 candidate、residual、ordinary intent 与 ObjectiveEvent snapshot 保持，且旧半配对 target provenance 按 unavailable 兼容；这些仍是 structural provenance，不是 relation inference、candidate comparison/operator。0.223.0 已让 candidate-compatible proposal 以 stable entity/target identity、bounded argument values 与 ordinal provenance 进入 ordinary intent/settlement transport；0.224.0 的 pre-mask residual 与 signed SHARE 仅是 default-off factual/control path，仍不是 candidate ranking 或 target-specific selector。

因此 prediction context 的最小结构不再只是 `F_t + M(F_t) + H_t`，还必须携带 bounded candidate binding：

```text
C_t + Action + target_entity_reference + bounded argument coordinates
-> predicted Objective-Fact + feasibility evidence + residual
```

这些引用是 value-neutral objective addresses，不是 friend/enemy/trust 或 correct-target label。prediction 必须能评估尚被 ordinary executor 判为 infeasible 的 intent；最终 feasibility mask 与 sampling authority仍归 policy/world owner。

v0.248 进一步治理 operation consumer seam：graph operation 已解析的 entity/relation
structural address 在旧 request adapter 中会被丢弃，不能据此判定网络不会组合地址。新增
default-off addressed-operation schema 只让 Shared Recall 复用已有 `event_entity_tags`
与 `event_relation_ids` 做 strict-prior provenance 交集；entity/relation 同时存在时取交集，
ambiguous/stale/unresolved fail-closed。该修正不增加 selector、priority、Goal、value
或 operator，也不把 A/B 变成 correct target；自然 X/Y 与报告继续 HOLD。

R1 保存 successive activation 的 operation 顺序，并让 cognition 在 fixed budget 内不因 no-request 终止。R2 已扩大 `C_t` 的中立结构部分：current masked partner identity/energy 与 provenance-resolved entity/relation reference 可进入 bounded working set，stable identity 只作 sidecar；operation 可从 graph structural emission 解析 exactly-one reference。v0.225 的 world/ThoughtEvent owner 已提供 exact selected-event identity-only ingestion 与 ordinary ObjectiveEvent target provenance sidecar；v0.227 又补齐 explicit relation sidecar 的 selected consumer，v0.228 则复用同一 bounded entity owner 保留 graph candidate target address，v0.229 的 opt-in schema 再保留中性 result facts，v0.230 再让最多 K 个 distinct strict-prior token block 进入同一 activation，但不从 tag 共现推断端点，也不把 target 变成 current fact。0.223.0 的 world owner 已提供最小 candidate transport；0.224.0 只增加 default-off pre-mask supply/demand residual 与 signed SHARE resource control。它不把 A/B 写成 correct target，也不提供 Action candidate consumer、relation inference、candidate comparison 或 Goal/residual persistence。因此下一 source-first 审查是让 prediction/solver 自然形成可比较的 candidate facts，而不是再造 relation/value owner。

v0.231 的 phase 修复使 `candidate → ordinary residual → next activation` 在 ordered
microstep 内不再被 loop 末端 staging 截断；中间记录仍是 observer-only，不能成为比较器或
priority。自然 substrate 的随机 graph 也按 active schema 暴露完整 input width，因此
candidate-result/R4 segment 确实可作为普通 graph input；same-tick working-set 仍 immutable，
不借此引入 Goal 或多候选排序 owner。

v0.232 panel 的 capacity preflight 只校验 ThoughtEvent parent ancestry 在固定 retention
窗口内不会让观察 runner 假报主体失败；它不为 candidate comparison、Goal/residual 并存或
natural `X/Y→A→B` 提供额外语义。

v0.232.0 又把 strict ordered ancestry 的 age eviction 改为 descendant-first fail-closed
级联，并在 arena 内验证 parent identity 与 child-reference 计数；final-only T1–T8
fallback/control 的历史字节语义不变。该生命周期修复不改变 prediction context 的中性边界，
也不产生 Goal、candidate comparison 或 relation operator。

v0.233 的 ObjectiveItem 设计补的是有界内容寻址与生命周期，不是 prediction selector：
item 的 stable identity/parent/ordinal 只做 structural join，graph-visible 部分保持中性
fact/residual/age。v0.235 的 continuation consumer 把 exact live target sidecar 复用为
ordinary candidate address，并把 exact identity 写入下一 item parent；v0.236 又修复了
world-feedback fallback 遗漏 parent sidecar 的接缝。它们必须服从 strict-prior 与
world-boundary 时序，不能把未来结果、正确 target 或 observer classification 送回当前
prediction；通用 world operator 仍需单独 source-first admission。

## 7. 下一 source-first 审查顺序

在新增实验或机制前，依次回答：

1. **现有 recall 时序**：是否已经是 current observation -> same-tick strict-prior recall -> full activation；如果不是，缺的是 query/addressing 还是 phase wiring？
2. **现有 relation owner**：R2 structural reference 与 v0.227 selected relation sidecar consumer 已可寻址哪些 ordinary event/endpoint；哪些 relation-local state、relation inference 与 operator 仍不存在？
3. **现有 Objective-Fact / adapter**：actor-external target/source facts 是否已存在但未进 prediction；21D scale normalization 是否已有 owner？
4. **现有 prediction ingress**：prediction readout 能否直接消费 current fact + recalled state + relation-addressed carrier，还是 source representation 在进入 terminal prediction node 前被丢失？
5. 只有确认现有 owner 不能解释具体 observation 后，才允许提出新的 candidate/residual 或 recall-ingestion mechanism，并填写 governance `new_mechanism_gate`。

## 8. 当前非目标

本设计对齐不授权：

- 固定多 horizon prediction heads；
- rollout/planner/Q/action-value owner；
- general reward/value owner；
- 人工 friend/enemy/trust ontology；
- 将 learned lifetime delta 直接 Lamarckian 继承；
- 为提高指标过滤普通 Action；
- `TOPO-T0`。

原始 ThoughtEvent 分层归因物理显化目标继续保留。prediction/context work 的目的之一正是让 historical ThoughtEvent / memory 能在正确时序成为行为与归因链的真实内部输入，而不是让 prediction/value/control chain 成为独立终点。

## 9. v0.243：candidate context 之前的无 Action item 地址缺口

`C_t + Action + target + arguments` 不是所有 cognition operation 的前提。source-first
审查发现，一条 graph-emitted operation 可能有内容和 ordinal，但没有唯一 Action
candidate；当前 owner 仅为 candidate 路径分配 `ObjectiveItem`，所以该 operation 的
parent/continuation 无法跨 activation 与 residual、entity/relation evidence 共存。这
是 prediction context 的 carrier/lifecycle 缺口，不应通过预置 Action、target、Goal
或 comparison 修补。v0.243 已在既有 owner 内完成 default-off 的最小 persistence，未改变
candidate context 或 prediction semantics。

最小治理协议仍沿用现有 bounded owner：无 Action item 以 `Action=-1`、参数 padding、
neutral residual=0 表示，identity、parent、ordinal、emission order、target 与
provenance 全留在 structural sidecar；神经输入只暴露既有中性 `present/feasible/
residual/age`。同一 tick 的 working-set snapshot 不因写入改变，下一 activation 才可
读取；失效 identity、row drift、death/remap、expiry、eviction 与 ambiguity 一律
fail-closed。该 carrier 只保证内容可寻址，不提供 prediction comparison、Goal
semantics、value、selector 或 generic operator；该实现不恢复自然 X/Y 实验/报告，后续仍须
另行验证 Goal/residual、candidate comparison 与通用 operator。

## 10. v0.244：prediction context 的跨 activation evidence carrier 仍有缺口

v0.243 只解决了无 Action operation 的 `ObjectiveItem` 地址，不解决 R4 evidence
在下一 activation 的 visited/excluded 生命周期。当前多证据 token block 可以进入本次
activation，但 request/carry 每行只保留一个 exclusion/source event，ordered microstep
只排除上一轮 recalled event；因此 `current fact + evidence[0..K-1]` 不能稳定形成下一
operation 的可复用 recall context。

下一步只允许在现有 arena、request/carry 与 working-set owner 上治理一个 bounded、
default-off、identity-safe 的 lifecycle carrier：current fact 必须在本 tick 先产生
query，selection 只读 strict-prior，刚提交的 ThoughtEvent 不得回读，下一 activation
才消费 carry；entity/subject remap、row drift、death、expiry、eviction、overflow 与
tick gap 必须 exact 或 fail-closed。不得以 candidate selector、Goal/priority/semantic
stop、第二 memory 或 X/Y operator 填补该缺口；治理完成前自然 X/Y 报告继续 HOLD。

v0.245 已选择并实现 request/carry 方案：bounded lifecycle carry 保存 stable owner
identity、source tick/serial 与 oldest-to-newest exact event-id history，R4/ordered
continuation 将全部 selected IDs 传递到下一 activation。history 是地址过滤而不是
prediction/value/selector；容量 eviction、expiry/drop、owner mismatch、future tick、
checkpoint/clone 与 cost 均有 runtime-owned 记录，legacy route/旧 snapshot 保持等价。
这只使 evidence carrier 可复用，不使 prediction 能比较 candidate、形成 Goal relevance
或完成自然 X/Y 求解；报告仍保持 HOLD。

## 11. v0.246：candidate residual 不是 cognition-item 的生产前提

ObjectiveItem 的 neutral input 只是统一图可消费的 bounded carrier。source-first 复查确认
其 producer 不应依赖 pre-mask candidate-residual ingress：当窄 residual route 关闭时，
无 Action operation 仍需获得 owner-issued item，图只看到既有中性字段，不能从 route
关闭推断“没有 cognition”。v0.246 已在生产适配器解耦两条入口；candidate feasibility、
residual、policy mask 与 ordinary world settlement 保持原 owner，旧 schema 和窄 control
继续等价，后续自然实验仍待治理完成后再评估。

## 12. v0.247：中性 candidate/result 与 cognition item 必须可同时暴露

v0.246 解决的是 ObjectiveItem producer 不应依赖窄 residual route；继续 source-first
复查发现四种 graph input schema 仍互斥，导致同一 working-set owner 虽能分别保存
entity/relation evidence、candidate-result fact 与 neutral cognition item，却不能在同一
activation 共同暴露。v0.247 只增加 default-off composite schema，按
`base → entity → relation → candidate-result → ObjectiveItem` 拼接既有 segments，并由
同一 width/name builder 计算合同。stable identity、Action、target、arguments、parent、
ordinal 与 provenance 仍是 sidecar；中性 residual 不变成 value，也不增加比较、winner、
priority、selector、Goal、semantic stop 或 generic operator。旧 schema、checkpoint/clone、
disabled payload 和 same-tick/fail-closed 生命周期语义保持等价；自然 X/Y 报告继续 HOLD。

v0.249 又关闭 carried addressed request 的通用生命周期接缝：跨 tick consumer 在当前
working-set view 中重新校验 entity/subject 与 relation-event address；target death、
subject remap、relation 清除/驱逐、row drift 或 view 缺失不再被当作可寻址 evidence，而是
保持 `address_invalid` 并产生零 recall。该复核复用既有 owner，不把 identity 转成 neural
float，不新增 prediction memory、selector、Goal 或 semantic stop；legacy request/schema
保持兼容，OA0 live rerun、自然 X/Y 与轻量报告继续 HOLD。

v0.250 的 source-first 复查又发现，ObjectiveItem target sidecar 与 neutral residual
segment 之间缺少 graph-visible binding：同一 row 的 entity A/B 置换可产生完全相同的
输入。default-off target-address input 只追加当前 working-set entity slot one-hot，
以 `(entity_id, subject_id)` 的唯一匹配为条件；stable identity、Action、parent、ordinal
与 provenance 仍留在 sidecar，stale/dead/remap/ambiguous 全零。该机制只补 context
identifiability，不提供 prediction comparison、Goal relevance、selector 或 operator。
focused、治理检查与 shared-runtime core FULL 已通过；自然 X/Y、OA0 live rerun 与轻量
报告仍 HOLD。

v0.251 沿同一 prediction-context seam 发现，ObjectiveItem parent identity 虽由 owner
保存，却没有进入 graph-visible input；因此不同 cognition ancestry 的相同 neutral item
facts 与 target slot 不能被区分。新增 ancestry schema 只追加当前 retained logical
emission-order item slot 的 parent one-hot，并对 parentless/stale/dead/remapped/evicted/
ambiguous identity fail-closed。它不新增 recall memory、read-head、Goal、priority、
comparison、selector 或 operator，也不把 parent 命中解释为 prediction evidence 或正确
步骤；旧 schema 与自然 X/Y/OA0 HOLD 边界保持不变。

v0.252 继续审查 prediction context 的同一输入边界：ObjectiveItem 的 Action identity 与
bounded argument coordinate/value 仍未进入 graph-visible segment，使同一 residual、target
与 parent 下的候选置换不可识别。新增 candidate-context schema 只追加 bounded Action
one-hot、逐 argument coordinate one-hot 与 clipped value；按 retained logical emission
order 对齐，invalid/越界字段全零。该段描述候选上下文而不描述正确候选，不产生 comparison、
winner、value、priority 或 failure recovery，也不改变 prediction owner、Action policy、
request 生命周期或旧 schema。它只让后续 prediction/feasibility 组合具备可识别输入，不能
外推网络已经学会该组合。

v0.253 沿同一 prediction-context carrier 检查 relation provenance：candidate/result/operation
已携带 explicit relation event，但在 facts、target、parent、Action 与 arguments 相同的
情况下，旧 ObjectiveItem 输入无法区分不同 relation。新增 default-off relation-context
segment，在既有 candidate-context 后追加 relation-slot one-hot；只有当前 relation table
的 `(slot,event_id)` 精确匹配才置位，event mismatch、stale/dead/remapped/evicted、越界或
ambiguous sidecar 全零。slot 顺序只表达结构地址，不是 priority、相似度、winner 或 relation
语义；event/endpoint/subject/provenance 仍留在 structural sidecar。

该 route 复用既有 working-set owner，并在 relation clear/eviction 时清理 item binding；它
不新增 recall memory、read-head、query、selector、comparison、Goal、value 或通用 Action
consumer，也不把 relation endpoint 从共现推断出来。旧 schema、snapshot/clone、legacy 与
fallback/control 保持等价；本轮只治理 neutral relation-context 可识别性，不能据此宣称
prediction composition、failure recovery、深链压缩或自然 `X/Y→A→B`，自然实验与轻量报告
继续 HOLD。

v0.254/v0.255 source-first 对照已完成：ObjectiveItem working-set 写入与 ThoughtEventArena 的
internal/final commit 分属不同调用链；legacy、target/parent/candidate/relation opt-in 与完整
prediction input 在不同 latent provenance 下均不变，Shared Recall request 也没有
ObjectiveItem identity。已有 recall、retained state 与 operation sidecar 因而不能提供 generic
item→source exact join；ordinary parent→final feedback 只覆盖 candidate 例外。不得把 raw token、
Goal、正确 query/target/Action、priority 或实验答案直接回灌 prediction ports。后续仅可按
`v0.255` 设计 bounded structural carrier；旧 schema、checkpoint/clone、request lifecycle 与
legacy/fallback/control 保持不变，报告继续 HOLD。

## v0.261：E6 carrier lifetime 是 transport 合同，不是 prediction context

v0.261 的 default-off per-match E6 envelope 只保留 settlement 已匹配的 E3 eligibility
subset，并按 staged tick、ordinal、row 与 owner identity 在下一 activation fail-closed
消费。它没有增加 current Objective-Fact channel、coordinate-local adapter、prediction
comparison 或 candidate selector；source event ID 仍是 structural sidecar。因此该组件只让
后续 prediction/credit 审查拥有可复用的 lifetime boundary，不能把 `matched=0` natural probe
改写成 prediction exposure 或 learning 证据。
