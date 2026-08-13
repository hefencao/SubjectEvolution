# 分区式 Subject Graph VM

状态：**当前机制合同**
合同代次：**v1**
仓库审查版本：**v0.169**

本文档定义当前有效的 Subject Graph VM 架构和安全边界。它不是版本日志，也不是实验结果台账。Stage 3C 的历史结论由 `docs/results/SUBJECT_VM_STAGE3C_RESULTS.md` 汇总；可执行细节由 `protocols/decisions/` 管理。

## 1. 架构决策

SubjectEvolution 使用一个内部带分区、可演化的统一主体图，而不是为每个被命名的收益、记忆、信任、知识或 policy 功能分别创建程序员预设的台账或网络。

VM 提供：

- 一套统一的 node 与 edge 身份系统；
- 具有初始偏置的计算区域；
- 一套共享路由底物；
- 分离的 activation 与 delayed-update phase；
- 有界的 provenance、token、eligibility 与 transaction 状态；
- 不内置 reward、trust、hostility、knowledge value、social role 或 group preference。

项目可以预设通用认知架构，使长时程组织在计算上可达；不得预设占据该架构的具体认知内容。

## 2. 范围与非目标

VM 用于研究持续内部组织能否出现并产生因果影响。它不负责：

- 定义通用 utility 或 reward；
- 为 Objective-Fact 赋主观效价；
- 定义朋友、敌人、角色、忠诚或群体成员身份；
- 强制 actor-critic 或其他命名认知分解；
- 把归因、记忆、利益与决策永久拆成独立服务；
- 取代观察者侧的延续与反事实分析；
- 仅凭 score geometry 授权 learning、retention 或主体性。

D1-X/Y 的语义化台账继续作为固定认知比较基线和兼容性 fixture，不是主要科学模型。

## 3. 一个图，多个偏置区域

区域是发育和调度先验。它们共享图身份，未来可以重叠、改变容量或交换功能。

### 3.1 快速感觉—运动区域

- 按 policy cadence 更新；
- 读取即时 observation 与 body state；
- 支持最小、角色中立的 action path；
- 持续性低且成本有界；
- 可以贡献 action potential。

### 3.2 持续状态区域

- 跨 tick 保留有界内部状态；
- 支持配置化 decay 与 overwrite；
- 支付容量和持续时长成本；
- 可通过共享 router 读写。

### 3.3 延迟关联区域

- 只在世界结算后观察 Objective-Fact；
- 可以比较后续事实与更早的 graph-produced token；
- 可以对仍然存活的 local eligibility 提出 modulation；
- 不得改变其后果尚未发生的动作。

### 3.4 综合驱动区域

- 组合即时状态、保留状态与延迟状态；
- 可以影响 action-channel potential；
- 允许 recurrence，以及类似利益和类似决策的组织发生重叠；
- 不接收特权 reward 输入。

区域名称只是工程标签，不是认知功能证据。

## 4. 统一 node、edge 与存储合同

### 4.1 Node 合同

已表达 node 具有以下有界且版本化字段：

- subject-lineage state 内的稳定 node identity；
- region 与 update schedule；
- 角色中立 operator；
- expression gate 与 activation gate；
- internal state 与 retention；
- 可选 trace readout port 与 gate；
- plasticity participation；
- structural、execution 与 retention cost。

### 4.2 Edge 合同

已表达 edge 具有以下有界字段：

- source node 或获准 external port；
- target node 或获准 output port；
- weight 或 gate；
- delay、bandwidth 与 persistence；
- activation phase 与 delayed phase 权限；
- eligibility/plasticity participation；
- structural cost 与 use cost。

memory、knowledge、action 与 latent computation 不得各自发明互不兼容的 edge identity。

### 4.3 存储与生命周期

VM 使用固定容量存储，并显式记录 occupancy 与稳定 subject binding。生命周期操作必须处理：

- 初始化与 disabled null state；
- entity birth、death、compaction 与 slot reuse；
- 声明位置上的结构继承与动态状态重置；
- checkpoint save/restore 与 clone；
- regional branch 构建；
- retired row 的确定性清除。

world history、graph token history、local eligibility、subject-owned memory 与 analysis output 是彼此独立的容量。

### 4.4 ThoughtEvent 与最小前向 recall

统一 ThoughtEvent arena 保存 graph-produced pre-action token 和稳定 event identity。启用 T3 时，runtime 可以为每个主体确定性选择最近一个严格早于当前 tick 的 retained ThoughtEvent，并通过最多一条声明式 `node_recall_port`/`node_recall_gate` ingress 进入普通 node accumulator。

该路径：

- 默认关闭；
- 不读取同 tick 新事件；
- 不拥有 query network、随机检索、temperature 或固定认知角色；
- 不直接回灌 action logits、Objective-Fact 或 value；
- 将实际 selected event 记录为 child ThoughtEvent 的 parent DAG edge；
- 启用时属于 configuration、checkpoint、clone 与 branch identity；
- 成本只记录搜索、读取、ingress 和 parent-link 计数，不自动影响 energy 或 retention。

