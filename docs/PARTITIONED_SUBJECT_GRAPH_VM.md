# 分区式 Subject Graph VM

状态：**当前机制合同**
合同代次：**v1**
仓库审查版本：**v0.200**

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

统一 ThoughtEvent arena 保存 graph-produced pre-action token、稳定 event identity、tick/expiry、`cognition_ordinal` 和 parent DAG metadata。legacy forward recall 是 latest strict-prior / single-ingress bootstrap；已有 opt-in schema 允许 current-fact/latent-token query、single selected-event 的 bounded multi-coordinate ingress、request carry、same-world-tick microstep 与 intermediate ThoughtEvent persistence；v0.230 的 R4 schema 允许一次 activation 读取最多 K≤4 个 distinct strict-prior event token block，并保留逐事件 identity/parent provenance。该 component 不提供 Goal、comparison 或 generic operator。

该路径：

- 默认关闭；
- 不读取同 tick 新事件；
- 不拥有 query network、随机检索、temperature 或固定认知角色；
- 不直接写 Objective-Fact、value 或 action outcome；
- actual selected parent 只作为 ThoughtEvent lineage 记录；
- 属于 config/checkpoint/clone identity；
- search/read/ingress/parent-link 有独立计数成本。

legacy schema 每次 request 仍只选择一个历史 event，request 只保存一个 excluded event identity；v0.230 的 opt-in R4 schema 可在一次 activation 选择最多 K≤4 个 distinct strict-prior events 并保留逐事件 identity。R2 已增加独立于 ThoughtEvent core 的 opt-in bounded entity/relation address view：它可保留 current/provenance-resolved identity 与 explicit event endpoints，v0.225/v0.227/v0.230 已把显式 selected identity/provenance 逐条写入既有 view，但 current fact、visited-chain 与 multi-history/multi-head 仍不存在。graph retained node state 可承载额外时间信息，但当前执行只实际读写 state coordinate 0；配置允许的更宽 `node_state_width` 不得被解释为已实现多 item recurrent state。历史 T3～T8 及后续 recall mechanism 的资格与数值不在本文维护，见 `docs/results/` 与 machine ledgers。

PRED-CTX0 之后需进一步区分 **memory selection bandwidth** 与 **token read bandwidth**。ThoughtEvent token 已可保存多个 graph-produced latent coordinates；若 goal/desire/intermediate solution 已形成于该 latent state，不应复制成新的 Goal owner。当前 T3/PRED-CTX0 的主要结构限制之一是 single ingress path：一个 selected ThoughtEvent 即使含多个相关 latent coordinates，也只能通过一个固定 `node_recall_port/node_recall_gate` 回到 live graph。后续扩展必须新增 opt-in bounded schema，保留旧 single-path schema 的冻结语义；branch-specific predictor/solver 只可产生共享 recall request/query，不得各自拥有 memory selector。

下一 prediction-context 审查需进一步区分“same-tick ingress 已存在”和“current fact 能否生成本 tick recall query”两件事。目标 causality 是 `current ordinary fact -> bounded read request over strict-prior ThoughtEvent -> recalled vector + current fact -> full activation`。如果 runtime 目前仅无条件 latest-prior read，则它虽是 same-tick ingress，也不能被解释为 current-fact-addressed recall。不得用读取本 tick 新 ThoughtEvent 或延后一 tick 的方式填补 query。

## 5. 所有权与依赖方向

现有 action strategy 仍是最小可遗传感觉—运动基线。最终 feasibility mask、categorical sampling、intent execution 与 world settlement 仍由物理 action 系统权威拥有。solver-facing candidate/prediction 若要形成 residual，必须位于最终 mask 之前并保存 `Action + target + bounded arguments`；当前 production projection 只覆盖有限 Action identity，不能声称已满足该合同。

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

