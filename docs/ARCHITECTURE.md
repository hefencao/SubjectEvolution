# SubjectEvolution 当前架构

## 1. 职责与权威

本文档只描述项目**当前仍然有效的结构边界**。它不是版本日志、实验报告、任务清单或科学问题列表。

只有跨越引入它的单轮迭代后仍然成立的结构合同才应写在这里。冻结实验结论写入 `docs/results/`；未解决科学问题写入 `docs/SCIENTIFIC_ISSUES.md`；当前工作写入 `docs/PROJECT_STATUS.md`；版本交付历史写入 `docs/CHANGELOG.md`。

核心设计目标是在不预设 reward、人类社会角色或 Objective-Fact 固定语义价值的前提下，支持类似主体的内部组织进行模拟、干预和演化研究。

## 2. 系统依赖图

```text
配置与身份合同
        ↓
环境 / 生理 / 演化 / 分化 / 知识 / 主体
        ↓
运行时编排与 checkpoint 所有权
        ↓
命令行接口与只观察/控制的 GUI bridge

分析 / 实验 → 运行时与领域读取接口
运行时与领域 ✕→ 分析、实验或 GUI policy
```

主要 Python 包布局：

```text
src/se/
├── analysis/          外部、只读或运行后评估
├── cmd/               console entry point
├── differentiation/   可遗传分化机制
├── env/               世界字段与结算
├── evolution/         变异、繁殖与筛选基础设施
├── experiments/       声明式 branch 与 study runner
├── gui/               Python 观察/控制 bridge
├── knowledge/         知识副本转移与验证机制
├── runtime/           权威模拟编排
├── subject_vm/        统一主体图运行时与 trace 状态
├── subjects/          主体所有权与生命周期
└── cfg.py             归一化配置合同
```

独立原生工作区 `src/gui/` 使用自身工具链构建，不进入 `make test` 使用的 Python release-freshness 指纹。`src/se/gui/` 仍是普通 Python 产品代码，继续处于测试和发布新鲜度边界内。

## 3. 运行时所有权

### 3.1 权威世界状态

runtime 拥有 tick 顺序、实体生命周期、随机流推进、checkpoint 边界、branch 身份和最终报告物化。领域系统可以提出 intent 或局部更新，但不得绕过 runtime 的结算顺序独立提交世界状态。

`Simulation.step()` 继续拥有权威逐 tick scientific settlement。粗粒度 `run()` 循环、周期 compact checkpoint、metrics cadence、termination 与 final metadata 已由 `SimulationRunOrchestrationMixin`（`src/se/runtime/run_orchestration.py`）拥有；该拆分把 `sim.py` 从 2499 行降到约 2204 行，包架构 `<2500` 门保持不变，避免以后每次轻微扩展都在阈值边缘修剪。

请求和实际实现必须分开：

```text
policy / graph 输出
    → requested action 或 requested resource vector
    → 可行性、竞争与世界结算
    → realized action、transfer、resource 与 objective event
```

requested value 是因果意图，realized value 是受约束结果。分析或信用归因不得用后者替代前者。

### 3.2 Backend 合同

- 高层默认值是 `auto`，并必须记录实际解析到的 backend；
- `cpu` 是权威语义参考；
- 加速 backend 必须保持 checkpoint 权威状态和报告边界；
- Subject VM 保持 host-authoritative，但允许嵌入 `gpu-hybrid-accelerated` world：GPU observation/policy 热路径只在显式 host boundary 下载 Subject VM 所需 observation，Subject VM action potentials 再回送 GPU policy sampler；不得因 Subject VM 启用而把高层 `auto` 静默降为 CPU；
- parity 是验证边界，不是科学干预；
- allocator cache、编译产物和设备可用性都是工程因素，不得解释为生物或认知效应。

### 3.3 Categorical sampling 观测 trace

可选 categorical sampling trace 直接消费实际采样核已经计算出的 action mask、masked logits、完整 probability/CDF、counter-based random key、uniform draw 与 sampled interval。它默认关闭，不进入 configuration identity、checkpoint state、clone state 或 branch identity，也不向 runtime 反馈。CPU 与 GPU 只允许在相同采样语义下导出这些字段。

### 3.4 Subject VM activation contribution 观测 trace

activation executor 可以在明确启用时返回同一次权威执行的 node、edge、output-port 与 temporary-write contribution 记录。独立 observation writer 负责 JSONL、manifest 与 event identity join；`Simulation` 主编排不拥有文件输出实现。