当前 T3 runtime 只提供通用单路径 ingress。T4 已证明其可恢复 observation gap 中的历史 cue；T5 证明 recalled content 可经过普通 node、edge 与 nonlinear operator 后形成 child；T6 又证明 parent coordinate 31 与独立 current signal-1 可经两条普通图路径组合为 child coordinate 29。T7 进一步证明该 composed child 可以在下一 tick 成为真实 parent，并与新 observation 组合为 grandchild coordinate 27。T8 又将同一 latest-parent graph recurrence 连续运行八代，显示 gate 0.5/1.0/1.5 分别形成快速衰减、缓慢衰减和有界非零吸引子趋近。T5～T7 使用的 node、edge 与 readout 仍是 experiment-only fixed bootstrap，不构成长期规范拓扑，也不证明完整思维链、语义记忆或分布式认知。
SG-11R3～R7 提供只读研究 seam：R3 从 runtime-owned retained arena 枚举 ThoughtEvent 候选；R4 构造无 candidate-role 的 token-linear scorer；R5 以 trace+arena provenance 的 centered bilinear parent→child relation×objective-fact scorer证明 DAG signal 超出两类冻结 token-linear baseline，但 causal-cut 仅4/5 none。R6 residual calibration 在8个SHA holdout仅4/8；R7 预注册31个保持DAG/token与Objective-Fact多重集、仅打乱历史对应的derangement max-null，虽cut-none 40/40却因intact系统性过拒而0/8 seed资格。故这些 seam 均不属于已资格 endogenous credit owner，也不解锁live-write/behavior。

## 5. 所有权与依赖方向

现有 action strategy 仍是最小可遗传感觉—运动基线。feasibility mask、categorical sampling、intent 与 world settlement 仍由物理 action 系统权威拥有。

启用时，Subject VM 是可选主路径 action-potential residual 的唯一所有者。legacy knowledge residual、latent router、quantized working-memory 与 sparse-selection route 可以为旧 checkpoint 和基线保留，但不得作为竞争 residual owner 同时执行。

knowledge provenance 仍是客观外部 store。functional module 仍是具身机制。candidate-subject graph 与 group graph 仍是观察结果。它们都不得被整体复制进 Subject VM 身份或状态。

不得自动把旧 semantic gene、memory coordinate 或 benefit ledger 转换为 Subject VM node/edge。

## 6. 因果执行阶段

### 6.1 激活（Activation）

```text
客观 input port 与保留 graph state
→ 按 schedule 执行 graph activation
→ 有界 node/edge transmission
→ action-potential output port
→ 现有 policy mask 与 sampling
→ 世界执行与结算
```

零延迟 routing 只能指向允许的更早 activation phase。其他 recurrence 必须读取上一个保留状态或明确 delayed edge。普通 activation 中 `node_input`、single ThoughtEvent `node_recall`、`node_feedback`、incoming edge 与 retained `node_state` 汇入同一 node accumulator，Thought token 与 Action 只是同图 readout；feedback plasticity 已直接写 lifetime learned deltas，global modulation 当前固定为 `mean(expressed node_state)` baseline。当前 recall 仍是 latest strict-prior 的 single-coordinate/single-ingress bootstrap，multi-history/read-head 尚未成为通用能力，未来扩展不得由实验 harness 指定“正确历史事件”。

### 6.2 客观事件轨迹（Objective trace）

结算后，runtime 可以追加一条有界 event record，包含：

- event identity 与 tick identity；
- 参与者的稳定 subject identity；
- 已执行 action 与物理 target；
- Objective-Fact 的 pre/post 值；
- 实际 content 或 signal provenance；
- graph 产生的有界 continuous token；
- 由物理过程定义的 parent/source event reference。

trace 不保存完整 graph 执行路径。

### 6.3 局部资格痕迹（Local eligibility）

graph-owned node/edge eligibility 只能由实际发生的有界 activation 或 transmission 产生。其 decay、expiry、checkpoint、clone 和 clear 都必须有明确生命周期规则。eligibility 不复制进长期 event history，也没有固定价值含义。

### 6.4 延迟关联（Delayed association）

后续 event 可以从同一稳定 subject history 中请求一个有界历史 candidate。candidate admission 由声明的 delay、nonzero-token、threshold 与 control-port 规则控制；assignment 可以为空。

association 只记录 identity、tick、delay 与 similarity，不表示因果性、正确性、价值或语义等价。

### 6.5 调制提案（Modulation proposal）

只有仍存在合格 local carrier 时，有界 delayed association 才能提出 target family、carrier 与 signed delta。proposal generation 与 parameter update 必须分开。Objective-Fact 保持逐组件，不转换为 reward。

### 6.6 影子事务（Shadow transaction）与受控实时写入（guarded live write）

shadow transaction 在不改变权威参数的情况下验证 target resolution、compare-and-swap 前置条件、delta bound、branch identity 与 rollback。

guarded live write 还要求：显式 opt-in、匹配的 read-only control reservation、later-tick visibility、有界 exposure horizon、rollback 与 export-boundary finalization。存在 pending 或 overdue transaction 时，证据不完整。

当前未实现永久 retention。

### 6.7 客观评估（Objective evaluation）

evaluation 记录 post-commit Objective-Fact，不赋分。live 与 control branch 必须保留逐组件证据、branch identity、source lineage、evaluation cost 与 support。runtime 不自动执行 keep/revert。

## 7. 引导读出（Bootstrap readout）与寻址（addressing）

当前仅用于实验的 bootstrap 可以暴露少量角色中立 graph readout coordinate，并使用 normalized-dot candidate addressing，同时声明 threshold、delay window、runtime tie 时的 latest policy 以及 top-1 selection。

这些是固定工程塑形工具，不是通用 attention 架构。coordinate、score、rank、margin、winner age、reuse 或 basin occupancy 都没有固定主观含义。

