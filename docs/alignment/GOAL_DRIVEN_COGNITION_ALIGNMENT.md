# Goal 驱动认知对齐

> **研究线级长期对齐权威。规范语言：中文。** PRED / 深层认知在 PRED-LS0 之后必须读取本文。本文约束 Goal、ordered request/operation 与 cognition truncation 的含义，不新增语义化 Goal 或 stop owner。Desire 仅作为搁置假设记录。代码标识、协议字段和任务标签保持原文。

状态：**PRED-GOAL-PC1 DEVELOPMENT-SUPPORTED / SUBJECT-NN-R1 ORDERED CARRIER + SUBJECT-NN-R2 ENTITY-RELATION REFERENCES SUPPORTED / ENTITY-LOCAL GOAL+RESIDUAL CHAIN OPEN / PRED-OA0 DEVELOPMENT-SUPPORTED BOUNDED**。

## 1. PRED-LS0 不是“认知控制已经学会”的资格证明

PRED-LS0 保留一个很窄但有效的机制结论：已有 graph-token request coordinate 可以被已有 local eligibility + delayed feedback plasticity 改变。

但 LS0 的训练 fixture 本身直接知道 request 是否应被强化：在一个可见 context 中 request 获得 `+1 Resource0`，reciprocal context 中 request 获得 `-1 Resource0`，no-request 为零。这实际上是在直接训练一个二值门，不能证明：

- 下一步 cognition 是否真的推进任务；
- request 是否服务于一个持续 Goal；
- Goal 完成后为什么应停止继续 cognition。

因此：

- frozen LS0 target/raw/result 保持不变；
- LS0 只作为 request carrier 可塑性的 bounded mechanism evidence；
- 不得把 LS0 解释成“主体已经学会何时继续/停止思考”；
- 不得仅凭 LS0 直接外推自然任务中的 microstep benefit。

## 2. Request 是有序认知操作 ABI，不是 continue/stop bit

已有 QE0 request adapter 的历史 carrier 结论继续有效。graph-produced token 提供：

- request-control carrier；
- latent query token 与 coordinate mask；
- 仅作 provenance 的 `request_source`。

threshold 只属于 legacy schema 的转导边界。`requested=false` 的规范含义至多是：**该 legacy adapter 当前没有转导出一条 Shared Recall 操作**。它不能代表 request 已不重要、Goal 已完成或网络选择停止思考。

低成本 cognition 下，content-bearing request 通常会持续存在。多个认知项目的优先性首先由 Subject Graph 的 causal emission order / `cognition_ordinal` 表达，不另设数值 priority ports，也不由 adapter 做 `argmax`。当前安全的最小 ABI 是每 activation 一条 operation；未来若一次 activation 多输出，必须保留 causal emission order。

MS0 的 `stopped_no_request` 只是旧 runtime termination branch，不是推荐的认知合同。新 cognition schema 应由 fixed cognition budget、world boundary 与普通计算成本截断；carrier silence 只能记作 no-op/silence。是否出现 completion-sensitive behavior 必须由任务反事实识别，不能由专门 stop bit 定义。

R1 已按该合同实现新 schema：operation batch 不含 `requested`/priority/stop 字段，scheduler 对所有 active rows 消耗完整 fixed internal-step budget；silence 只在 Shared Recall consumer seam 转为该 row 不读取 memory，trace 仍为 budget/world-boundary yield。ordinal 由 successive graph activation 的实际顺序产生并做边界校验，不是图外评分器给出的 importance scalar。v0.230 的 R4 component 允许一次 activation 读取最多 K≤4 个 distinct strict-prior token block，但不把 K、相似度或 token slot 解释成 priority，也不因一次 no-match 将持续 request 归零。R1 尚未证明 Goal 的五项动力学角色，也未提供跨 activation 的通用多 item working set。

v0.248 只补 operation structural address 的 Shared Recall consumer：在显式 opt-in schema
下，entity/relation sidecar 作为 neutral provenance filter 进入既有 arena；entity 与
relation 取同一事件交集，ambiguous/stale/unresolved 直接零选择。它不把 address 变成
Goal、priority、correct target/query、completion 或 semantic stop，也不改变低成本
request 持续与 `cognition_ordinal` 因果顺序。自然 X/Y、OA0 与轻量报告仍 HOLD。