该观测状态不进入 normalized configuration、checkpoint、clone 或 branch identity，不重新执行 graph，也不读取 random stream。它只能重建执行贡献，不能单独证明 causal attribution、价值或信用质量。

### 3.5 报告与 checkpoint 物化

报告和 checkpoint 导出必须在每个 tick 看到同一个权威物化状态。设备镜像可在内部延迟同步，但最终 summary、checkpoint、branch export 和 reproducibility assessment 必须标识物化 tick 与来源。

## 4. 配置、checkpoint 与 branch 身份

配置归一化属于实验身份。研究必须绑定：

- normalized configuration hash；
- source checkpoint 文件与权威 state hash；
- source tick 与 final tick；
- 明确 branch role 与 intervention identity；
- random-stream ownership；
- 允许的配置差异；
- export 与 assessment checksum。

branch runner 只能改变协议声明的因素。无关配置变化、替换 source、事后延长 horizon 或缺失 lineage 字段都会使 paired interpretation 失效。

checkpoint 兼容层只有通过明确的版本化默认值，才能补建旧版本缺失字段。恢复 checkpoint 时不得无声启用新机制，也不得把回收 entity row 的状态继承给新实体。

## 5. 环境与具身底物

世界提供空间持续的资源、地形、信号和材料约束。Subject 机制只能通过现有 action 和 settlement 接口作用于世界，不得直接获得角色奖励。

当前稳定边界包括：

