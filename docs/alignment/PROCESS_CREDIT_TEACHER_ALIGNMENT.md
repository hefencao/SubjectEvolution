# 多来源过程评价与逐认知信用对齐

> **研究线级长期对齐权威。规范语言：中文。** PRED / Goal-driven cognition 在 PRED-GOAL-R0 之后必须读取本文。本文规定 request、prediction、Goal/subgoal update 与其它 ThoughtEvent 如何获得训练 credit；不新增永久 `TeacherNetwork`、语义化 reward port 或 Goal/Q owner。代码标识、协议字段和任务标签保持原文。

状态：**PRED-PC0 + PRED-GOAL-PC1 DEVELOPMENT-SUPPORTED / PRED-OA0 OBJECTIVE-ASSESSOR DEVELOPMENT-SUPPORTED BOUNDED / SUBJECT-NN-R1 ORDERED CARRIER + SUBJECT-NN-R2 ENTITY-RELATION REFERENCES SUPPORTED / TRUE TRAJECTORY CREDIT OPEN**。

## 1. 为什么复杂 cognition 不能主要依赖 terminal-only credit

PRED-LS0 只证明：在 study fixture 直接把 `request -> +Resource0/-Resource0` 写成可见 context 后，已有 request carrier 可以被 local eligibility + delayed feedback plasticity 改变。这是有用的 mechanism evidence，但它并不代表复杂学习，因为实验本身已经知道“这个 request 应不应该被强化”。

对于多步骤 cognition trajectory，单一、远端的 terminal consequence 会把 request choice、prediction quality、intermediate constraint update、Goal maintenance 与 branch selection 混在一起。禁止把主要解决方案退化为：

- 无限延长一个 eligibility trace；
- 用单一 terminal scalar 沿 ThoughtEvent DAG 全量回溯；
- 直接奖励某个 request/stop bit。

优先边界是 **process assessment**：对真正获得证据的 cognition step 逐步评分；terminal outcome 用于校准整个 trajectory 与 assessor，而不是充当唯一 teacher。

## 2. Teacher 是 assessor 角色/协议，不是一个永久中心网络

不准入 `TeacherNetwork`、永久 centralized critic、semantic reward owner 或固定 Goal/Q owner。

process assessment 可来自多种来源：

1. **objective/world evidence**：realized physical fact、prediction settlement、constraint satisfaction 等可以直接核验的客观证据；
2. **other entities / propagated knowledge**：其它实体或传播知识提供的 process evidence，必须保留 source identity，并允许以后由事实校准其可靠性；
3. **self-assessment**：主体自己的 graph 可以成为 assessor，但优先要求与被评价步骤存在时间分离、路径分离或证据分离；
4. **manual / task-specific teacher middleware**：训练期脚手架，用于先证明 process-credit substrate 与可识别实验；它不是最终智慧来源。

人工 teacher 的长期角色应逐渐退化为**评价运输、身份绑定与审计中间件**；真正的 process evidence 应逐步由 objective evidence、其它实体/知识和 self-teacher 承担。

## 3. 必须保留 provenance、confidence 与 horizon，不能把所有 teacher 压成一个权威 scalar

一个 process-assessment record 至少应能表达：

- target subject/entity；
- target cognition identity，通常是 ThoughtEvent identity + cognition ordinal；request/prediction 还要声明 assessed aspect；
- assessor source kind，以及需要时的 assessor subject/source identity；
- bounded score vector 或 task-specific assessment payload；
- evidence/confidence weight；该值是证据强度，不保证 teacher 一定正确；
- assessment tick 与 evaluation horizon/delay；
- 可选 evidence/provenance event identity。

不同来源必须保持可区分。比如 social/knowledge source 的 confidence=`0.8` 不能静默转换成与 deterministic physical check 完全相同的 authority。teacher/source reliability 本身可以由后来 evidence 学习。

## 4. 当前已经可以复用的 substrate

源码审查确认以下 owner 已存在：