v0.231 只把已有 candidate/residual Objective-Fact 在 ordered activation 边界逐步 staging
到下一 activation，并让 observer 按 ordinal 保留中间 candidate；它不增加 Goal owner、
completion bit、comparison、priority 或 semantic stop。低成本 request 仍可持续，world
boundary/fixed budget 才是截断边界。

v0.232 长 horizon panel 显示 ThoughtEvent capacity 也必须先满足通用 bounded ancestry
合同：`capacity=12` 的 fail-closed 只能作为生命周期对照，`capacity=64/retention=48`
是冻结的 recording-only 面板参数；它不引入 Goal owner、completion 语义或 target-specific
shortcut，已有窄能力继续保留为 fallback/control。

v0.232.0 已治理 strict ordered row 的 parent 生命周期：age eviction 先清后代再清祖先，
并由 arena 校验 active parent identity 与 child-reference 反向计数；final-only T1–T8
仍保留旧 fallback/control 语义。该组件不把 result fact 变成 Goal，也不新增 priority、
semantic stop、selector 或 solver。

v0.233 将下一实现边界收窄为通用 ObjectiveItem owner：在既有 R2 working set 中让中性
fact/residual 与多个 candidate 记录按 graph emission order 共存，并允许后续 operation
通过 exact item address 继续产生普通候选提案。v0.235 已补齐 item target → ordinary
candidate → next item parent 的结构 transport；v0.236 又修复 world-feedback fallback
遗漏 parent sidecar 的接缝。item 不是 `goal` 标签，residual 不是 value，exact identity
也不是 winner 或 priority。不得新增比较器、priority、stop、第二 memory 或 solver；普通
world operator 仍需独立 source-first 审查。自然 `X/Y→A→B` 仍仅是 observer 观察锚点，窄
R3/E2/E3/E4/E5/R5 与 v0.224 routes 继续作为 fallback/control/对照。

## 3. Goal 不新增 owner，但也不是任意 token 的同义词

禁止新增 `GoalNetwork`、固定 Goal coordinate、Goal bit、planner/Q owner 或第二套 memory owner。

Goal candidate 应仍然是 graph-produced latent cognitive state；只有当它逐步形成以下**动力学角色**时，observer 才有理由把它称为 Goal：

1. **持续性 / 可寻址性**：早期形成后能作为普通 ThoughtEvent 或相关 latent state 保存在已有 arena 中；
2. **反复因果回注**：后续 cognition 会通过 Shared Recall/query 多次重新取得或重建它，而不只是被动残留；
3. **对求解形成约束**：它的回注会改变 solver/predictor 状态或之后的 Action，并与延迟任务后果存在因果关系；
4. **完成敏感性**：当客观任务状态已经使目标完成、失效或过时时，Goal 对之后 operation 的因果约束应改变，网络应把其它 operation 排在前面或不再重建同一求解链；不允许由 study 输入 `goal_satisfied=true`，也不要求专门 stop 输出；
5. **反事实必要性**：切断该 candidate Goal 的 memory/re-entry route，应选择性损害需要长期保持的任务，同时尽量保留 matched immediate-reactive controls。

因此，“Goal”是对**已学习因果角色**的 observer 解释，不是 token schema 字段。

## 4. Goal、request 与 process credit 必须在同一个学习闭环中理解

目标因果结构应是：

```text
短暂 observation / task cue
    -> graph-produced latent Goal candidate
    -> 普通 ThoughtEvent persistence
    -> 后续 Shared Recall / reconstruction
    -> General Solver / Prediction transformation
    -> 当下一步 cognition 有用时产生 content-bearing request
    -> bounded microstep / later cognition
    -> Action / world consequence
    -> 对 request / prediction / intermediate ThoughtEvent 的过程评价
    -> identity-bound step-local credit 回到真正产生该 cognition 的路径
    -> terminal/world outcome 校准 trajectory 与 assessor reliability
```