- 多资源通道分别拥有 request、availability、storage、conversion 与 conservation 路径；
- 可遗传 capacity 和 affinity 支付明确结构成本或使用成本；
- 空间资源地理、terrain resistance、signal openness 与局部竞争；
- opt-in `composable-spatiotemporal-four-resource-renewal-v5`：每个资源通道可组合多个零空间均值的 traveling-wave 与 moving-province 分量，各自拥有独立空间参数、周期、相位和漂移；分量只重分布 renewal target，不读取 entity、lineage、group、population 或 outcome，也不静默增加全局物质量；
- ENV-A 已实现 opt-in `sparse-multi-axis-object-substrate-v1`：Environment Object 使用稳定正 `uint64` identity、世界 position、4 维 objective material state 与具名 physical state；配置顺序按 `object_id` canonicalize，runtime 采用独立 sparse store，并进入 checkpoint / clone / run-manifest provenance；
- ENV-A 默认 `disabled + empty` 且从冻结 config identity 中剥离；正交轴只保留为实验/审计投影，不要求一个对象只能属于一个资源维度；
- ENV-B 已实现 opt-in `generic-object-process-operators-v1`：`transfer / transform / decay` 对 material 使用同一 pre-step snapshot 做同步结算，同一 source coordinate 超额请求同比缩放，v1 的 1:1 material amount 在全局守恒到 float32 roundoff；`emit` 只重算 object-local 4D non-material `emission_state`，当前没有传播/observation consumer；process layer 不读取 entity、lineage、group、policy、fitness 或 outcome；
- ENV-C 已在不改变 ENV-B settlement contract 的前提下加入 opt-in `sparse-dirty-scheduler-v1`：material process 按 source object/material coordinate 建 dependency groups，仅遍历当前有库存的 active groups；归零后休眠，只有上游 material delta 再次触达该坐标才唤醒；emit 只在首次或依赖 material 变脏时重算。`eager-reference-v1` 保留为逐 tick 对照实现；当前 `time_skipping=false`，因为任意跨 tick 合并会改变共享 source 的同步竞争语义；
- ENV-D 已实现环境侧 `world state → perception physics → subject-specific transduction → EncodedSensoryObservationBatch`：field 与 local sparse-object observation 分离，配置化 transduction matrix 不等同于 Subject Graph port；稳定 object ID 不对主体可见，legacy policy / Subject Graph 当前均不消费该 batch。后续 Subject Graph ingress 由 `[EVOLVE-SUBJECT]` 单独拥有，物理传播域与主体 input channel/region 不要求永久一一对应；
- ENV-E1 已实现 opt-in `closed-object-material-cycle-v1`：不新增 material operator，而是要求启用闭包时现有 `transfer / transform / decay` 在 `object_id × material_channel` 上形成单一强连通 material-process component；observer-side audit 只核对 participant inventory、既有 float32 roundoff 与 throughput，不读取或调节 entity、alive、population、lineage、group 或 outcome。当前仍无 subject-object interaction；
- ENV-F 已实现 opt-in `abiotic-process-window-gates-v1`：现有 object process 可按 source/transfer-target object cell 采样当前 tick 的 composable `terrain / signal_openness / hazard`，多个 gate 以 AND 组合为物理机会窗口。Gate 只控制 process 本 tick 是否 eligible，不创建/销毁 material、不改变同步 settlement，也不读取 entity/alive/population/lineage/group/outcome；因此 spatial niche composition 是 world-process opportunity 结构，不是人口保护或预设主体价值；
- ENV-E2 已实现 opt-in `conservative-contact-transfer-deposit-v1` 的 subject/object interaction runtime-ownership seam：`contact` 只判定物理接触，`transfer` 在 object material 与既有 `EntityState.resource_store` 间守恒转移，`deposit` 反向转移；carry state 由 `resource_store` 拥有，movement burden 仅在既有 load schema 显式启用时生效。Intent 采用同步 pre-state 多约束比例结算，不扩 legacy `Action`，不读取 ENV-D observation，也不直接进入 policy/Subject Graph；显式 staging interaction 不属于 strict un-intervened evolutionary provenance；
- ENV-E3 已实现 opt-in `identity-preserving-object-custody-v1`：与 ENV-E2 的 material carry 分离，对象 identity 保持并通过 `carrier_entity_id + custody_mode` 表示客观 free/exposed/contained 物理关系。该 carrier relation 不是社会 ownership，也不进入主体 carrier；contained 改变 detection、emission/结构暴露和 contested-access 基础可操作性。对他人携带物先过 sensor-quality detection，再以双方现有 locomotor gene、energy/integrity 与 carrier alive 状态结算 deterministic agility contest；dead carrier 防护为 0，但 custody 在 identity 仍存在时保留于最后位置。ENV-E3A 又补上 owner-neutral `settle_transition`：free/self/other-carrier 都走同一 contact/detection/contest 物理规则，transition attempt 支付统一 energy debit；任意 ENV-E3 custody-transition 或 ENV-E2 material-access 的 contested loss 都走同一 requester integrity consequence；同 tick 指向同一 object 的 ordinary requests 先按 pre-state 分组再做 participant-set deterministic、row-order-invariant 的 symmetric arbitration，单 challenger 精确退化到既有 pairwise logistic；这些均是 objective world physics，不是 reward/value，也不读取 population/lineage/outcome；`attached-contained` 另有 opt-in uniform per-object/tick carrier maintenance energy debit，使 protection 不成为零代价的 always-contained shortcut；当前 object store 另保存“建立当前 custody state 的最近一次 endogenous canonical-action event”observer provenance（event/tick/entity/subject），staging 会清空该 provenance，后续 ENV-E2/OI1 resolution 只读暴露 conditioning event 与 requester direct integrity damage；这些字段不进入 ENV-D、policy、random draw 或 semantic world-state identity，仅为归因审计/未来 eligibility owner 提供客观事件边； A5 后新增默认关闭的 Subject-VM interaction-event reception sidecar：ordinary OI1 的 carrier-side low-semantic event 在 settle tick 只入 pending，最早于下一 tick policy/graph activation 前进入 subject reception；每 subject 固定容量与 retention horizon，按 interaction tick/event identity 稳定排序，死亡清空、出生不继承并进入 clone/checkpoint；relation/event identity 仍只作内部 join，reception carrier 仍仅两维物理量，当前无 graph/policy/credit/modulation consumer； reception config 现增加向后兼容的 carrier-schema 选择：省略/默认时继续 A5 absolute displacement 且 canonical config identity 不变，显式选择 A8 signed-relation-delta 时 ordinary OI1 adapter 自动把 signed settled relation delta 入同一 A6 queue；选择本身不改变 world settlement/random/behavior，pending carrier 已由既有 A6 checkpoint/clone 所有； Subject VM 归因层另增加 `effect-conditioned-eligibility-candidate-v1` 有界候选 owner：它只在主体自己的 endogenous action settlement 实际改变 relation state 时记录 action-event/relation 候选，拒绝 no-op/非 endogenous settlement，同 relation 新 effect 会 supersede 当前候选并按固定 tick horizon 过期；它不消费未来 consequence、observer provenance、reward/value/fitness，也不输入 policy/Subject Graph 或授权 live-write，因此只是 causal-candidate substrate，不是 credit owner； CAT-A7 前置又在其上增加独立 `effect-conditioned-history-v1` 有界 superseded-history sidecar 与 `as-of-interaction-effect-binding-v1` binder：旧 CAT-A2 current-candidate API 不变；历史查询要求 effect tick 严格早于 interaction tick，且 ordinary OI1→OA1 固定相位使“interaction 同 tick 后半段才发生的 supersession”不能反向抢占 attribution。binder 只读 A6 内部 receiver/relation/interaction-tick routing metadata 与有界 effect history，不读 conditioning event identity、requester damage/failure、carrier value、reward/value/fitness，也无 policy/graph/credit/live-write consumer； 归因输入侧另增加纯 materializer `carrier-side-object-interaction-event-v1`：只对 `subject-intent-owner` 的 ordinary OI1、且对象当前由另一实体物理携带时，为 current carrier subject 物化 sparse relation-local event；subject carrier 仅含 `[interaction-presence, realized-material-displacement-magnitude]`，stable relation/event/receiver identity 只作内部 routing/join metadata。它显式不携带 requester identity、requested amount、interaction kind/failure reason、requester integrity damage、conditioning custody event identity、Action ID、reward/value/fitness，当前也无 policy/Subject Graph consumer 或 modulation/live-write；
- SUBJ-OI1 已实现 opt-in `inherited-linear-local-object-intent-v1`：主体以独立 append-only inherited gene block 从 ENV-D encoded object carrier、相对位置/距离和自身 energy/store state 产生 `NONE / CONTACT / TRANSFER / DEPOSIT` intent；非 NONE 只允许对 ENV-E2 contact-reachable slot，stable object ID 仅在 slot 决定后供 runtime resolution 使用，不成为主体输入。当前不读取 Subject Graph、raw object material、reward/utility 或 lineage/group/population/outcome；endogenous settlement 保持 strict provenance，显式 staging 仍是 intervention；
- SUBJ-OM1 已实现 opt-in `inherited-linear-object-bearing-direction-v1`：在 legacy policy 已选出 `MOVE_RESOURCE / MOVE_SOCIAL / FLEE` 后，以独立 append-only 16-gene block 从 ENV-D encoded object carrier、relative bearing/distance 与自身 energy/store state 选择 visible slot 并生成 signed bearing strength；只偏转既有 locomotor vector，不重采样 action category。正/负 sign 均无 world-authored value，stable object ID、raw material、reward/utility、Subject Graph 与 lineage/group/population/outcome 均不是输入；
- SUBJ-OA1 已实现 opt-in `canonical-action-local-custody-transition-v1`：消费已经选出的 canonical Action、其原 resolution success 与 ENV-D 可见 contact geometry，经冻结 8-entry actuator map 映射为 ENV-E3A `none/exposed/contained/release` transition；target 固定为最近的 subject-visible contact slot，stable object ID 只在 slot 已决定后交给 world settlement。owner 不直接读取 Subject Graph、raw material、reward/value、lineage/group/population/fitness/outcome；但它保留 base-action-resolution gate，因此 legacy Action 自身物理语义仍是下一 world-only shortcut audit 必须控制的 confound，当前不授权 catalyst/feedback-learning capability claim；
- 延迟 raw-resource metabolism 和 residual-material settlement；
- 有界 physiology、repair、fatigue 与 messenger state；
- source-health gate：灾难性人口坍塌后，阻止普通机制解释继续进行。