- `SubjectVMThoughtEventArena` 提供 immutable event ID、tick、cognition ordinal 与 parent DAG metadata；
- PRED-IT0 使 same-tick internal ThoughtEvent 具有独立 identity/order，可逐 cognition step 寻址；
- prediction settlement 保存 predicted / realized / error evidence，并绑定 trace event identity，天然可作为 time-separated self-supervision；
- `KnowledgeVerificationCreditAudit` 已记录 `source_subject_id`、signed prediction quality、evidence/confidence 与 delay，并可影响 social trust，说明“其它实体作为 teacher，同时 teacher 自己也被后来事实校准”已有机制基础；
- existing feedback plasticity 能利用 local eligibility 与 routed feedback 改变 graph parameter，不需要 Q/planner owner；
- PRED-PC0 新增并资格化了 bounded、default-off 的 **identity-bound step-local process-credit carrier**，可把 assessor score 精确绑定到某个 cognition step，而无需保存完整 graph execution/state。

因此下一步应复用这些 owner，而不是新增 teacher memory、critic 或 reward network。

## 5. PRED-PC0 已关闭的 addressability 缺口

普通 local eligibility 是每个 subject 的 bounded node/edge carrier state。连续 activation/microstep 会累计或刷新同一 carrier，因此它适合 distributed delayed learning，却不天然提供“request step #2 与 prediction step #3 分别赚到了哪份 score”的精确训练地址。

PRED-PC0 已验证一个最小、训练侧、default-off 的 step-local snapshot/assessment route：

- score 可以绑定到 exact cognition identity；
- correct binding 能学出预注册的 step-specific direction；
- `shuffled-process` 在 score multiset 完全相同、只交换 cognition identity 时稳定学出相反 mapping；
- `terminal-only` 只有同一 trajectory 的正向终局信息时，只能等量强化对称步骤，不能解析 step role；
- `process-cut` exact-zero。

因此当前不再把“缺少逐步 credit transport”作为 Goal experiment 的阻塞项。

**尚未关闭的不是 transport，而是 assessor semantic validity：** teacher 给出的每一步评分是否真的对应 task progress、prediction correctness/relevance、request usefulness，以及这些 score 能否在没有人工答案时由 objective/social/knowledge/self evidence 产生。

## 6. 人工 teacher 与 endogenous evidence 的职责边界

训练期 manual/task-specific teacher 可以直接监督 step-local carrier，因为它在第一阶段承担类似 process distillation 的功能；必须 default-off、显式声明，并且 scorer/答案不能进入 Subject Graph 正向输入。

其它实体、知识与 self-assessment 不能自动当作可信 scalar reward。它们首先进入带 provenance/evidence/confidence 的 assessment record；是否、何时可以驱动 plasticity，应由 source reliability / learned graph route / later evidence 逐步建立。

尤其禁止主体：

```text
同一次 activation 产生 prediction
-> 同一个状态立刻自评“很好”
-> 无外部/时间分离 evidence 就强化自己
```

优先 self-teacher 模式包括：

- prior prediction -> later realized world fact -> prediction-quality assessment；
- solver candidate -> 独立 prediction/constraint path -> process assessment；
- present candidate -> historical/frozen evidence 或 alternate branch -> assessment。

## 7. Process credit 评价 cognition 功能，不注入语义化 Goal 标签

初始可评价 aspect 包括：

- ThoughtEvent / solver-step usefulness；
- Shared Recall request usefulness / information gain；
- prediction correctness；
- prediction relevance to current solving trajectory；
- intermediate constraint/subgoal progress。

禁止要求或注入 `goal=true`、`correct_subgoal`、`correct_query`、semantic reward、固定 Goal coordinate。

Goal 仍然是对 persistent/recurrent causal latent state 的 observer 解释。Goal candidate 应因为它持续产生高质量、被 assessor 验证的 cognition 而获得强化，而不是因为 middleware 给 token 贴了 Goal 标签。

## 8. Terminal outcome 的正确角色

terminal objective outcome 仍然重要，但长期职责主要是：

- trajectory-level success/failure evidence；
- 校准 teacher/source reliability；
- 发现系统性误导的 process assessor；
- 为无法局部评价的残余 consequence 提供 credit。

不得要求 terminal outcome 独自把所有 credit 一直传播回 Goal formation；也不得让 process assessor 变成自封闭真值系统：若高 process score 长期对应差的 terminal/world outcome，assessor reliability 必须可以被修正。

## 9. PRED-PC0 的资格结论与禁止外推

PRED-PC0 fresh `74101..74108` 在 frozen target 下为 **8/8 DEVELOPMENT-SUPPORTED**，independent raw-only assessor 同样 **8/8 all-gates**。它只资格化：