runtime score comparator 是 selection semantics 的唯一权威。分析专用 tolerance 或 bin 必须明确标记为诊断，不得替代 runtime tie 语义。若 checksum-bound 证据证明诊断分类与 runtime 语义不一致，可以通过 qualification overlay 修正资格解释，但不得改写历史产物。

### 7.1 Categorical sampling trace

policy action sampling 仍由现有 action system 权威拥有。可选 trace 只能记录实际采样核的完整 mask、logits、probability、CDF、counter-based key/draw 和 selected interval；不得重新采样或修改 action。trace 不属于 Subject VM state、checkpoint、branch identity 或演化成本。其唯一用途是支持后续只读 action-boundary 审计。

### 7.2 Activation contribution trace

可选 activation contribution trace 只能消费同一次权威 activation 已产生的执行中间量，记录 node activation、edge transmission、output gate contribution、action-port 聚合和 active temporary-write/control-reservation lineage。writer 不得重新执行 graph、读取随机流或修改 node/edge/output。

trace payload、pending join 状态和 writer lifecycle 都不属于 Subject VM storage、configuration identity、checkpoint、clone 或 branch identity。event identity 可以在 intent 建立后由 observation 层补齐，但不得回写 runtime cognition。

该 trace 只是执行 contribution decomposition，不是 causal attribution、credit assignment、价值解释或 retention 依据。只有通过 action、RNG、checkpoint state 与 branch identity 中立性门后，才能用于后续只读分析。


### 7.3 ThoughtEvent T1 当前机制与通信的未来边界

T1 已增加与现有 graph-produced continuous token 同源的统一 ThoughtEvent arena。事件核心只包含 token、tick、entity/subject/event identity、expiry 和 parent DAG metadata；不包含 action、Objective-Fact、value、confidence 或 modulation 结果。现有 delayed-association trace 继续保持原合同，不被 arena 替代。

arena 默认关闭且有界。启用后属于 normalized configuration、checkpoint、clone 和 branch identity；禁用精确默认值会从 canonical payload 移除。parent 必须属于同一 subject、已经保留且早于 child tick；禁止 self-parent、same-tick parent 和 child append 时覆盖 active parent。当前 T1 runtime 不读取 arena，所有自动产生事件的 parent_count 为 0。

T2 已只读审计当前 fixed-bootstrap token：重复坐标负对照在九 seed 中稳定坍缩为 centered rank 1；rank-two 候选避免精确重复并保持 centered rank 2，但连续同主体 token 仍高度相似。

T3 已实现最小前向 recall。每个主体只读取最近一个严格早于当前 tick 的 retained ThoughtEvent；selector 确定性运行，不使用 query network、随机检索、temperature 或固定认知角色。recalled coordinate 通过最多一条 `node_recall_port`/`node_recall_gate` 进入普通 graph node，commit 时将实际 selected event 记录为 parent DAG edge。正式 control 证明 content、selector、parent linkage 和计数成本可分离，且 readout-only ingress 不改变 action/event 语义。

T4 已证明该历史内容可跨 observation gap 恢复，但同时形成单 root、单 parent 的机械 scalar echo。T5 在固定实验图中把 parent coordinate 31 依次送入 tanh recall node、phase-ordered edge 和 tanh integrator，再产生 child coordinate 31；图路径可精确重建，且不能由一个固定 scalar parent 系数精确替代。T6 进一步把 parent coordinate 31 与独立 current signal-1 经两条普通 graph path 组合为 child coordinate 29；移除任一来源都会改变全部预注册组合事件，routing/content/equal-cost controls 均按声明工作。

当前机制仍受 T2 低秩边界和每代单 latest-parent lineage 限制；T8 已证明八代 fixed-graph processing 与 gate-dependent dynamics，但仍未证明 branching、多历史 parent、开放式链动力学或可演化 recall 结构，也不证明完整思维链、分布式认知、语义记忆或语言。未来能力不得把极短暂思维链和较长期记忆拆成两套 token；二者必须共享统一 ThoughtEvent vector、identity、lineage、comparator 与 graph ingress，只能通过生命周期、索引、容量和访问成本连续分化。