环境多样性和主体能力属于演化代码，而不是普通实验参数。对它们的修改必须在任务树和 Git 标题中使用独立类型。资源通道数量、固定波形数量或单次审计指标都不能替代环境构建；正式多元性解释必须等待对象、过程、terrain、signal、hazard、部分观测与时空过程达到明确阶段门。下一代对象/过程/观测设计见 `docs/ENVIRONMENT_OBJECT_PROCESS_OBSERVATION.md`。

## 6. Legacy 社会与知识基线

material-interest 与 transferred-knowledge 机制保留为固定认知比较基线。它们可以产生延迟且可审计的证据，但不拥有 Subject VM 的主 action-residual 路径。

稳定边界：

- material giving/receiving 与 knowledge verification 在不同通道结算；
- transferred-copy attribution 使用稳定 source identity；
- 证据不得附着到回收后复用的 entity row；
- 缺失历史身份时保留为 orphan，不得重新指派；
- group detection 默认为观察结果，除非另有 Epoch 合同授予控制权。

这些基线不得扩展为第二套竞争主体网络。

## 7. 统一 Subject Graph VM

### 7.1 所有权与拓扑

Subject VM 是一个由稳定主体拥有的、内部带分区的统一 node/edge graph。区域可以提供初始塑形偏置，但不是彼此独立的语义网络，也不构成对认知、角色、利益或价值的证据。