> **identity-bound process-credit transport 是可学习且可识别的；正确 step binding 携带了 terminal-only 或错绑相同 score distribution 所没有的训练信息。**

它不资格化：

- manual teacher 的评分一定正确；
-真实 request usefulness；
-真实 prediction reasoning；
- Goal formation / persistence；
- social/knowledge teacher reliability；
- self-teacher correctness；
- natural-task advantage；
- Q/planner/general value；
- Desire。

## 10. 下一步：Goal × process-credit composition review

下一步不能重新做 LS0 式“request 出现就直接奖励”。应首先设计一个最小 complex task，使：

- early cue/constraint 在后续关键行为前消失；
- current observation 无法单独解决；
- Goal-like ThoughtEvent 必须 persistence + re-entry 才能维持任务约束；
- request/prediction/intermediate step 的 score 来自 task-derived deterministic assessor，而不是 `request=true` 本身；
- terminal-only、correct-process、shuffled-process、process-cut / Goal-reentry-cut 等控制可以区分“有最终成功信号”和“知道哪一步真正推进 Goal”；
- reciprocal recoding 排除固定 token/edge/action 语义。

PRED-GOAL-PC1 已按该边界形成 prereg-ready fixture：deterministic scorer 分别产生 Goal formation residual、request marginal utility 与 prediction residual；terminal-only 仅用 aggregate terminal residual；shuffled-process 保留同一 score multiset 但错绑 cognition identity。冻结前 diagnostic 已支持可识别，fresh `74301..74308` 仍须在 target freeze 后首次运行。只有该层 fresh development 成立后，再分别开放 objective/self/knowledge/social assessor qualification。

## 11. Desire 继续搁置

Desire 保持 `PARKED_HYPOTHESIS_ONLY`。process-credit 工作不得新增 Desire owner、semantic port、memory 或 experiment。只有 Goal-driven complex-task learning 之后出现稳定且无法由 Goal/task-specific state 解释的跨任务 preference / Goal-selection residual，才重新审查。

## 12. PRED-GOAL-PC1 对 teacher 边界的新证据

PC1 fresh 8/8 说明 task-specific scorer 不必直接奖励 request bit：request score 可以来自 `no-recall` 与 `forced-recall` 的 task error 差；Goal formation 与 prediction 也可以拥有不同 cognition identity 的评分。shuffled same-score wrong-identity 不能复制结果。

这只证明 manual middleware 可以正确运输 task-derived process evidence，不证明它应成为永久 teacher。下一 review 应优先复用已经存在的 objective prediction settlement / realized fact 作为最硬 endogenous assessor，再审查 knowledge/social source reliability 与 time/path/evidence-separated self-teacher。

## 13. PRED-OA0 source-first review

源码 join 审查确认 objective prediction assessor 不需要新 owner：PC0 snapshot 提供 target cognition identity 与 step-local carrier，P1 settlement 提供 later world event、commitment serial 与 coordinate-preserving residual。PRED-OA0 的 study-local adapter 只有在 row、serial、later tick 与非零 world provenance 全部一致时才产生 `PROCESS_ASSESSOR_OBJECTIVE` record；native prediction write 关闭，避免把 P1 自己的 learner 误作 process-credit effect。

pre-freeze diagnostic 之后，canonical target 已冻结；fresh `74501..74508` 与 independent raw-only assessor 均 8/8 全门通过。结果支持 later Objective-Fact settlement 经 exact serial/time/provenance join 运输 prediction-aspect process credit，并确认 same-tick/serial/provenance guards fail closed；它仍不是 autonomous assessor 或 Goal/usefulness 资格。

knowledge/social route 的边界同时收窄：`KnowledgeVerificationCreditAudit` 已能按 source subject、signed quality、evidence、delay 校准 relation interest，并排除 self/orphan row；但它不携带 target cognition identity 或 provenance world/content event，因此仍是 source-reliability evidence，不是已资格 process assessment。一般 self-assessment 也不得从 OA0 的 objective settlement 结果外推。

## 14. SUBJECT-NN-R0：先形成可评价的真实求解轨迹

`PRED-OA0` bounded objective assessor development 已完成并保留为窄能力/fallback/control。当前不能继续用更多 assessor qualification 替代 production cognition gaps；后续应回到 `SUBJECT-NN` 实体神经认知架构的可复用 owner 治理。