FB-I1/FB-I2 另提供默认关闭的 one-step feedback ingress：上一条 settled actual-Action one-hot + 21D Objective-Fact 只在下一 tick 经 `node_feedback_port/node_feedback_gate` 进入普通 graph；A9/A6 的 delayed low-semantic interaction carrier 可按 reception capacity 全量追加到同一 ingress，不允许 Top-k/latest/causal-event 选择。原始 reception slots 逐事件保留；默认 positional routing 保持旧 checkpoint/config 行为，显式 `permutation-invariant-interaction-family-sum-v1` 则把 hereditary interaction port 的 slot index 解释为中性的同族编码：presence 或 signed-delta coordinate 对当前全部 slots 求和后供该 path 读取，从而保持全事件输入而去除同批次位置编号依赖。默认关闭的 `distributed-endogenous-feedback-plasticity-v1` 在此基础上提供 selector-free 三因子 lifetime plasticity：当前反馈必须实际经过普通 feedback port/gate；当前 graph 激活只产生 role-neutral endogenous modulation；该 modulation 只并行作用于 activation 前已经存在且仍有效的全部 node/edge local eligibility，并按统一 L1 envelope 比例缩放，绝不选择单一历史 event 或 target。local eligibility 默认沿用 single-exponential scalar；显式 `dual-exponential-role-neutral-basis-v1` 时，每个 carrier 同时维护 slow=`d` 与 fast=`d²` 两个时间平移不变指数基，所有 local mark 对两基同值写入，结构只遗传一个有界 signed temporal mix，实际 plasticity 读取 `slow + mix*fast`。它允许演化形成一般性时间滤波，但 runtime 不保存 response/contest/phase/event identity，不拥有 fixed window 或 historical selector；`mix=0` 与旧 scalar slow trace 等价。写入发生在本 tick Action potentials 形成之后，只能影响未来 Action；raw carrier sign/value 不直接决定 update sign。实际更新 target 数承担内容无关 energy debit；出生时只允许 generic eligibility participation/gate/temporal mix 做 stable-identity bounded mutation，slow/fast 动态 basis state 与 learned delta 都清零。遗传 `node_bias/edge_forward_gate` 与 lifetime `node_learned_bias_delta/edge_learned_forward_gate_delta` 明确分离；dual basis 动态 state 进入 checkpoint，旧 snapshot 无新字段时零填充，旧 scalar config canonical identity 不因新默认字段漂移。该机制只资格化可演化 feedback-learning substrate，不代表已出现 RL、价值、正确归因或适应性行为。F1-v12 的长程 negative 还确认 local eligibility owner 本身跨不过 ordinary categorical sampling：activation 内的 node/edge activity trace 在最终 Action sample 之前已提交，因而不能表达 sampled decision 的 policy 因果方向。新增默认关闭的 `sampled-categorical-output-score-v1` 将 sampled-policy decision trace 独立于 local-activity trace：sample 后按 categorical score residual 与 output-node 局部导数写 slow/fast decision state，当前 Action 已定且不能被该 trace 回流；commit 不消费 outcome/feedback/phase/value，未来普通 delayed feedback modulation 才能在 `sampled-policy-decision-v1` readout 下使用 prior decision trace。该动态 state checkpointed/clone-safe、出生清零；旧 snapshot 缺字段零填充，禁用时 canonical identity 不漂移。F1-v13 scale8×1024 的 8-source 长程已表明这个 owner 具有真实行为 mediation 增益（aggregate `3849/140642=2.7367%`，7/8 source 高于 v12），但生态方向仍混合；进一步复审发现 v13 只把 score trace 写到 Action-output node bias。v14 新增默认关闭的 `sampled-categorical-causal-ancestry-score-v1`：activation 只在该 schema 下构造非持久化 same-tick causal tape；sample 后把同一 categorical score residual 沿实际执行的当前 tick 图反向累计到有资格的 node bias 与 edge forward-gate。仅 delay=0 且 source 已在当前 tick 执行的 edge 才把 adjoint 继续传给 source node；delay>0 edge 可按实际 previous-state input 获 gate credit但不跨历史 state；activation/output/bandwidth clip 边界均 fail-closed。tape 不序列化，未 commit 的 partial policy phase 禁止 checkpoint/clone；commit 后普通 decision slow/fast state 才可被后续 delayed feedback modulation 读取。它不读取 world outcome、feedback、phase/event identity、reward/value、A7/K3，也不选择历史事件，因此属于 sampled policy event 的 causal owner 扩展而非 reward backprop。 v14 scale8×1024 screen 已得到 `4508/144586=3.1179%` aggregate paired Action divergence，并出现alive/birth/resource分别6/8、6/8、5/8 source正且三项median均正；因此当前node/edge sampled-policy ancestry能力冻结，不再增加credit depth。下一步6201～6208独立复现只检验selection方向，不改变本节storage/runtime ownership。路径 B 另允许 `all-held-response-copies-v1` 复用 K1/K2 observation：按 holder 的稳定 copy 顺序把全部可持有副本投影为固定 slots，每 slot 仅含 32-bit context key bits、8D Action one-hot 与 5D objective outcome；slot 数必须覆盖 `holder_capacity_bytes / minimum_copy_bytes` 的物理上界，否则 config/runtime fail-closed。该 ingress 不做 current-context match、Top-k、best-response、confidence ranking 或 outcome scalarization，并要求旧 knowledge policy residual/sparse-selection owner 不参与 active Subject VM 主路径。归因边界必须与生态 leverage 分开：ordinary SUBJ-OI1 settlement 当前发生在 canonical-Action Objective-Fact snapshot 之前，因此 requester material/integrity consequence 不属于同 tick FB-I1 fact；而 responder 在前一 tick 通过 SUBJ-OA1 建立的 custody state 可在下一 tick 条件化另一主体的 OI1 consequence，届时原 response event 又会被新的 one-step feedback 覆盖。ENV-E3A 因而只增加 observer-side custody causal provenance edge，不能把它误称为已资格 credit owner； A4 specificity gap 后新增的 `carrier-side-object-interaction-event-v1` 目前也只是一条低语义 subject-boundary materialization substrate：ordinary OI1 对当前 carrier relation 的 interaction 可形成 sparse event，carrier values 仅为 interaction presence 与 realized material displacement magnitude；relation/event identity 不进入 carrier，requester damage/failure/conditioning provenance/value 均不携带，且尚未接 Subject Graph； A6 又增加默认关闭的 bounded reception owner：materialized event 在 settle tick 不可同 tick消费，只在下一 tick activation 前成为 reception，并以固定 per-subject capacity/retention 管理；死亡清空、出生不继承、clone/checkpoint 保持 lifecycle，内部 identity 不进入 carrier。该 owner 后续已通过同一 FB-I1 feedback vector 的全量 interaction-event slots 获得普通 graph ingress，但不拥有 attribution selector；credit/modulation 只能由上述 selector-free feedback plasticity 从普通 graph activity 内生形成； CAT-A9 ingress substrate 复用同一 owner 而不复制队列：`interaction_event_reception.carrier_schema` 默认保持 A5 magnitude 并在 canonical config 中剥离默认值，只有显式 signed schema 才使 ordinary OI1 adapter 自动 enqueue A8 signed settled relation delta；因此旧 A6 identity 不漂移，signed pending/reception 也直接继承 A6 的 checkpoint/clone lifecycle； CAT-A7 前置进一步确认 next-tick reception 不能直接查询“当前 relation candidate”：ordinary OI1 在同 tick OA1 之前结算，若后半 tick OA1 改写同 relation，当前候选会变成 consequence 之后的未来 Action。为此新增独立 bounded superseded-effect history 与 as-of-interaction binder，规则为 `effect_tick < interaction_tick <= superseded_tick_if_any`；旧 current-candidate API/语义不变，binder 仍无 consequence value、evaluator event-ID、graph 或 credit consumer；FB-I2 的 port/gate birth mutation 由 stable identity 派生且有界，active feedback path 按数量承担内容无关 physical debit；3/3 controlled 16-lineage×4 replacement 已资格化 hereditary/cost substrate，但真实生态 turnover/selection 仍未资格。communication interface 属于统一图与物理 SignalEvent channel 的边界，不拥有对象指称、词义、价值或语法。COMM-C1/C2 将 direct receiver 分成中立 `ReceivedSignalEventBatch` 与 ingress adapter；COMM-C3 增加默认关闭的 `node_signal_port/node_signal_gate` sender readout，使 node state 通过有界、可继承、可 mutation 的三坐标 carrier projection进入既有 direct transport。C6b role-neutral direct-only 路径移除designer resource/danger/social公共广播，并禁止direct carrier进入legacy inherited-policy语义summary。COMM-C7再增加独立 `node_target_port/node_target_gate`，只对现有 sampled partner slots 产生有界score；候选identity、语义角色与carrier内容均不参与target projection，active target path有独立物理成本。candidate discovery仍不是Subject Graph所有。SignalEvent metadata不改变16-port输入、不参与attention排序；structured ingress、evolved-communication生态选择和语言仍未实现。