不得通过 `stop = reward` 或 `request = punishment` 直接训练认知控制。当前合同不要求语义 stop：Goal-conditioned operation 可以在低成本预算内持续产生，由 emission order 表达先后，并在 world boundary / cognition budget 处 yield。任务完成的证据是 Goal 对后续 operation/Action 的因果作用发生合适变化，而不是 request 被强制归零。

**过程信用修正：** 不得把远端 terminal consequence 作为所有历史 Goal/request step 的主要 teacher。应优先评价真正获得证据的 request、prediction 与 intermediate ThoughtEvent；terminal outcome 主要承担 trajectory calibration、assessor reliability calibration 与残余长期后果。过程评价边界由 `PROCESS_CREDIT_TEACHER_ALIGNMENT.md` 统一规定。

PRED-PC0 已资格化的仅是：**process score 可以按 cognition identity 精确绑定并影响对应 step-local 学习；terminal-only 或错绑同一 score distribution 不能替代正确 identity binding。** 它尚未证明 teacher 评分本身正确，也未证明 Goal 已形成。

## 5. Prediction 与 General Solver 应通过共享 latent state 深耦合，而不是强行合并 owner

保留功能区分：

- **Prediction**：有方向的条件/后果变换，即 candidate condition/state/action -> possible result / residual / failure evidence；
- **General Solver**：迭代 latent-state 变换，即 recall、diffusion、constraint propagation、recombination 与 intermediate-solution formation。

二者应通过同一个 Subject Graph / ThoughtEvent / Shared Recall substrate 深耦合：

```text
Goal / current latent state
    -> General Solver
    -> candidate condition/query
    -> Prediction
    -> predicted consequence/residual
    -> General Solver
    -> next latent state / query / Action
```

禁止新建 predictor-local 或 solver-local memory network。`request_source` 只允许作为 provenance，不能改变 Shared Recall 的 selection semantics。

## 6. Goal 必须由任务结构筛选，而不是由语义标签注入

未来 Goal qualification 应采用**没有持久 Goal 就很难解决**的任务结构，例如：

- 早期 target/cue 出现后，在最终 Action 前消失；
- 中间插入 distractor / intermediate state；
- 某个有用中间操作必须依赖早期 target/constraint；
- 最终 objective consequence 足够延迟，使纯 current-observation mapping 无法解决；
- target/context identity 做 reciprocal recoding，排除固定语义 coordinate；
- request/no-request 本身没有直接 reward/punishment；
- learner 不得到 `goal`、`subgoal`、`satisfied`、correct query、correct ThoughtEvent id 或 correct Action label。

第一批有效证据至少要区分：

- memory 可用 vs Goal 被反复使用；
- Goal-driven cognition vs 固定 reactive mapping；
- 有用 request vs 任意增加 compute；
- completion-sensitive operation reordering / causal disengagement vs 固定 threshold、预算耗尽或当前 observation shortcut。

## 7. Goal 可能首先需要多个 ThoughtEvent，而不是更宽的单 token

当前 fixed-width ThoughtEvent token 以后可能在同时承载 final Goal、current subgoal、constraint、prediction、unresolved intermediate state 时成为带宽瓶颈；v0.230 的 K×token_width block 只是 bounded 多事件读取，不扩大单事件 token 或创建 semantic slots，不能把它解释为更宽的 Goal/value 通道。

IT0 已允许多个有序的 same-tick ThoughtEvent。优先验证多个可寻址 ThoughtEvent / DAG node 是否能承载不同 task-relevant latent item；只有在现有 arena 出现具体 capacity failure 后，才准入 multi-item parallel output 或更宽 token semantics。

## 8. Desire 暂时搁置

Desire **不是当前实现或实验目标**。

只保留工作假设：Desire 可能更像 General Solver / unified graph 中长期存在的 distributed attractor 或 learned activation bias——它跨 context 更容易被激活，具有广泛 causal reach，并影响哪些 Goal 更容易形成。ThoughtEvent 可以显化这种偏置，但 Desire 未必像 task Goal 那样需要显式持久 memory item。