零延迟 routing 只能指向允许的更早 activation phase。其他 recurrence 必须读取上一个保留状态或明确 delayed edge。普通 activation 中 `node_input`、selected ThoughtEvent `node_recall`、`node_feedback`、incoming edge 与 retained `node_state` 汇入同一 node accumulator，Thought token 与 Action 只是同图 readout；feedback plasticity 已直接写 lifetime learned deltas。`mean-expressed-v1` 保留为历史兼容的默认 modulation readout；`non-action-feedback-causal-subgraph-mean-v1` 只把当前 tick 中实际非零的基础 Objective-Fact feedback path 作为 causal root，并沿当前 tick、zero-delay、nonzero-gate graph path 扩展 readout mask；SG-12C 候选 `fact-causal-node-gated-readout-v1` 复用同一 causal mask，但只让 `node_modulation_gate != 0` 的节点拥有显式 readout 权重，并以 `Σ(gate·state)/Σ|gate|` 聚合。own-Action one-hot 不能单独建立 modulation root，但可以在 fact-causal graph computation 中经普通 edge 参与；interaction-event 扩展 carrier 当前也不自动取得 modulation-root 权限。

legacy 认知 microstep 仍由 request bool 选择 continuing rows，并在 no-request 时 early-stop；这是旧 scheduler 事实，不是 semantic completion。R1 已增加独立 default-off seam：每 activation 最多发出一条 ordered cognition operation，以 checked `cognition_ordinal` 保留 successive graph causal order，所有 active rows 执行完整 fixed internal-step budget，由 budget/world boundary 截断。operation silence 只影响首个 Shared Recall consumer，不使用 legacy `requested_rows_by_step`、priority 或 stop 解释。当前 seam 尚无 generic route/address；未来多输出不得先按 port 求和或 adapter argmax 后丢失 emission order。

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

Objective trace 允许记录 value-neutral 的 source/target/participant-addressed interaction facts（例如 transfer、signal、attack、offspring emergence 的客观身份与 delta），只要这些字段由普通物理 owner 产生且不编码 friend/enemy/trust/utility。若这些 facts 进入 Subject Graph，数值尺度与 entity addressing 必须经中立 adapter；adapter 负责 transduction/normalization，不拥有关系意义或价值。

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


### 7.3 ThoughtEvent、feedback 与 communication 边界

ThoughtEvent core 只包含 token、tick、entity/subject/event identity、expiry 与 parent DAG metadata；不携带 Action outcome、Objective-Fact value、confidence、reward 或 modulation 结果。arena 与旧 delayed-association diagnostics 是不同 owner。

ordinary feedback ingress 由上一条 settled Action one-hot、Objective-Fact 和已授权的低语义 interaction carrier 组成，只能在严格更晚 tick 经 `node_feedback_port/node_feedback_gate` 进入同一 graph。interaction event 的 event/relation identity 仅供内部 routing/join，不进入低语义 carrier；permutation-invariant family routing 只聚合同族 coordinate，不执行 Top-k/latest/causal-event 选择。

`distributed-endogenous-feedback-plasticity-v1` 使用普通 graph activation 形成 role-neutral modulation，并作用于 feedback 到达前已经存在的有效 eligibility。遗传 base 与 lifetime learned delta 分离；动态 eligibility/learned delta 出生清零。modulation readout 有三个版本化 schema：历史默认 `mean-expressed-v1` 在任一普通 feedback path 路由后读取全部 expressed node state；SG-12A 的 opt-in `non-action-feedback-causal-subgraph-mean-v1` 要求基础 Objective-Fact path 本 tick 实际非零，并读取其当前 tick zero-delay causal subgraph；SG-12C 候选 `fact-causal-node-gated-readout-v1` 保留该 causal-root 边界，但 readout ownership 由节点自身的 `node_modulation_gate` 明确表达，zero gate 的普通 downstream computation 不自动参与 modulation，非零 gate 通过绝对权重归一化加权和聚合。后两者均没有固定 good/bad sign：Objective-Fact 只是 root，node feedback gate/operator/graph edge/readout gate 共同决定状态与符号；反转普通 graph feedback gate或 readout gate 都可以在 Objective-Fact 不变时反转 modulation。可选 slow/fast temporal basis 只提供一般时间滤波，不保存 response/contest/phase/event 标签。