## 8. 仅用于实验的干预

冻结协议需要因果操纵时，runtime 可以暴露明确的 experiment-only policy。当前实例包括 subject-time coordinate identity 与 cyclic donor alignment mode。

experiment-only intervention 必须：

- 默认关闭；
- 进入 normalized configuration 与 branch identity；
- 保持协议声明的 candidate opportunity 与 compute/storage budget；
- treatment 与 control 尽可能共用同一实现路径；
- 证明操纵实际发生；
- 不增加语义化价值或生产 policy。

这些 policy 是科学仪器，不会自动成为可演化机制；A0～A9 objective provenance/effect history/A7 binder、ThoughtEvent ancestry resolver、experiment-only selector 或 historical candidate field 也按同一边界解释：它们可以验证 adapter、因果可观察性、selected-locus 后半链或事后 alignment，但当实验目标是 autonomous attribution / graph-native delayed learning 时，其输出不得参与 Subject Graph 的 candidate/target selection、update sign/magnitude 或 write。

## 9. 安全不变量

VM 必须通过机械约束或测试保证：

1. 不允许尚未实现的后果在同一 action phase 回馈当前动作；
2. 诊断标签不得反馈进 runtime cognition；
3. 长期 event storage 不保存完整网络执行历史；
4. token、event、eligibility 与 transaction 容量有界；
5. delayed update 只能在后续 tick 可见；
6. world provenance 不可变；
7. source、configuration、branch 与 checkpoint lineage 必须精确；
8. evidence export 前必须 rollback 或明确 finalization；
9. 不存在隐藏 scalar reward 或 coordinate valence；
10. action-residual path 不能有竞争所有者。

## 10. 发育、演化与成本边界

随机创始者不得支付成熟 graph 的全部成本。成本模型必须区分：

- 未表达结构；
- 已表达结构维护；
- node activation；
- edge use 与 bandwidth；
- 按容量和持续时间计算的 retained state；
- 配置存在时的 cross-region transport；
- delayed update；
- development、duplication、deletion 与 repair。

SG-06A 默认关闭的 role-neutral generic graph birth-evolution substrate允许 node expression/operator/activation-phase/16D generic input/8D Action output 与 ordinary edge expression/routing/gate/delay/bandwidth 按 stable parent/child identity 有界 mutation；节点删除 neutralize incident edge 与该 node 的 specialized ingress，但 recall/feedback/signal/target 端口 mutation owner 不变。`max_expressed_nodes/edges` 是 checkpoint/storage 硬边界，expressed node/edge 按数量承担 content-independent maintenance debit。3-seed clean-graph、16-lineage×4 replacement、selection-off source-health 已 3/3 资格：relation-capable/compositional structure 可达并跨代保留，bounds/cost/repeatability/clone/checkpoint exact；自然选择、useful computation、任意 topology complexity/general robustness 仍未资格，region capacity migration/duplication 与 addressing evolution 仍阻塞。

## 11. 证据与资格

正式证据链为：

```text
合格的独立 source checkpoint
→ 声明的 paired 或 multi-arm branch plan
→ guarded-live 与匹配 read-only control
→ 验证 export 与 finalization
→ integrity assessment
→ source-balanced component assessment
→ frozen result ledger
```

普通独立重复单位是 source checkpoint。同一 source 内的 entity、window、event、coordinate 和 tick 是相关观测。