当前禁止新增 Desire owner、semantic Desire port、dedicated Desire memory 或 Desire qualification panel。只有 Goal-driven complex-task competence 之后仍存在无法解释的跨任务 preference / Goal-selection gap，才重新打开。

## 9. 当前准入边界

当前不新增 Goal/stop/controller/Q/planner/value/topology owner。已有 owner 保持：

- Shared ThoughtEvent arena 与 latent token；
- LRQ0/RBW0 Shared Recall query/read；
- QE0 graph-token request emission ABI；
- MS0/MR0 bounded/selective cognition execution；
- IT0 intermediate ThoughtEvent persistence；
- existing eligibility / delayed feedback plasticity；
- PRED-PC0 已资格化的 identity-bound process-credit transport substrate。

PRED-GOAL-PC1 已用现有 owner 构造出 deferred-cue 最小组合任务：early cue 形成普通 latent ThoughtEvent，晚期 generic marker request 在 newer distractor 存在时重新选择早期 event；`deferred` 必须依赖该 re-entry，`reactive` 则由 current fact 直接解决。其 frozen development 只支持 bounded Goal-like persistence/re-entry × process-credit composition，不得外推为自然 Goal 语义、自主 teacher 或实体间多步求解。

`SUBJECT-NN-R0` 当前进一步要求 Goal 与 feasibility/prediction residual 并存，并通过 ordered cognition operation、entity/relation working set 与 parameterized candidate 形成生产求解链。R1 已关闭 emission-order/fixed-budget carrier，R2 与 v0.225 已关闭 bounded neutral entity/relation reference 及 selected identity-only ingestion，v0.227 又补齐 explicit relation sidecar 的 selected consumer，v0.228 把 graph candidate target 作为 identity-only address 保留到下一 activation，v0.229 则在 opt-in schema 保留 neutral result facts，v0.241 再沿 candidate/residual/intent/snapshot/event 保留 explicit relation provenance sidecar 并恢复旧半配对 target 的 unavailable 兼容；这些仍没有实现 Goal/residual 并存语义、relation inference、candidate comparison 或 semantic candidate-result owner。详细合同只在 `docs/迭代/v0.201_实体神经认知架构恢复.md`；本文不复制其切片协议。

## 10. PRED-GOAL-PC1 fresh development 边界

replacement target `995d2d59…` 的 fresh `74301..74308` 为 8/8 supported，independent raw-only 8/8 all-gates。correct process binding 在两个 reciprocal basis recoding 中都形成 deferred-only request、reactive no-request、exact early-event re-entry 与低 prediction error；Goal recall cut 使 deferred error 回到 1.0。

因此 bounded owner gap 已关闭：不需要新 Goal owner 才能形成“早期 latent state 持久化 -> 后续 request/re-entry -> 约束 prediction -> process credit 回到 Goal/request/prediction step”的最小闭环。下一问题不是再扩 Goal schema，而是 manual scorer 如何由 objective/world、其它实体/知识与 separated self-assessment 逐步替代。

## 11. PRED-OA0：objective assessor bounded development 已完成

post-PC1 source audit 没有发现新的 teacher owner 缺口。P1 settlement 已保存 commitment serial、later world event identity 与 predicted/realized/error Objective-Fact；PC0 已保存 target cognition identity 与 exact step-local carrier。`PRED-OA0` 的 study-local serial/provenance/time join 设计与 diagnostic 仍有效，不修改 Goal schema 或 shared runtime。

pre-freeze diagnostic 之后，canonical target `77b2404875e753999f37704a7437b478dd34ff0bf926d973b7b5e3cfe494915f` 已冻结；fresh `74501..74508` 与 independent raw-only assessor 均 8/8 全门通过。正确 objective settlement binding 与 manual residual benchmark 一致；同 score multiset 错绑 cognition identity、settlement cut 均不能替代；same-tick 自评、serial mismatch 与 world-provenance cut fail closed。该结果只关闭 prediction aspect 的 objective process-assessment transport，不把 assessor review 外推成自然 Goal 或实体求解能力。