sampled-policy eligibility 是独立于 local-activity trace 的 stochastic policy owner：ordinary categorical sample 完成后，记录 sampled Action 对 output node 或 same-tick causal graph ancestry 的 policy score contribution。它不读取随后 outcome、feedback、value、A7/K3、ThoughtEvent identity 或历史 selector；当前 sampled Action 不可被该 trace 回流。

interaction reception、effect history、as-of binder 等 observer/adapter seam 可以支持 objective correspondence 和 delayed event routing，但不拥有 autonomous attribution 或 update authority。任何 experiment-only selector/candidate field 都必须遵守第 8 节探针边界。

communication interface 复用统一 graph 与物理 SignalEvent channel：receiver adapter、sender projection、target projection 可以独立存在，但只负责中立 carrier/transduction/routing，不拥有对象词义、价值、语法或社会角色。structured ingress、language mapping 和更高层 communication selection 是否资格属于研究合同/results，不属于当前机制声明。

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

默认关闭的 role-neutral generic graph birth-evolution substrate允许 node expression/operator/activation-phase/generic input/Action output、`node_retention`、graph-owned `node_modulation_gate` 与 ordinary edge expression/routing/gate/delay/bandwidth 按 stable parent/child identity 做有界 mutation。`node_retention` 仍使用既有 `[0,1]` runtime 合法区间；其 mutation 默认概率为 `0`，只有显式 opt-in 才产生 standing variation。节点删除必须 neutralize incident edge 与该 node 的 specialized ingress；recall/feedback/signal/target 端口仍由各自 mutation owner 管理。`max_expressed_nodes/edges` 是 checkpoint/storage 硬边界，expressed node/edge 按数量承担 content-independent maintenance debit。region capacity migration/duplication 与更一般 addressing evolution 仍不属于当前通用机制。

**未来架构边界（非当前 VM 机制）**：Genome/development 与 heritable graph ownership 已拆到 `docs/alignment/SUBJECT_GENOME_DEVELOPMENT_ALIGNMENT.md`、`docs/alignment/SUBJECT_GRAPH_OWNERSHIP_ARCHITECTURE_ALIGNMENT.md`。当前 `SubjectVMStorage.structural_array_names()` 仍是实际结构继承权威，newborn 的 dynamic node state、eligibility 与 lifetime learned delta 仍按现有 lifecycle reset；代码中不存在 latent owner gene、birth owner compiler 或 lifetime owner refresh。未来若独立准入，第一候选也是在出生时把遗传 ownership geometry 编译为实体一生固定的逻辑 owner manifest，而不是在本合同中偷偷改变 storage/layout。fully dynamic owner refresh 的 stable-id、credit snapshot、transaction 与 state migration 方案只记录为长期设计，当前明确未实现。

## 11. 机制证据接口

VM 只提供可被外部 study 审计的 identity、trace、cost、checkpoint、intervention 与 observer seam；**如何构造独立 source、paired arms、qualification gate 和 frozen assessment 不由 VM 文档定义**。科学证据规则见 `docs/PROJECT_GOVERNANCE.md`，冻结结果见 `docs/results/`。

VM 自身不得把 assessment、source-count、result label 或 observer utility 写回 runtime state。

## 12. 实现边界

权威实现位于 `src/se/subject_vm/`，包括：