对于 `persistent reproduction Goal -> energy residual -> A insufficient -> B viable`，process-credit 的下一职责是等待真实 ordered operation trajectory 存在后，绑定每步的 candidate/result/provenance，而不是预先给 request 或 B target 打分。深链压缩资格至少要比较相同 held task 下的 cognition depth，并做 credit cut、memory cut、entity/relation permutation 与 availability reversal；terminal outcome 校准 trajectory，局部 objective prediction/feasibility evidence只评价真正获得证据的 step。

R1 已提供 ordinal-bearing operation carrier 与 intermediate/final ThoughtEvent identity 的调度基础；R2/v0.225 已让 operation 可引用 bounded entity/relation provenance，并把 selected event 的 explicit identity 经 exact lookup 写入 working set；v0.227 又让显式 relation sidecar 经 exact lookup 进入 relation working-set slot，v0.228 再复用同一 owner 保留 graph candidate target address，v0.229 的 opt-in schema 进一步保留中性 candidate result facts，v0.241 又让 explicit relation sidecar 沿 candidate/residual/intent/snapshot/event 保持，但不提供 relation inference、跨 chain visited/excluded 或多事件 prediction evidence join。v0.230 让最多 K 个 distinct strict-prior token block 真正进入同一 activation，0.223.0 又让 candidate-compatible proposal 的 target/argument/provenance 进入 ordinary settlement。首个 graph consumer 仍只有 Shared Recall，通用 Action operator、candidate comparison 或真实 multi-step result 仍不存在。上述 transport 不是“真实 ordered solving trajectory 已存在”的充分条件。process-credit 不得仅按 ordinal 或 A/B slot 奖励较早/较晚步骤，也不得把 emitted/silent 当正确 request/stop 标签；必须等待 candidate/residual owner 形成可核验 step content。

v0.248 发现首个 consumer 的具体接缝仍不完整：operation 已有 entity/relation address，
但旧 request adapter 丢掉了 structural sidecar。新增 addressed-operation schema 仅让既有
Shared Recall 按 explicit tag/event provenance 做 strict-prior 交集并 fail-closed；不把
地址、ordinal 或 recall 命中当 credit、teacher、priority、Goal 或正确步骤标签。process
credit 仍需等待 candidate/residual/ObjectiveEvent 的可核验 owner 内容，且自然 X/Y 与
报告保持 HOLD。

v0.231 让已有 candidate/residual owner 在每个 ordered activation 边界 staging 到下一
activation，并把中间 step content 以 observer trace 保存；这补的是 phase/lifecycle 暴露，
不是 process-credit、winner、priority 或 Goal。任何训练/选择结论仍需独立的 ordinary
outcome、credit/memory cut 与 identifiability 证据。

v0.232 panel 的 `capacity=12` fail-closed 被保留为 lifecycle negative，不进入任何
process-credit 或学习结论；`capacity=64` 只保证 recording-only 轨迹可完整回收，不能把
failure 后未换 target 解释为 credit、selection 或深链压缩证据。

v0.232.0 的 strict ordered ancestry cascade 与内部一致性校验只修复 ThoughtEvent
生命周期 owner；final-only T1–T8 fallback/control 的旧 accounting/report 字节语义保持
不变。因此它不提供 process-credit、Goal persistence、candidate comparison 或深链压缩证据，
后续仍须等待可核验的 step content 与 ordinary outcome。

v0.233 的 ObjectiveItem 只提供中性 step content 与 exact continuation sidecar；v0.235
允许该 sidecar 继续进入 ordinary candidate，并成为下一 item 的 exact parent；v0.236
修复了 world-feedback fallback 遗漏 parent sidecar 的问题，但它仍不产生 process score、
Goal label、correct subgoal 或 winner。process credit 仍须绑定真实获得的 cognition identity
与 objective/other-entity/self evidence，不能按 ordinal、A/B 槽位、item parent 或 residual
符号直接奖励。

v0.249 继续把生命周期完整性与过程信用严格分开：carried address 在当前 immutable
working-set view 中重新验证，死亡、重映射、relation 清除/驱逐、row drift 或缺失 view
只产生 `address_invalid` 与零 recall。该字段是 structural audit/fail-closed 状态，不是
credit、teacher confidence、priority 或 Goal/stop 标签；process assessment 仍须绑定真正
可核验的 cognition identity、world evidence 与时间/路径 provenance。自然 X/Y、OA0 live
rerun 与轻量报告继续 HOLD。