OA0 的通过只关闭 prediction aspect 的 objective assessor，不自动给 Goal formation 或 request usefulness 评分。knowledge/social audit 仍缺 target cognition/provenance binding，一般 self-teacher 仍缺独立证据；二者不得提前直接驱动 process credit。Goal/residual 并存、通用 candidate/relation owner 与自然多步求解仍属于 `SUBJECT-NN` 架构治理，不得为 OA0 门新增窄网络。

## 12. SUBJECT-NN-R0 对 Goal/request 的当前硬锚点

实体求解链的最小解释是：persistent Goal 产生一个 candidate；candidate feasibility failure 产生 residual；Goal 不被 residual 覆盖；residual、entity/relation evidence 与 recalled memory 共同约束下一条 ordered operation。v0.224 的 pre-mask route 只把普通 supply/demand residual 暴露给下一 activation，v0.228 保留 graph candidate target 的 identity-only address，v0.229 在 opt-in schema 保留中性 result facts，但尚未提供 Goal persistence 或 candidate comparison owner。对于 `X/Y reproduction -> X.energy deficit -> A insufficient -> B viable`，图必须自己形成 A/B 的地址与先后，middleware 只能提供普通客观事实和事后 observer truth。

这一链关闭前，禁止再把以下 surrogate 当作能力：

- `request` threshold 学会归零；
- scheduler 的 `stopped_no_request`；
- feasibility mask 直接删除未满足 intent；
- adapter-side priority/argmax；
- 只含 Action enum、不含 target/arguments 的 candidate prediction；
- probe 选择正确 A/B 后验证 downstream chain。

R1 从上述 surrogate 中移除了“scheduler 依赖 `stopped_no_request`”这一结构性障碍；R2 又让 A/B-style identity/relation 可作为中立结构地址，而不提供 correct target。v0.227 在 v0.225 的基础上补了 explicit relation sidecar 的 selected consumer，v0.228 复用同一 owner 保留 graph candidate target address，v0.229 在 opt-in schema 保留中性 result facts，但仍不提供 relation inference。0.223.0 再补了 candidate-compatible world-intent 的 stable target/argument/provenance transport，0.224.0 增加 default-off factual pre-mask residual 与 signed SHARE control，但没有 Goal/residual 并存 owner、candidate comparison、通用 operator 或 autonomous A→B。其它 surrogate 禁止项及完整 Goal+residual、candidate/result 与 autonomous A→B 门继续有效。

## 13. v0.243：持续认知不应因缺少 Action 而丢失地址

低成本 cognition 下，content-bearing operation 通常会持续产生，图的 emission order
只是因果顺序，不是 priority scalar；因此 operation 没有 Action candidate 不能被当作
silence、completion 或 semantic stop。source-first 审查发现，当前 ObjectiveItem owner
仅在 Action candidate 路径写入 item，导致“有内容、无 Action”的 ordered operation 在
下一 activation 丢失 owner-issued continuation address。这是通用 carrier/owner 缺口，
不是为了 X/Y fixture 增加一个 Goal 或 request 机制。v0.243 已复用同一 owner 完成该
default-off carrier，未增加 Goal 或 request 机制。

治理复用同一 bounded `ObjectiveItem` owner，按 emission order 为每个 operation 至多
分配一个 item；无 Action 只写 `Action=-1`、padding、neutral residual=0，结构 sidecar
保存 parent/ordinal/identity/target/provenance，图只接收既有中性 `present/feasible/
residual/age`。同 tick view 不变，下一 activation 才看到新 item，所有 stale/dead/
remap/expiry/row-drift/eviction/ambiguous continuation fail-closed。该切片不引入
request 归零规则、priority/winner/selector、completion bit、第二 memory 或通用
operator；该实现不恢复自然 X/Y 报告，既有窄能力仅作对照；自然报告仍按治理暂缓。

## 14. v0.244：持续 request 不等于 evidence 已完成跨 activation 传递