- configuration 与 port contract；
- storage 与 lifecycle；
- activation 与 runtime orchestration；
- bounded entity/relation structural working set、neutral ingress 与 operation reference binding；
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
- default-off E6 per-match emission-credit lifecycle envelope：复用 E3 snapshot、E4 settlement binding 与 E5 plasticity owner，matched subset 以 structural sidecar 保留 serial/staged tick/ordinal/owner identity，下一 activation 的时间、row 与 owner 校验失败则 fail-closed；不提供 natural evaluation context、Goal/value 或 selection；
- delayed candidate association；
- 有界 modulation proposal；
- shadow transaction；
- guarded temporary live write 与 rollback；
- 无 score 的 objective evaluation；
- paired/multi-arm export、integrity 与 reproducibility assessment；
- experiment-only alignment intervention；
- 语义中立 categorical sampling trace，可导出完整 mask、logits、probability、CDF 与 draw，但不进入 checkpoint 或 branch identity；
- 外部只读诊断研究。
- default-off 的逐 activation ordered cognition operation carrier、Shared Recall consumer adapter 与 fixed-budget all-active-row scheduler；
- default-off bounded entity/relation working-set owner、masked partner identity/energy ingress、structural sidecar、exact-one graph reference binding 与 lifecycle/checkpoint route；
- default-off current-observed entity-targeted `MOVE_SOCIAL` mediation：只消费 ordinary policy/graph candidate route 已选 stable target；target 必须 exact-match 本 tick detected partner 与 live world identity，invalid/self/dead/remapped/not-current → `INVALID_TARGET` 且不 fallback。valid target只提供 direct/minimum-image bearing，co-located仍是 paid attempt；ordinary movement cost继续唯一结算，v1 与 SUBJ-OM1互斥。该 substrate 已通过0.279.0 bounded FULL，但不拥有 target preference、mate semantics、nonlocal tracking、contact/reproduction/fitness或Selection结论；

尚未授权或尚未作为通用能力实现：

- 自动 value assignment；
- 自动 keep/revert；
- 永久 retention；
- learned attention/addressing weight；
- Goal 语义与 feasibility/prediction residual 的并存求解路径；default-off composite
  ingress 现在只允许中性 ObjectiveItem、candidate-result 与 entity/relation features
  共存，不提供 Goal owner 或 comparison；
- ObjectiveItem target 与 neutral residual 的 slot binding：v0.250 的 default-off
  addressed input 只追加当前 entity slot 的 one-hot 结构位置；stable identity、subject、
  Action、parent、ordinal 与 provenance 仍是 sidecar，失效/歧义目标全零，不提供目标
  选择或语义 Goal；
- ObjectiveItem parent ancestry 与 neutral item facts 的 slot binding：v0.251 的
  default-off ancestry input 在 target segment 后追加 logical emission-order item-slot
  one-hot；只有 retained parent identity 唯一匹配时置位，parentless/stale/dead/remapped/
  evicted/ambiguous 全零。stable item identity、Action、arguments、ordinal 与 provenance
  仍是 sidecar，不提供 ancestry priority、comparison、Goal 或 generic operator；
- ObjectiveItem candidate context 的 slot binding：v0.252 的 default-off
  candidate-context input 在 target/parent segment 后追加 bounded Action one-hot 与逐
  argument coordinate one-hot/value；按 logical emission order 编码，越界或 invalid
  sidecar 全零。stable identity、semantic role、ordinal、provenance 与 lifecycle 仍是
  sidecar，不提供 candidate comparison、winner、value、priority、Goal 或 generic operator；
- ObjectiveItem relation context 的 slot binding：v0.253 的 default-off
  relation-context input 在既有 target/parent/candidate 段后追加 bounded relation-slot
  one-hot；只有当前 relation table 的 `(slot,event_id)` 精确匹配时置位，mismatch、stale、
  dead、remapped、evicted、越界或 ambiguous sidecar 全零。relation slot 顺序只表示结构
  位置，不是 priority、winner 或 relation 语义；event identity、endpoint、subject 与
  provenance 仍是 structural sidecar，不提供 relation inference、Goal、comparison 或
  generic operator；relation clear/eviction 同步清理绑定 item sidecar；