v0.250 的 target-slot binding 也不构成 process credit 地址：one-hot 只让 ObjectiveItem
residual 与当前 entity slot 在输入上可区分，不能按 slot、target、ordinal 或 residual
符号奖励某一步。stale/dead/remapped/ambiguous target 全零并保持 fail-closed；teacher
仍须等待真实 cognition identity、objective/world evidence 与时间 provenance。
该 default-off 输入组件的 focused、治理检查与 shared-runtime core FULL 已通过；它不改变
process-credit owner，也不把 target-slot one-hot 解释为 teacher、reward 或 completion。

v0.251 的 parent-slot one-hot 同样不是过程信用地址：它只让 graph 区分一个 ObjectiveItem
是否沿某个 retained item ancestry 进入当前 item，不能按 parent slot、item ordinal、
target 或 residual 符号奖励步骤。parent 不唯一或已失效时全零并保持 fail-closed；process
assessment 仍须绑定真实 cognition identity、objective/world evidence 与时间/路径
provenance。该组件不改变 teacher owner，不恢复自然 X/Y、OA0 live rerun 或轻量报告。

v0.252 的 candidate-context one-hot/value 也不是 teacher 或 credit 信号：它只让 graph
区分 ObjectiveItem 的 Action/argument 描述，不能按 Action id、coordinate、argument value、
residual 或 emission slot 发放奖励、优先级或 completion。非法/失效候选全零，真实过程
评价仍须绑定可核验的 cognition identity、objective/world evidence 与时间/路径 provenance。
该输入组件不改变 process-credit owner、policy sampling 或 world settlement，不恢复自然
X/Y、OA0 live rerun 或轻量报告。

v0.253 的 relation-context one-hot 同样不是 teacher、credit 或可靠性分数。它只让 graph 在
相同 facts/target/parent/candidate context 下区分一个 ObjectiveItem 是否绑定当前某个
explicit relation event；不能按 relation slot、endpoint、event ID、ordinal、residual 或
relation 出现次数发放奖励、priority、winner、completion 或 stop。slot 顺序只是 emission
结构地址，不是过程信用顺序。

只有 `(slot,event_id)` 当前唯一精确匹配才可置位，mismatch、stale/dead/remapped/evicted、
越界、空或 ambiguous sidecar 全零，relation clear/eviction 同步清理 item binding。该路由
复用既有 working-set/ObjectiveItem owner，不改变 process-credit owner、policy sampling、
world settlement 或 request 持续性；真实 teacher/credit 仍须绑定可核验 cognition identity、
objective/world evidence 与时间/路径 provenance。该切片不提升 Goal、relation inference、
failure recovery、solver 或自然 `X/Y→A→B` 资格，OA0 live rerun 与轻量报告继续 HOLD。

v0.254/v0.255 的 ObjectiveItem 来源身份审查不是 teacher/credit carrier。source-neutral 对照
确认 item owner 与 ThoughtEvent arena 的提交路径缺少通用 exact source join；在 bounded
carrier 尚未独立准入与实现前，不能按 token、event ID、ordinal、emission sequence、row 或
residual 给 item 发放过程信用、priority、completion 或 stop。已有 cognition identity、
objective/world evidence、时间与路径 provenance 仍是过程评价的必要绑定；不得 raw-token 回灌、
增设第二 memory、Goal/selector/comparator 或专用 operator。后续若实现 carrier，必须遵守
`docs/迭代/v0.255_实体ObjectiveItem来源身份generic-carrier准入治理.md`，并保持 legacy、
policy/world settlement、持续 request 与自然 X/Y/OA0 HOLD 边界。

## v0.261：E6 生命周期修复不产生 teacher 信号

v0.261 只在既有 E3/E4/E5 owner 间实现 default-off per-match carrier lifetime：只有 settlement
精确匹配的 candidate subset 才能被 stage，且下一 activation 必须通过 tick、row、ordinal
与 owner identity 校验。source event、serial、support mask 和 drop accounting 都是结构/审计
字段；它们不能被解释为 reward、teacher confidence、Goal completion、candidate winner 或
selection pressure。该实现只关闭 carrier lifetime 的 B-owner/E-identifiability 子问题，
不提供 natural Objective-Fact evaluation context、natural learning 或催化筛选资格。