v0.243 的 neutral cognition-item persistence 只保证 content-bearing、无 Action 的
ordered operation 有 owner-issued 地址；它没有把 request 变成 completion/stop，也没有
让多证据 recall 自动拥有跨 activation 的 visited/excluded 状态。当前 R4 一次可读取
`K≤4` 条 strict-prior evidence，但 request/carry 每行只有一个 exclusion/source event，
ordered microstep 只排除上一轮结果，visited helper 也不是 production lifecycle owner。

因此当前 Goal 相关的最低通用链仍是未闭合的：

```text
current fact → bounded evidence → next operation
             → further recall excluding exact consumed evidence
```

治理顺序是先冻结 bounded evidence-lifecycle owner、strict-prior/same-tick 与身份/过期/
eviction/overflow 合同，再重新评估 Goal/residual/evidence 并存。低思考代价时 request
可以持续产生；`requested=false`、budget exhaustion 或 world boundary 不能被解释为
Goal 完成。自然 X/Y 实验与报告在治理完成前继续 HOLD，不新增 GoalNetwork、priority、
selector、semantic stop、第二 memory 或专用 operator。

v0.245 已完成该顺序中的 bounded carrier 治理：采用 request/carry multi-exclusion
history，而非新增 visited memory。history 按 entity/subject 保持 exact event identity，
只作为 strict-prior recall 的中性过滤；carry serial、expiry/eviction/drop、row drift、
death/remap、same-tick 与 checkpoint/clone 均有 fail-closed 合同，legacy single
exclusion 与 disabled route 不变。该实现不把持续 request 归零、预算耗尽或 world boundary
解释为 Goal stop，也不提供 Goal/residual usefulness、candidate comparison、A/B solver 或
failure recovery；自然 X/Y 报告继续搁置。

## 15. v0.246：持续 cognition item 不得依赖窄 residual 路由

低成本 cognition 下，graph operation 即使没有 Action candidate 也可能有可复用内容；
它不能因为 pre-mask/candidate-residual ingress 关闭而失去 owner-issued 地址，更不能被
解释为 stop 或 Goal 完成。v0.246 让既有 ObjectiveItem owner 独立接收合法无 Action
operation，仍以 `Action=-1`、padding、neutral residual=0 表示，且同 tick view 不变、
下一 activation 才可见。该治理不新增 Goal owner、priority、selector、第二 memory 或
专用 operator；自然 X/Y 报告保持 HOLD。

## 16. v0.247：Goal-like carrier 与 candidate evidence 的中性共存

无 Action item 的 owner 地址与 candidate residual 分别存在后，仍需避免 input schema
互斥造成假的 exposure 缺口。v0.247 仅开放一个 default-off composite ingress，让同一
bounded owner 在一个 activation 中顺序暴露 entity/relation、candidate-result 与
ObjectiveItem 的中性 `present/feasible/residual/age` features。它不赋予 Goal 语义、不做
candidate comparison/winner/priority/selector、不改变 request 持续性，也不新增第二
memory 或 ASK/CONTEST/TRANSFER/REPRODUCE operator。完整实体求解链与自然 X/Y 报告仍
保持 HOLD。

v0.249 source-first 复查显示，跨 tick carried request 还必须接受当前 working-set
lifecycle 复核：target death、subject remap、relation 清除/驱逐、row drift 或 view 缺失
时，旧 address 只标记 `address_invalid` 并让 Shared Recall 零选择。该修复复用原有
request/arena/view owner，不把失效解释成 Goal 完成、request stop、priority 变化或新的
candidate solver；低成本 cognition 下 request 仍可持续，`cognition_ordinal` 仍是因果顺序。
自然 X/Y、OA0 live rerun 与轻量报告继续 HOLD。

v0.250 进一步确认，Goal-like item 与 residual 即使已经持久化，若 target sidecar 不在
graph-visible 输入中，A/B 置换仍无法被主体区分。新增 default-off target-slot one-hot
只是 neutral entity binding：它不创建 Goal、completion、priority 或 winner，也不把
target identity 变成语义值；当前 view 中失效/歧义目标全零，旧 schema 与窄 fallback
保持等价。focused、治理检查与 shared-runtime core FULL 已通过（269 files、58/58
batches），但该结果仍不得恢复自然 X/Y 或 OA0 报告。