当前图使用固定 topology 和有限状态。topology mutation、region-capacity evolution、developmental expression、migration 与永久 retention 均未获授权。

### 7.2 Activation 边界

activation adapter 读取获准的客观输入端口，按确定性阶段顺序执行通用 node/edge operator，并向现有 action 接口发布有界 residual。action system 仍是 feasibility mask、categorical sampling、intent 与世界结算的唯一所有者。

同一 phase 内的数组顺序不得产生隐藏的零延迟依赖。delayed edge 只能读取明确保留的先前状态。

FB-I1 提供默认关闭的 one-step objective-feedback ingress：每个稳定主体只保留上一条已结算 event 的实际 Action one-hot 与 21 维 Objective-Fact，且只能在严格更晚 tick 由 `node_feedback_port/node_feedback_gate` 读入普通 graph node。A9/A6 delayed interaction reception 可把当 tick **全部**低语义 carrier 按固定 reception slots 追加到同一 feedback vector；原始 slot 仍逐事件保留。默认兼容模式继续按 positional slot 寻址；显式 `permutation-invariant-interaction-family-sum-v1` routing 时，任一 interaction-family feedback port 只表达 presence/signed-delta coordinate，并对当前全部 slots 的同 coordinate 求和，因此 route 不再依赖无语义的同批次位置编号。该模式不做 Top-k/latest/A7-select，也不携带 event/relation identity 或 value。路径 B 可把 K1/K2 当前持有的全部 response copies 按稳定 copy 顺序投影成 `context bits + Action one-hot + 5D objective outcome` slots，容量不足 fail-closed；K3 outcome preference、confidence/current-context ranking、best-response 与 sparse Top-k 均不参与 active Subject-VM 路径。`distributed-endogenous-feedback-plasticity-v1` 只允许实际被 feedback port/gate 路由后的普通 graph state 形成无语义 modulation，并把它并行作用于本 tick feedback 到达前已存在的全部有效 local eligibility；没有单一 event/target selector，raw consequence sign 不直接决定更新方向。eligibility 默认仍是旧 single-exponential scalar；显式 `dual-exponential-role-neutral-basis-v1` 时，每个 local carrier 同时维护 slow/fast 两个无语义指数基：slow 沿用既有 decay `d`，fast 使用派生的 `d²`，每次同一 local activity 对两基写入完全相同的 signed mark；carrier 结构只增加一个可遗传、有界变异的 signed temporal mix，plasticity 读取 `slow + mix*fast`。因此不同 elapsed time 可形成不同 basis ratio，但 runtime 不存 response/contest/phase/event 标签，也没有固定时间窗或历史 selector；`mix=0` 精确退化为旧 slow trace。更新仍在当前 Action potentials 形成后提交并按实际 target 数扣除物理成本。出生只继承/有界变异 feedback/plasticity 结构与 temporal mix，不继承 slow/fast 动态 eligibility 或 lifetime acquired delta；旧配置缺省保持 scalar canonical identity，旧 storage snapshot 缺少 fast/mix 字段时恢复为零。实现上遗传 base `node_bias/edge_forward_gate` 与 checkpointed phenotype delta 分离，activation 只在运行时求和。上述能力只是两条归因路径共享的可演化学习 substrate，不等于已出现 reward/value、强化学习、正确归因或正向自然选择。