- v0.254/v0.255 source-first 审查不把 ObjectiveItem 与来源 ThoughtEvent/latent operation
  绑定为 neural float。source-neutral 对照确认当前 ObjectiveItem working-set 写入与
  internal/final ThoughtEvent commit 分属不同 owner seam；existing arena、retained state、
  Shared Recall 与 operation sidecar 无法提供 generic exact item→source join。不得从 row、
  ordinal、emission sequence 或 residual 猜来源，不得 raw-token 回灌、增加第二 memory、
  Goal/read-head/selector 或专用 operator；后续仅可按 v0.255 另立 bounded provenance
  carrier 设计，生命周期与旧路径保持 fail-closed；
- current-fact/Goal/candidate comparison 语义的 automatic selected-recall/multi-evidence working-set 求解，以及 ordinary Action generic target consumer；v0.225/v0.227/v0.230 仅提供显式 identity/provenance 的 bounded 逐事件接线；
- addressed recall 的跨 tick 生命周期目前只有 default-off 的结构校验：consumer 会复核 carried entity/subject 与 relation-event 地址仍存在于 immutable working-set view；这不提供 Goal/candidate 求解或 relation inference owner；
- `Action + target + bounded arguments` 的 pre-mask candidate prediction；
- generic CognitionOperation route/address 与一次 activation 多 operation emission；
- multi-operation trajectory 到浅映射的 production learning/资格；
- online topology evolution；
- 语义化 partner、trust 或 role network；
- communication ecological factorial、structured ingress 与 language mapping；
- Epoch 1 资格或主体性结论。

当前科学前沿和下一任务刻意不写在这里；见 `docs/PROJECT_STATUS.md` 与 `docs/SCIENTIFIC_ISSUES.md`。

## 14. 相关权威入口

- 当前系统级依赖：`docs/ARCHITECTURE.md`；
- Genome / developmental architecture alignment：`docs/alignment/SUBJECT_GENOME_DEVELOPMENT_ALIGNMENT.md`；
- heritable graph ownership / fully dynamic future architecture：`docs/alignment/SUBJECT_GRAPH_OWNERSHIP_ARCHITECTURE_ALIGNMENT.md`；
- machine-readable VM decisions：`protocols/decisions/subject_graph_vm_*.json`；
- 冻结机制/实验结果：`docs/results/SUBJECT_VM_STAGE3C_RESULTS.md`、`docs/results/THOUGHT_EVENT_RESULTS.md`；
- 当前科学前沿：`docs/PROJECT_STATUS.md`、`docs/SCIENTIFIC_ISSUES.md`。

本文不维护全局文档 ownership；唯一矩阵见 `docs/PROJECT_GOVERNANCE.md`。

## 15. 文档边界

本文只描述**当前已经存在的 Subject Graph VM 机制、owner、执行阶段和安全不变量**。不得在本文追加 Txx/SGxx source 数、正式 panel 结果、下一实验步骤或版本日志。

- 冻结结果：`docs/results/SUBJECT_VM_STAGE3C_RESULTS.md`、`docs/results/THOUGHT_EVENT_RESULTS.md`；
- 当前任务与下一边界：`docs/PROJECT_STATUS.md`；
- 当前未解决科学问题：`docs/SCIENTIFIC_ISSUES.md`；
- ThoughtEvent/语言未来研究设计：`docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md`。

## Ordinary prediction lifecycle timing

The existing prediction owner is now reachable from the normal world loop. After the ordinary policy/control stack has produced its final canonical Action, `Simulation` commits the current SubjectVM prediction before intent/world mutation. The already-existing ObjectiveEvent path settles that commitment after the world transition. `action_conditioning_enabled=false` preserves PRED-P1 neutral commitment semantics; Action identity is supplied only to an already Action-conditioned predictor. This wiring is deliberately downstream of Action selection and does not create a candidate selector, value/Q owner, feasibility mask, or same-tick control path.