assessment 必须区分：

- prerequisite/support failure；
- manipulation 或 dose failure；
- identity、lineage 或 export failure；
- observation-coverage failure；
- path-dependent 或 source-sparse effect；
- source-replicated effect。

方向混合的组件不得压缩成隐藏 utility score。

## 12. 实现边界

权威实现位于 `src/se/subject_vm/`，包括：

- configuration 与 port contract；
- storage 与 lifecycle；
- activation 与 runtime orchestration；
- trace 与 delayed association；
- eligibility 与 modulation；
- transaction、guarded live write 与 update safety；
- evaluation 与 export；
- ownership 与 binding。

集成点保持精简：

- 全局配置只拥有版本化 schema；
- runtime orchestration 只调用 phase boundary；
- action policy 消费有界 potential，但不拥有 graph internals；
- checkpointing 委托 graph snapshot/restore；
- evolution 委托 lifecycle，以及获授权后的 mutation；
- reporting 只读。

不得仅因已有相关数据，就把 Subject VM 内部逻辑迁入 social、knowledge 或单体 simulation module。

## 13. 当前能力边界

已实现的底物能力：

- 惰性 graph schema 与 lifecycle；
- 有界 activation routing 与 action-potential output；
- continuous token 与 objective-event trace；
- local eligibility carrier；
- delayed candidate association；
- 有界 modulation proposal；
- shadow transaction；
- guarded temporary live write 与 rollback；
- 无 score 的 objective evaluation；
- paired/multi-arm export、integrity 与 reproducibility assessment；
- experiment-only alignment intervention；
- 语义中立 categorical sampling trace，可导出完整 mask、logits、probability、CDF 与 draw，但不进入 checkpoint 或 branch identity；
- 外部只读诊断研究。

尚未授权或尚未作为通用能力实现：

- 自动 value assignment；
- 自动 keep/revert；
- 永久 retention；
- learned attention/addressing weight；
- online topology evolution；
- 语义化 partner、trust 或 role network；
- communication ecological factorial、structured ingress 与 language mapping；
- Epoch 1 资格或主体性结论。

当前科学前沿和下一任务刻意不写在这里；见 `docs/PROJECT_STATUS.md` 与 `docs/SCIENTIFIC_ISSUES.md`。

## 14. 权威引用

| 需求 | 权威位置 |
|---|---|
| 项目级许可与解释边界 | `PROJECT_CHARTER.md` |
| 跨版本推断规则 | `PROJECT_GOVERNANCE.md` |
| 当前系统依赖结构 | `ARCHITECTURE.md` |
| 机器可读 VM 决策 | `protocols/decisions/subject_graph_vm_*.json` |
| 已冻结 Stage 3C 结果 | `docs/results/SUBJECT_VM_STAGE3C_RESULTS.md` |
| 当前任务前沿 | `PROJECT_STATUS.md` |
| 当前开放问题 | `SCIENTIFIC_ISSUES.md` |
| 尚未实现的 ThoughtEvent 与语言研究合同 | `THOUGHT_EVENT_LANGUAGE_COGNITION.md` |

具体研究中，若自然语言与可执行 decision protocol 冲突，以冻结协议控制执行；二者都不得超出 Charter 规定的解释边界。


## T9 冻结：可演化 recall 结构底物

node recall port/gate 与相关 routing 已暴露为有界、可遗传、可表达、可中和的结构参数。出生 mutation 使用稳定 identity 派生，不消耗仿真随机流；非法 ingress/edge 会确定性中和，结构 mutation 与维护具有计数成本。

该机制只资格化结构底物，不证明演化选择了有用 recall。下一边界为 T10 source-health 与遗传变异审计；仍不开展 multi-head、retention、语言或涌现结论。


## T10 冻结：受控 source-health 与遗传变异

T10 通过正式 birth/death lifecycle 让 16 条 lineage 完成四次全量替换，验证 T9 结构变异的多代继承、表达、中和和成本。人口规模由审计 harness 固定，因此该结果不是自然选择或适应度证据。下一边界为共享 source/checkpoint 下的中性漂移与下游选择分离。


## T11 冻结：共享 source 选择分离

T11 不修改 Subject VM 前向机制，而在共享 snapshot 上比较 neutral、count-only cost、downstream-expression 与 permutation control。downstream-expression 条件响应可重复分离，但 observer score 不属于 runtime value。当前维护成本只分辨 inactive 与 active 单路径，不能区分有效 port/gate/routing 表型。下一步 T12 属于主体能力代码：改进结构成本底物并保持默认关闭中立性。


## T12 冻结：表型敏感 recall 结构成本

T12 在 T9 可遗传结构上增加可选的 `phenotype-sensitive-recall-structure-cost-v1` 合同。启用后，实际 active ingress 才扫描 ThoughtEvent arena；disabled、zero-gate 和 neutralized path 不产生 search/read/ingress。结构成本分为 active path、单 coordinate ingress、gate quanta、routed edge、edge-gate quanta、bandwidth quanta、cross-region edge 和一次性 neutralization。

port identity 本身不被定价，因为当前每条 ingress 都只读取一个 coordinate；identity 与 zero-content control 在结构相同下成本相等。所有成本仍为计数 instrumentation，不扣除 energy，也不进入 Objective-Fact、value 或 action policy。下一边界为 T13 物理成本耦合与消融。

## T13 冻结：共享 source 物理成本耦合