F1-v12 长程进一步暴露了一个与 temporal basis 正交的 policy-owner 边界：普通 `mark_node_eligibility/mark_edge_eligibility` 在 Subject-VM activation 内发生，而 categorical Action 由 action system 在 activation 返回 logits 后才采样，因此 local-activity eligibility 天然不知道本次真正 sampled 的 Action。默认关闭的 `sampled-categorical-output-score-v1` 只补这一 stochastic policy 边界：ordinary categorical sample 已完成后，以 `(one_hot(sampled_action)-p)/temperature` 的 categorical score residual 乘 Action-output node 对 logit 的局部可微贡献与既有 eligibility gate，写入独立 decision slow/fast trace；它显式消费“已经发生的 sampled Action”这一 policy fact，但不读随后 world outcome、feedback、response/contest phase、A7/K3 或 value，也不能回写当前 sample。显式 `sampled-policy-decision-v1` plasticity readout 只允许未来 tick 的普通 graph modulation 读取这些 prior decision traces；F1-v13 为隔离 owner 缺口只读 output-node decision trace，并令 edge/local-activity eligibility 不参与该 arm 的 parameter update。出生不继承 decision 动态 trace，旧 config 默认禁用并保持 canonical identity，旧 storage snapshot 缺字段时零填充。
F1-v13 的 512-founder×1024-cycle×8-source 长程把 sampled-policy owner 从“机制存在”推进到“行为 mediation 有真实增益”：aggregate paired Action divergence 从 v12 的 `2725/160444=1.6984%` 提升到 `3849/140642=2.7367%`，7/8 source 的 divergence fraction 高于 v12，但 intact-minus-cut alive/birth/resource 仍跨 source 混合，因此不能资格化适应性选择。源码复审随后确认 v13 owner 仍只给 Action-output node bias 写 score eligibility，无法把已 sampled policy event 的因果 credit 传回产生该 logit 的上游图参数。默认关闭的 `sampled-categorical-causal-ancestry-score-v1` 因而只补 same-tick Subject-VM policy causal ancestry：activation 在 v14 模式生成非持久化 causal tape，记录实际执行顺序、node 局部导数、edge gate/source 局部导数与 output clip 导数；ordinary categorical sample 完成后，score residual 从 Action outputs 沿同 tick 已执行的 delay=0 图反向累计到 eligible node bias 与 edge forward-gate。delay>0 edge 只可按其实际 previous-state input 获得自身 gate credit，不跨 tick 追溯 source node；clip/饱和边界 fail-closed。causal tape 不进 checkpoint/clone，sample 后未 commit 时 checkpoint/clone fail-closed；commit 后只留下普通 slow/fast decision eligibility。该过程不消费 outcome、feedback、phase/event identity、reward/value、A7/K3 或历史事件 selector，当前 sampled Action 已定且不能被回流。 v14 的8-source×1024-cycle screen 已把该shared capability推进到初步selection evidence：aggregate paired Action divergence=`4508/144586=3.1179%`，alive/birth/resource方向为6/8、6/8、5/8 source正且median均正。该证据不改变runtime architecture；credit substrate冻结，下一步只做独立6201～6208 preregistered selection replication，防止把环境改动或继续扩credit与当前selection信号混淆。

### 7.3 长期事件 trace

长期 trace 只保存固定宽度 continuous token 和有限的 post-commit Objective-Fact。它不保存完整执行路径、activation mask、全部 node/edge 身份历史或人类语义标签。

Objective-Fact 是测量值，不是 reward。各坐标保持分离，默认不形成标量价值。

### 7.4 Local eligibility 与 delayed association

短期 local eligibility 只能由实际发生的有界 node output 或 edge transmission 写入，并受 graph flag 与 gate 控制。其正负号是计算方向，不是事件效价。

delayed association 是有限 bootstrap addressing 机制：

- candidate 是同一稳定主体历史中、位于明确 delay 范围内的更早事件；
- normalized visible-token similarity 控制 admission 与 ranking；
- 当前固定 bootstrap 最多使用两个可见坐标和有限 candidate 数；
- 确定性的 latest/top-1 排序只是一项工程基线；
- association 记录寻址诊断，不表示因果真相或价值。

固定 bootstrap 的作用是让早期图塑形可诊断，不代表通用 attention 或最终 general allocator。

### 7.5 参数提案与临时 transaction

graph-controlled readout 形成有界 parameter-family proposal。有效 proposal 必须绑定到精确且稳定的 node/edge target，通过安全复核，并在任何 live write 前进入 atomic shadow transaction。

guarded live write 必须显式启用、具有有限时长并受 rollback 约束。live ledger 记录 transaction identity、target、family、bounded delta、pre/post value、commit tick、rollback due tick 与 finalization status。read-only control 预留匹配预算但不改变参数。

永久 keep/revert、learned weighting、scalar reward 与 retention 不属于当前 runtime。

### 7.6 仅用于实验的 alignment policy

trace runtime 为 subject-time alignment 研究提供明确的 experiment-only association-coordinate policy。identity 与 cyclic-donor 模式共用同一稳定 sort/copy 实现，并精确保留每个 tick 的 float32 坐标 multiset。policy、port 和 origin tick 都必须进入 branch identity。

这些 policy 只用于检验因果路由，不定义生产级 attention 机制。


### 7.7 统一 ThoughtEvent 与最小前向 recall

当前 runtime 提供默认关闭的统一 ThoughtEvent arena。它复用同一次权威 activation 产生的 continuous token，并在 Objective-Fact 与 action 之外保存不可变 pre-action event core。arena 提供稳定 event identity、parent DAG、有界 per-subject 容量、硬 retention age ceiling、生命周期、checkpoint/clone、enabled configuration/branch identity 和计数成本。出生不继承 arena，死亡释放，row compaction 随主体移动。