v0.251 进一步发现，Goal-like ObjectiveItem 即使已有 target-slot binding，若 parent
ancestry 不进入 graph input，不同 continuation chain 仍无法区分。新增 default-off
ancestry input 只追加 exact retained parent 的逻辑 emission-order item-slot one-hot；
parentless/过期/驱逐/重映射/歧义全零。它不把 parent 变成 priority、completion、winner 或
semantic stop，不改变低成本 cognition 下 request 的持续性，也不新增第二 memory、Goal
owner 或 ASK/CONTEST/TRANSFER/REPRODUCE operator。该切片只治理中性 ancestry 可识别性，
自然 X/Y、OA0 live rerun 与轻量报告继续 HOLD。

v0.252 的 candidate-context binding 同样不等于 Goal 结构：ObjectiveItem 的 Action 与
bounded arguments 进入 default-off 中性输入后，图只能区分候选描述，不能知道哪个候选更好、
是否完成 Goal、energy 是否有价值或是否应停止。Action one-hot、argument coordinate/value
按 emission order 绑定，越界/失效全零；不新增 Goal owner、comparison、priority、selector、
semantic stop 或专用 ASK/CONTEST/TRANSFER/REPRODUCE operator。它只为后续可检验的
candidate→prediction/feasibility 组合补齐输入可识别性，不能把该组合或 X/Y→A→B 视为已实现。

v0.253 的 relation-context binding 也不等于 Goal 或 relation inference。ObjectiveItem 的
explicit relation provenance 进入 default-off 中性 relation-slot one-hot 后，图只能区分
“这个 item 绑定了哪个当前 relation slot”，不能知道 relation 是否支持 Goal、energy 是否
足够、A/B 哪个更好、是否应继续 request 或何时完成。slot 顺序只是结构位置，不是 priority、
winner 或比较次序；不能按 slot、endpoint、event ID、ordinal 或 residual 符号发放奖励、停止
或切换候选。

只有当前 relation table 中 `(slot,event_id)` 唯一精确匹配才置位，mismatch、stale/dead/
remapped/evicted、越界、空或 ambiguous sidecar 全零；clear/eviction 同步清理 item binding。
该切片复用既有 owner，不新增 Goal memory、selector、comparator、semantic stop、第二 memory
或 ASK/CONTEST/TRANSFER/REPRODUCE 专用 operator。它只为后续观察 relation→prediction/
feasibility 组合补齐中性输入接缝，不把 relation context 或持续 request 外推为 Goal persistence、
failure recovery、solver 或自然 `X/Y→A→B`；自然实验与轻量报告继续 HOLD。

v0.254/v0.255 source-first 审查明确不把 ObjectiveItem 与来源 ThoughtEvent/latent operation
直接等同为 Goal state。对照确认当前 item owner 与 internal/final ThoughtEvent commit 没有
共同的 generic exact identity：相同 facts/target/parent/candidate/relation/residual 的不同
latent provenance 在 graph input 与 Shared Recall request 中仍不可 join；ordinary candidate
feedback 只覆盖 parent item→final event。不得把 raw token、Goal、semantic role、priority、
正确 A/B 或 completion 写入 graph input，也不得以 source join 缺口为由新增 Goal memory、
selector/comparator、semantic stop 或专用 operator。后续仅可按 v0.255 另立 bounded structural
carrier 设计；持续 request、emission order 与自然 X/Y/OA0 HOLD 边界不变。

## v0.261：carrier 生命周期不等于 Goal 持续性

v0.261 的 default-off E6 envelope 只为已有 settlement credit 提供逐匹配、下一 activation
的 structural lifetime 边界。matched subset、serial、tick、ordinal、row 与 owner identity
均严格绑定；失效或 staging overflow 只 fail-closed，不产生 completion、priority、winner、
semantic stop 或 residual usefulness。该组件不创建 persistent Goal owner、Goal graph channel、
candidate comparison 或 value/reward 语义；natural E6 consumption、Goal 学习和催化筛选仍
保持 HOLD。