T13 增加默认关闭的 `recall-structure-physical-energy-coupling-v1`。activation 产生结构维护、search、read 与 ingress 的 per-row cost batch，simulation 在普通 tick 末实体能量结算中按声明比例扣除。全分项扣除可由结构分项和操作分项精确相加重建；zero-content 等结构控制和 study-only no-recall 等成本控制用于分离物理扣除与 recalled content。

该机制不使用 Objective-Fact、value、fitness 或 observer score。正式八 tick panel 只排除立即崩落；没有 birth/death，故健康周转与自然选择仍未资格化。下一边界为 T14 shared-source 多代周转审计。

## T14 冻结：物理成本下的真实周转资格失败

T14 在真实 Simulation birth/death 中审计 T13 物理耦合。Accounting-only 在三个 source 中通过既有周转门槛，但 `0.0005 energy/count unit` 的 physical identity、zero-content 与 no-recall cost-matched 三臂均从 tick 120 起失格。三个等成本臂的世界与实体状态精确一致；identity 保留真实 recall parent lineage，而 no-recall control 不建立 parent link。因此 failure 归因于物理成本规模，而不是 ThoughtEvent 内容。

当前 runtime 机制本身仍有效，失败的是该固定换算率在该周转底物上的资格。T15 必须保持 source、门槛和控制不变，仅对事前声明的换算率做资格面板；不得把较低安全尺度称为最优、适应或认知价值。


## T15 尺度面板结果

T15 保持 T14 source、horizon、门槛与 controls 不变。`0` accounting baseline 为 3/3 ready，`0.00003125` 为 2/3 ready，所有更高尺度为 0/3 ready。因此尚无正的 turnover-safe scale；T16 必须在新的、更低预注册区间中继续，不能直接进入 lineage-frequency selection。


## T16 更低成本尺度边界

冻结 source 13701～13703 上，`0.000015625 energy/count unit` 是最高连续通过 T14 健康门槛的预注册正尺度，`0.00003125` 是首个更高失败尺度。该边界尚需 T17 新独立 source 复现，不能直接用于 lineage-frequency 或 cost-mediated selection。


## T17：独立 source 成本边界复现

T17 在新 source 13801～13803 上复测 T16 的 `0.000015625` 与 `0.00003125`。前者只通过 2/3 source，未取得跨 source 安全资格；后者同样只通过 2/3，继续作为非普适安全点。等成本 controls 精确成立，失败不能归因于 recalled content。

下一步只能在相同独立 source 上建立更低的预注册尺度面板。安全尺度恢复跨 source 资格前，不得开展 lineage-frequency 或 cost-mediated selection。


## T18：独立 source 更低成本尺度资格

T18 在 13801～13803 上形成 `0.0000009765625～0.0000078125` 的 3/3 连续安全前缀，`0.000015625` 仍为 2/3。结合 T16 旧 source 面板，当前最高已测试跨面板安全尺度冻结为 `0.0000078125`。等成本 controls 精确成立。T19 可在该尺度下审计共享 source lineage-frequency，但不得预设自然选择、认知价值或 read-head 角色。


## T19 冻结：期末成本方向一致、时间重复资格不足

T19 没有改变通用 Subject VM runtime；它在冻结安全尺度下增加 shared-source experimental controls。physical heterogeneous、zero-content 和 no-recall 三臂保留 phenotype-specific debit；study-only equal-total arm保留每 tick 总扣除，但近似均匀分配到存活实体。

期末 3/3 source 的 living phenotype 分布都向较低结构成本移动，但一个 source 没有在多个预注册检查点重复该联合方向。因此不能将单个期末频率差称为稳定选择响应。T20 只允许时序观测改进，不增加 reward、value、multi-head、retention 或语言机制。

## T20 冻结：密集轨迹仍未形成跨 source 期末稳定窗口

T20 没有修改通用 Subject VM runtime。它保持 T19 的 source、安全物理成本尺度、五臂 shared-checkpoint controls、480 tick 与 mutation-off 合同，只增加每 40 tick 一次的 study-only 只读人口观测。健康门仍只使用原 120/240/360/480 检查点。

三个 source 的期末均出现低成本结构方向，但只有一个 source 形成期末连续 120 tick 的完整支持窗口。另两个 source 呈现中期或后期反转，其中一个 source 的最长连续支持发生在早期而非期末。因此当前证据只能说明表型成本方向可出现并反复消失，不能把 lineage depth、期末频率或单个稳定 source 解释为统一选择响应。

T21 只允许增加 phenotype-specific birth、death、survival、lineage extinction 与 expansion 的可审计分解；不得改变 safe scale、source、horizon、控制或健康门，也不得引入 reward、value、multi-head、retention 或语言。


## T21：study-only 人口流可观测性

T21 不增加 Subject VM 节点、edge、recall path 或运行时状态。实验 runner 在每 tick world commit 后读取 canonical BirthAllocationPlan 与 DeathEventPlan，并用 stable entity/lineage identity 将出生和死亡归入 frozen founder phenotype。该观测不参与 action、energy、birth、death 或 mutation。

记录同时覆盖 founder/descendant death、living/extinct/expanded lineage，并用累计和 observation-window 两层人口恒等式验证。T21 结果表明 T20 反转可以由真实人口流解释，但不同 source 由不同 birth/survival 组合主导。下一阶段只能做独立 source 复现，不能据此改变 Subject VM 架构或增加多头读取、retention、语言。


## T22：独立 source 人口机制类别复现边界

T22 复用 T21 的 study-only lifecycle observer，不增加 Subject VM 节点、edge、recall path、runtime state 或成本语义。新 source `13901～13903` 的 committed birth/death plans 继续能够精确重建全部 phenotype 人口流与方向切换。