T3 增加一条最小前向 recall 原语：每个主体确定性选择最近一个严格早于当前 tick 的 retained ThoughtEvent，并通过最多一条声明式 `node_recall_port`/`node_recall_gate` 进入普通 node accumulator。selector 不使用随机数、query network、temperature 或固定认知角色；实际 selected event 在 child commit 时写入统一 parent DAG。

该 recall 默认关闭；启用后进入 configuration、checkpoint、clone 和 branch identity。计数成本覆盖候选槽扫描、token coordinate 读取、ingress path 和 parent link，但当前不扣除 energy，也不决定 retention。T3 fixed-bootstrap ingress 只进入 readout-only node，不直接回灌 action logits、Objective-Fact 或 value；它证明机制可运行，但不证明延迟信息效用或思维链。

极短暂思维链与较长期记忆仍必须共享一种 ThoughtEvent 表示与 identity。通信接收端固定 `physical direct message → ReceivedSignalEventBatch → legacy 3-channel adapter` 兼容 seam，并允许默认关闭的 role-neutral Subject-VM ingress adapter 与其并行；COMM-C3 的 `node_signal_port/node_signal_gate` 将普通 Subject Graph node state 投影到三个无预设语义的 direct carrier，结构可遗传/有界 mutation，并按 active path 结算内容无关物理成本。C6b 的默认关闭 role-neutral direct-only 路径进一步移除了 SIGNAL 的 designer resource/danger/social 公共广播，并把 direct carrier 从 legacy inherited-policy 语义 summary 隔离，只复用现有 Subject VM signal-0/1/2 ports。COMM-C7 新增与 carrier 完全平行的 `node_target_port/node_target_gate`：graph 只对本 tick 已采样的 partner slot `0..K-1` 产生有界 score，runtime 屏蔽无效候选后选择最大 score 的有效 slot；candidate identity/角色不进入 projection，结构同样可遗传、可 mutation，并有独立物理成本。candidate discovery 本身仍由既有 partner sampler 拥有。C4b/C5/C5R 的 fixed-instrument因果/生态证据与C6/C7 ownership前置共同允许下一步预注册role-free evolved-signaling生态实验，但目前仍不构成evolved communication、fitness、语言或ST-0证据。未来 structured sensory ingress 仍只能作为 neutral receiver batch 的另一 adapter。完整研究合同见 `docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md`。

## 8. 证据管线

证据栈刻意位于 runtime learning path 之外：

```text
共享 source checkpoint
    → 声明的 paired 或 multi-arm branch plan
    → guarded-live / read-only-control 执行
    → 验证 branch 与 lineage 后导出
    → integrity assessment
    → source-balanced component reproducibility assessment
    → frozen result ledger
```

普通最高重复单位是独立 source checkpoint，而不是该 source 内的实体、窗口、事件或坐标数量。

assessment 必须保留：

- paired 与 unpaired support；
- rollback 和 pending-write 状态；
- fact clipping 与 evaluation-cost 检查；
- 不含隐藏标量化的组件级事实；
- source-balanced aggregation；
- 对 manipulation failure、support failure、identity error 与真实小效应/路径依赖效应的精确区分。

更长干预必须分别证明 realized dose、固定共同 evaluation support 和充分 observation coverage。

## 9. Study 与发布工具

study 由 `workflow.toml` 声明。每个参数都有类型、默认值和说明。`se-study show` 渲染精确 argv，`se-study run` 不经过 shell 直接调用。结果打包必须是明确 workflow step。

项目外操作员路径由 `se-workspace` 管理；它读取和写入被忽略的 `.se-workspace.toml`。`se-workspace config` 设置 result 和 patch 目录；`se-workspace path result|patch` 为脚本与 Git 交接输出一个已配置路径。`se-workspace exploration-record/list` 在 result 目录的 `exploration-records/` 中保存未合并分支的 baseline、branch/head、证据 checksum、推荐晋升提交和处置，不把探索台账写入 main。study runner 只消费 result-directory 设置，不拥有工作区配置。 `se-workspace patch replay` 从配置的 patch 目录直接读取 Exact Patch Replay ZIP 的 `REPLAY_MANIFEST.json` 与 patch checksums，按当前 main 构建唯一可应用的 baseline→promotion chain；它不按文件修改时间或 `(1)/(2)` 后缀决定权威性，fork、同名异内容、损坏包或 wrong-baseline 状态必须硬停止。

验证和交付深度由 `docs/WORKFLOW_PROFILES.md` 选择。`se-validate` 显式执行 `DOCS/PARAMETER/SCOPED/INTEGRATION/FULL/RELEASE`；参数与局部研究不自动进入全量测试。`scripts/package_exploration_snapshot.py` 生成带 branch/head 身份的非 release snapshot；补丁重放、main 版本归档和 tag 只在 `PROMOTE` 后的 `RELEASE-HANDOFF` 执行。

release packaging、patch replay、archive governance 与 isolated wheel/sdist 检查只验证可迁移性，不改变科学结论。


### ThoughtEvent 有界链动力学边界

T8 已证明同一 fixed graph/latest-prior 路径可连续执行八代，并随 history gate 呈现快速衰减、缓慢衰减或非零有界吸引子。该结果仍是 experiment-only 单 coordinate、单 parent recurrence。下一步只能把 recall ingress port、gate 与 routing 暴露为有界、可遗传、可中和结构参数；不得据此直接增加 multi-head、retention 或语言。


## T13 物理成本结算边界

`SubjectVMRecallPhysicalCostConfig` 是表型成本下默认关闭的可选结算合同。Subject VM activation 只生成 per-row cost batch；simulation 在普通 end-of-tick existence-cost settlement 中将声明的 structure/search/read/ingress count units 换算为实体能量扣除。该路径不读取 Objective-Fact、value、observer expression score 或语言语义。

Study-only no-recall cost-matched control 只用于共享 checkpoint 消融，不是 runtime 的通用认知接口。T13 只证明短期精确物理结算和不立即崩落；birth/death 周转、选择和生态适应度仍需 T14 独立资格。

## 10. 文档边界

| 文档 | 应包含 | 不得包含 |
|---|---|---|
| `PROJECT_CHARTER.md` | 长期使命、范围与解释边界 | 当前任务状态、逐版本结果 |
| `PROJECT_GOVERNANCE.md` | 长期流程与推断规则 | 原始实验叙事、版本日志 |
| `ARCHITECTURE.md` | 当前结构合同 | 逐版本结果、任务队列、暂定结论 |
| `PARTITIONED_SUBJECT_GRAPH_VM.md` | 当前 VM 机制与安全合同 | 按 Stage 排列的结果历史 |
| `THOUGHT_EVENT_LANGUAGE_COGNITION.md` | 尚未实现的思维链、通信和语言研究合同 | 当前 runtime 能力声明、冻结实验结果 |
| `PROJECT_STATUS.md` | 当前类型化任务树与冻结前沿 | Stage-by-Stage 历史、测试报告 |
| `SCIENTIFIC_ISSUES.md` | 当前未解决科学问题 | 发布说明、已解决历史、工程缺陷 |
| `docs/results/` | 已冻结且验证的结果台账 | 暂定解释 |
| `docs/迭代/` | 当前迭代设计、工作记录和最终说明 | 跨版本权威规则 |
| `CHANGELOG.md` | 已交付版本变化 | 科学待办列表 |

Subject VM 的详细协议和机制语义由 `docs/PARTITIONED_SUBJECT_GRAPH_VM.md` 与 `protocols/decisions/` 管理。


## T12 表型敏感成本边界

`SubjectVMRecallStructureCostConfig` 是 `structure_evolution` 下默认关闭的可选合同；`recall_cost.py` 只读取 Subject VM 结构数组并返回 per-row cost breakdown。runtime 负责将实际 search/read/ingress 与静态维护分项累计到 recall accounting。该层不修改 energy、Objective-Fact、action 或 retention。

## T14 真实周转资格失败边界

T14 将 T13 的 physical recall cost 放入 480-tick 真实 birth/death 周转，并从每个 shared full-world checkpoint 分出 accounting-only、physical identity、zero-content 等成本和 study-only no-recall counterfactual cost-match 四臂。

为满足 action-routing 所有权，T14 使用 `D1-N-derived` 底物：保留 D1-N 的世界、资源、繁殖/死亡、information、social、control、resource-metabolism functional modules 与 physiology，但不导入与 Subject VM 竞争的 latent/working-memory/sparse-selection routers 或依赖它们的 differentiation。该底物重新独立资格化，不继承 D1-N ready 状态。

T13 的 `0.0005 energy/count unit` 在 3/3 source 中破坏 alive 与 birth 门槛；zero-content 与 no-recall 等成本控制和 identity 世界状态精确一致，说明失格是物理能量尺度问题，不是 recalled content。下一步只能进行预注册 cost-scale panel；不得直接进入选择、适应度或 lineage-frequency 解释。