独立 panel 只复现 birth-driven 类别；survival-driven 类别未复现。该结果表明 raw birth/death count 的主导分类仍可能受到不同 phenotype/entity 存活暴露量影响。T23 仅允许增加 exposure-normalized hazard 观测，不允许改变 Subject VM 行为、safe scale、五臂控制、health gates、multi-head、retention 或语言边界。


## T23：暴露归一化人口 hazard 边界

T23 不增加 Subject VM 节点、edge、recall path、runtime state 或成本语义。study-only observer 在每 tick 读取真实 entity/lineage exposure、eligible reproduction state、sampled REPRODUCE intent、resource-qualified intent、committed birth 与 founder/descendant death risk；全部观察都发生在既有 action、cost settlement 和 lifecycle commit 边界之外。

跨 T21 reference panel `13801～13803` 与 T22 independent panel `13901～13903` 的正式结果表明：两个 survival-driven raw-count seed 在 entity-at-risk exposure 归一化后均不再由 survival hazard 主导；三个 birth-driven independent seed 均保留 birth-hazard component。六个 source 中 raw/hazard 类别只一致 4 个，类别与方向同时一致 2 个，并出现 2 个同类方向反转。

physical 与 equal-total control 的 resource qualification、capacity rejection、birth per intent 和 birth per qualified intent 精确一致；birth-hazard 差异定位到 `REPRODUCE intent / eligible entity-tick`。因此当前路径只授权 T24 分解 eligible-state composition 与 policy intent propensity，不授权修改 Subject VM 图、引入 reward/value、多头读取、retention 或语言。


## T24：eligible-state 与 reproduction-probability 中介边界

T24 不增加 Subject VM 节点、edge、recall path、runtime state 或 action-logit route。study-only observer 在 authoritative policy mask 上重建完整 masked `P(REPRODUCE)`，并分别记录 sampled body action 与 final intent。Beginning-of-tick eligibility 仅作为旧 opportunity denominator 保留；正式概率审计使用 pre-step resource metabolism 后的 policy-time mask。当前 runtime 没有独立 reproduction cooldown 状态。

跨六个 source 的 lineage-state common support 均超过预注册 `0.25` 门槛，分解恒等式精确成立。12 个 source×phenotype 组中，共同状态/谱系组成主导 6 组，非共同支持主导 3 组，分类采样残差主导 3 组，同注册 lineage-state propensity 主导 0 组。Subject VM 与 knowledge 对 action logits 的非零注入计数均为 0。

因此当前证据只说明物理成本通过身体/环境状态与谱系组成间接改变 reproduction probability exposure；它不证明 recalled content 形成 policy preference。T25 只能增加 exact registered-state intervention 或 matched-state replay，不允许增加 reward/value、多头读取、retention、语言或 Subject VM→action logits 新路径。


## T25：精确注册状态 matched replay 边界

T25 仅增加 study-only 只读 observer 和确定性 sidecar，不修改 Subject VM runtime schema、graph activation、recall、cost settlement 或 action routing。精确注册状态覆盖 policy-time features、继承 strategy、authoritative action mask、knowledge/Subject VM residual logits 与 temperature；lineage identity 单独注册。

六 source 正式结果显示 physical 与 equal-total 的 exact policy-state 和 exact lineage-state 支持均完全分离。T24 的 coarse registered-cell common support 因而只能作为描述性分层，不能作为精确因果匹配。当前只授权 T26 对 exclusive-support policy-time state 进行预注册 intervention；不授权增加 Subject VM→action logits、reward/value、多头读取、retention、语言或语义状态。


## T26：exclusive-support 固定策略函数干预边界

T26 不增加 Subject VM runtime 路径，仅复用 T25 formal allowed exact states，对冻结的 policy payload 做 study-only 概率重算。same-lineage pair 固定 inherited strategy，只替换 trajectory-state components；cross-lineage donor 固定 physical target state，只替换同 phenotype 的 inherited strategy。

96/96 T26 pairs 全部可达并精确重建，`REPRODUCE` strategy row 是最敏感 action component。T27 的 L2=0.08 transient row 干预未跨越 categorical draw；T28 的 L2=0.08～0.40 面板最多只有 donor 2/6 crossing，最高剂量的 equal-dose orthogonal 同为 2/6。

T29 不执行新的 world intervention，而是用 exact uniform draw、masked logits、CDF 和 source-specific gene bounds 解析首次 categorical crossing。plain/traced baseline 在 6/6 source 中 world-exact，且闭式 solver 精确重建 T28 全部 source×dose crossing。donor direction 在 5/6 source 内可跨，但只在 3/6 source 中比 orthogonal 更接近 boundary，未达到 4/6 方向特异门。当前 donor-direction route 关闭；不自动授权 T30，也不授权追加剂量、延长 horizon、整 strategy/genotype 替换、Subject VM→action logits、reward/value、multi-head、retention 或语言。

## SG-03 controlled re-encounter 的 source-commit 边界

受控输入可以在不修改 Subject VM 状态语义的情况下生成 exact categorical re-encounter，但 retention source 不能仅由 `transaction_prepared` 定义。若同一 target 已存在 pending temporary write，新 proposal 仍可通过 binding/update/transaction preparation，却不一定获得新的 live-write ledger entry。后续 retention 资格协议必须把 ledger-backed commit availability 与 target isolation 作为预注册完整性门；不得根据正式结果后验改选 source event。
