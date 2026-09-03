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

`Simulation.step()` 继续拥有权威逐 tick scientific settlement，但 supporting owner 必须拆出主 orchestrator：粗粒度 `run()`/checkpoint/metrics/termination 由 `SimulationRunOrchestrationMixin` 拥有；invariant validation、candidate-residual staging、benefit-boundary accounting 与 signal flush 由 `SimulationStepSupportMixin` 拥有；default-off current-observed entity-targeted locomotor bearing 由独立 mediator 模块拥有。knowledge lifecycle 同样把 objective outcome commit 交给独立 `KnowledgeOutcomeMixin`，避免 `KnowledgeSystem` 重新成为全职责大类。所有受控大文件统一受 G016 line-budget policy 约束：accepted tree 在 historical hard limit 前保留独立 working budget 与维护 reserve，不再靠 hard-limit 边缘修剪。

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

世界层只拥有客观物理状态和结算，不拥有主体价值。当前环境由以下可组合 owner 组成：

- 多资源 field：request / availability / storage / conversion / conservation 分离；
- spatiotemporal renewal：traveling-wave、moving-province、terrain、signal openness、hazard 等只改变客观机会分布，不读取 population/lineage/outcome；
- sparse multi-axis object store：稳定 object identity、position、4D objective material state 与具名 physical state；
- generic object process：transfer / transform / decay / emit 使用同步 pre-state 结算；
- sparse/dirty scheduler：只优化执行，不改变 eager reference 的世界语义；
- perception boundary：world physics → subject-specific transduction → encoded sensory batch，stable object ID 默认不直接暴露给主体；
- subject/object interaction：contact / transfer / deposit / custody / contested access 由普通世界结算拥有，material 与 object identity conservation 可审计；
- ordinary subject-side interaction/action adapters：OI1/OM1/OA1 只把主体状态/感知/已选 Action 映射到普通物理请求，不读取 reward、fitness、lineage target 或实验结果。

环境可保留 observer-only causal provenance、interaction reception metadata 或 effect-history sidecar，用于事后 correspondence 与实验探针；这些字段不得进入 policy/value/selection authority，除非未来另有独立通用机制合同。

环境多元性和主体能力属于演化代码，不是普通参数。资源种类、固定波形或单一期末指标都不能替代环境构建；完整环境设计见 `docs/ENVIRONMENT_OBJECT_PROCESS_OBSERVATION.md`。

## 5.1 当前遗传/繁殖组合边界

当前 production **默认**仍是 single-parent clonal heredity + mutation：`entities.reproduction_genetic_exchange_schema` 的兼容默认值是 `disabled`，ordinary conflict resolver仍只拥有 eligibility、capacity acceptance与 physical parent。`BirthRequestPlan` 已支持 optional sparse canonical `GeneticParentagePlan` sidecar；显式 caller或 default-off `local-reciprocal-accepted-reproduce-hash-greedy-v1` producer 都只能在 resolver 已冻结 accepted requests后、BirthAllocation前附着 two-parent override，其余 accepted births保持 exact single-parent。Entity genotype先从 ordinary physical parent形成全批 inheritance base，再只对 sparse recombinant rows按 fixed scalar loci两亲重组；SubjectVM用同一 request mapping分流 recombinant subset与ordinary single-parent complement并继续复用普通 birth mutators。即时 `genetic_parent_*` parentage继续进入 checkpoint/clone；`last_birth_ancestry_events` 可在 child subject注册且 heredity dispatch成功后发布 bounded 1/2-parent provenance，legacy `lineage_id` 只保留兼容 cohort label语义。

当前 default-off local reciprocal producer 已完成 shared-runtime 实现、架构拆分与 fresh bounded FULL，**engineering 已接受，但 canonical/default config 仍 disabled，scientific activation 尚未资格化**。 Scientific activation 的 source-first 合同现进一步冻结为 common disabled prehistory 上 prospective first-opportunity observer、exact tick-start checkpoint branch 与 landmark newborn genetic-ancestry estimand；这仍只是 preregistration blueprint，不等于已启用 producer。它只在同 tick 已 independently accepted 的 distinct `REPRODUCE` actors中，按 frozen periodic 3×3 physical geometry、SHA256 edge order与greedy one-to-one matching形成 genetic-parentage sidecar；production spatial buckets必须与 frozen exhaustive reference exact。它不改变 accepted rows、capacity、birth count、physical parent、position/endowment或普通 energy/fertility debit，也不读取 lineage/genotype/fitness/social/knowledge/Goal选择 mate。passive/global donor、active search/preference、environment/radius/density调整与 ancestry-aware Selection仍需独立审查；recombination 是否改善 fitness 仍未验证。

## 6. Legacy 社会与知识基线

material-interest 与 transferred-knowledge 机制保留为固定认知比较基线。它们可以产生延迟且可审计的证据，但不拥有 Subject VM 的主 action-residual 路径。

稳定边界：

- material giving/receiving 与 knowledge verification 在不同通道结算；
- transferred-copy attribution 使用稳定 source identity；
- 证据不得附着到回收后复用的 entity row；
- 缺失历史身份时保留为 orphan，不得重新指派；
- group detection 默认为观察结果，除非另有 Epoch 合同授予控制权。

这些基线不得扩展为第二套竞争主体网络。当前还存在 SubjectVM 的可选 knowledge-response feedback ingress，以及独立资格过的 role-neutral physical SignalEvent carrier/receiver seams；这些组件说明项目并非没有跨个体信息传输底座。但“legacy copy transfer / physical carrier / SubjectVM ingress”尚未组成一个已资格化的、可演化的统一 structured-knowledge lifecycle。未来集成必须保留 source/provenance、错误/过时内容、verification、bounded storage/attention 与 sender/receiver/compute 物理成本，且 transferred evidence 不能自动成为 teacher、value 或 correct query。

## 7. 统一 Subject Graph VM

### 7.1 所有权与拓扑

Subject VM 是一个由稳定主体拥有的、内部带分区的统一 node/edge graph。区域可以提供初始塑形偏置，但不是彼此独立的语义网络，也不构成对认知、角色、利益或价值的证据。

当前图使用固定容量和有限状态；已有 opt-in、bounded、birth-time generic topology evolution，可对普通 node/edge structure 形成可遗传 standing variation，并可对既有结构字段 `node_retention` 产生 role-neutral 有界 standing variation。region-capacity evolution、developmental migration 与 transaction 意义上的永久 retention 仍未获授权。

当前 runtime **没有** latent owner prototype、node/edge→latent-owner map、owner refresh 或 owner-level persistent state；现有 `owner` 仍指稳定 entity/subject 身份与明确的组件责任边界。未来若研究“遗传组织方式本身”，Genome/development 与 Graph/ownership 的长期 authority 分别见 `docs/alignment/SUBJECT_GENOME_DEVELOPMENT_ALIGNMENT.md` 与 `docs/alignment/SUBJECT_GRAPH_OWNERSHIP_ARCHITECTURE_ALIGNMENT.md`。其中近期优先设计是假设性的 **birth-time 编译、实体一生 immutable owner map**；fully dynamic lifetime owner 只作为长期设计记录，均不属于本文所述当前机制，也不构成实现准入。

### 7.2 Activation 边界

Subject Graph activation 只消费获准的普通输入：objective/body-state ports、retained node state、bounded ThoughtEvent recall、ordinary feedback ingress、graph edges，以及 opt-in 的 bounded entity/relation structural view。它们汇入同一 node accumulator；Thought token 与 Action potentials 只是同一图的不同 readout。

entity/relation view 的 stable entity/subject/event identity 只作为 lifecycle、slot binding 与 provenance sidecar，不转换成 float neural value。graph 可见部分只有 current/fact/present mask、coordinate-local normalized energy、staleness与 relation endpoint slot one-hot。current partner identity 必须服从 ordinary perception mask；recalled identity 不得伪造 current fact；relation endpoint 必须来自 explicit ordinary provenance。该 view 是有界地址底座，不定义 friend/enemy/trust/value，也不替 graph 排名 candidate。

在 default-off composite input schema 下，同一 bounded working-set owner 可以把
entity/relation references、candidate-result 的中性 `present/feasible/residual/age`
与 ObjectiveItem 的同类中性 feature 在一个 activation 中顺序暴露。composite 只是既有
segments 的拼接和宽度合同，不新增 memory、selector、comparison 或 Goal owner；stable
identity、Action、target、arguments、parent、ordinal 与 provenance 仍留在 structural
sidecar，旧 single-segment schema 的宽度和字节语义保持不变。

v0.250 又识别出 ObjectiveItem target sidecar 与中性 item fact 之间的输入可识别性
接缝：若 A/B 两个 entity slot 同时存在而 item 只暴露 residual，交换 item target
不会改变 graph input。default-off `objective-entity-relation-objective-item-address-input-ports-v1`
在既有 ObjectiveItem segment 后追加 entity-slot one-hot binding；它只编码当前 view
中唯一 `(entity_id, subject_id)` 对应的 slot，unbound/stale/dead/remapped/ambiguous
保持全零。stable identity、Action、parent、ordinal 与 provenance 仍是 sidecar，旧
schema、checkpoint、disabled path 与 emission-order 语义不变；该 route 不是 Goal、
comparison、priority 或 generic operator。

v0.251 沿同一 owner 继续发现 ObjectiveItem parent ancestry 仍只在 structural sidecar：
相同的 item facts 与 target slot 在不同 parent chain 下对 graph 完全相同。default-off
`objective-entity-relation-objective-item-ancestry-input-ports-v1` 在 target slot 后追加
logical emission-order item slot 的 one-hot parent binding；只有当前 retained item
identity 唯一匹配时置位，parentless、过期、驱逐、重映射、row drift 或歧义保持全零。
stable item identity、Action、arguments、ordinal 与 provenance 继续是 sidecar，旧 schema、
checkpoint、disabled path、emission order 与生命周期不变。该 route 只关闭 ancestry
signal 可识别性接缝，不提供 Goal、comparison、priority、selector 或 generic operator。

v0.252 沿同一 bounded ObjectiveItem carrier 继续进行 source-first 检查：target slot 与
parent slot 已可见后，Action identity、bounded argument coordinate/value 仍只在
structural sidecar；同一 target、parent、residual 下改变候选 Action/arguments 时，旧图
输入完全相同。新增 default-off
`objective-entity-relation-objective-item-candidate-context-input-ports-v1` 在 facts、
target、parent 段之后追加 bounded Action one-hot，以及每个 argument slot 的 coordinate
one-hot 与 clipped value。它按 logical emission order 逐 item 编码，不排序、不比较、不
选择 winner；越界 Action/coordinate 与 invalid sidecar 全零，stable identity、semantic
role、ordinal、provenance、lifecycle 仍不进入 neural float。该 route 只关闭 candidate
context 的 signal exposure/identifiability 接缝，不提供 Goal、prediction comparison、
priority、selector、failure recovery 或 generic operator。

v0.253 沿同一 owner 继续检查 relation provenance 的输入接缝：candidate/result/operation 已
携带 explicit relation event sidecar，但 ObjectiveItem facts、target、parent、Action 与
arguments 相同而 relation event 不同时，旧图输入仍完全相同。新增 default-off
`objective-entity-relation-objective-item-relation-context-input-ports-v1`，在既有
target/parent/candidate 段之后追加 bounded relation-slot one-hot；只有当前 relation table
中 `(slot,event_id)` 精确匹配时置位，mismatch、stale/dead/remapped/evicted/ambiguous 与
越界全零。relation slot 顺序只表示结构位置，不是 relation priority、winner 或语义类别；
event ID、端点 identity 与 provenance 继续留在 structural sidecar。relation eviction/clear
同步清空绑定 item 的 sidecar，旧 schema、snapshot/clone、retention/emission order 与
legacy path 保持不变。该 route 只关闭 neutral relation-context exposure/identifiability
接缝，不提供 relation inference、Goal、comparison、solver、failure recovery 或 X/Y 专用
operator。

v0.254/v0.255 的 source-first 复查确认暂不新增 neural 输入或 Goal owner。对照显示
`_record_objective_item_operations()` 写入 ObjectiveItem working-set 与
`commit_internal_thought_events()`/`commit_objective_events()` 分别写入 ThoughtEventArena 的
时序不同，现有 arena、retained state、Shared Recall 与 operation sidecar 无法提供通用 exact
item→ThoughtEvent/latent-operation identity；ordinary candidate feedback 只覆盖 parent item→
final event。不得把 raw token 直接回灌 ObjectiveItem neural ports，也不得从 row、ordinal、
emission sequence 或 residual 猜测来源。后续若要实现 generic carrier，必须按 v0.255 单独准入并
复用既有 owner，不能改变 ObjectiveItem schema、旧路径或 lifecycle。

对于 prediction/context，长期方向不是把 raw Objective-Fact 历史窗口直接堆入 prediction head，而是让 current fact、strict-prior ThoughtEvent recall、retained graph state 与可寻址关系状态在**同一 tick 的因果前置阶段**汇入统一图。current fact 若用于 recall query，必须先于本 tick 新 ThoughtEvent/Action/world result；不得通过等待下一 tick 的新 token 才让本 tick observation 的 recall 参与 prediction。该合同只规定时序与 owner 边界，具体 addressing 能力是否已实现由 `PARTITIONED_SUBJECT_GRAPH_VM.md` 和活动迭代文档说明。

Objective-Fact 可以包含 source/target/entity-addressed 的客观 interaction facts，但不得因此预设 friend/enemy/trust 或固定价值。raw physical fact 继续作为审计权威；进入 graph/prediction 的数值尺度转换应由中立、coordinate-local、单调/有界的 fact adapter 负责，不得在 adapter 内混合坐标形成 utility。

action system 继续拥有最终 feasibility mask、categorical sampling、intent execution 与 world settlement。Subject Graph 不重采样 Action，也不能用未来 consequence 回流当前 sample。solver-facing prediction 与最终 execution mask 必须分层：前者若要形成 feasibility residual，需能读取尚不可执行的 `Action + target reference + bounded arguments`；后者只允许 viable candidate 进入真实 sample/world。当前 production candidate projection 尚未满足这一完整合同，不得把被 mask 删除的 intent 解释为 Goal 已解决。

连续 cognition 已有 default-off 的第一版 ordered operation 调度：每个 activation 最多产生一条 row-aligned operation，跨 activation 的 checked `cognition_ordinal` 保存 graph causal order。adapter 不另算 priority/argmax；匹配 scheduler 对所有 active rows 执行固定 internal-step budget，carrier silence 只影响首个 Shared Recall consumer，不构成 row-gating 或 semantic completion。fixed cognition budget、world boundary 与普通成本负责截断；legacy `requested=false/stopped_no_request` 只解释旧 carrier/scheduler 状态。opt-in operation 可从 working set 解析 exactly-one graph-emitted entity/relation reference；addressed-operation schema 只把该结构 sidecar 作为显式 provenance 交集交给 Shared Recall，且在下一 activation 重新按当前 working-set view 校验，stale/dead/remapped/evicted/无 view 一律 fail-closed。该 consumer 仍不能从结构引用外推 Prediction/Action candidate 分派或 entity solving。

反馈学习的当前结构是：

```text
prior graph/action eligibility
+ later ordinary feedback routed through node_feedback_port/gate
→ same graph state / versioned modulation readout
→ bounded lifetime learned deltas
→ future graph computation
```

遗传 base `node_bias/edge_forward_gate` 与 lifetime `node_learned_bias_delta/edge_learned_forward_gate_delta` 分离。eligibility 可以使用普通 local activity trace，或显式 sampled-policy decision trace；sampled-policy trace 只在 ordinary categorical Action 已提交后记录该 policy event 的 causal score/同 tick graph ancestry，不读取 outcome、value、A7、ThoughtEvent selector 或历史 winner。

默认兼容配置保持旧 schema；显式 temporal basis、interaction-family routing、sampled-policy ancestry 与 modulation-readout schema 等扩展必须进入 normalized config/checkpoint identity。SG-12C 新候选把 modulation readout weight 作为普通节点结构字段 `node_modulation_gate`：默认零、随结构继承，并可由 generic topology birth mutation 产生/改变；它不把 Objective-Fact 本身变成 value label。任何实验是否资格化某种学习/归因结论不属于架构文档，统一见 `docs/results/`。

### 7.3 长期事件 trace

长期 trace 只保存固定宽度 continuous token 和有限的 post-commit Objective-Fact。它不保存完整执行路径、activation mask、全部 node/edge 身份历史或人类语义标签。

Objective-Fact 是测量值，不是 reward。各坐标保持分离，默认不形成标量价值。

E6 的 default-off per-match emission-credit lifecycle envelope 复用 E3 snapshot、E4
settlement binding 与 E5 plasticity owner，只让 settlement 已精确匹配的 carrier subset
携带 structural serial、staged tick、`cognition_ordinal` 与 owner identity 到下一 activation；
时间、row、ordinal 或 owner 校验失败即 fail-closed。该组件不拥有 natural evaluation
context、Goal、value 或 selection 语义。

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


### 7.7 统一 ThoughtEvent、recall 与 communication seam

统一 ThoughtEvent arena 复用同一次 Subject Graph activation 产生的 continuous token，并保存稳定 event identity、parent DAG、`cognition_ordinal`、bounded retention、checkpoint/clone/lifecycle 与独立计数成本。legacy forward recall 提供 latest strict-prior / single-ingress bootstrap；已有 opt-in schema 可做 latent-token query、bounded multi-coordinate ingress 与 single selected-event microstep；v0.230 另可在一次 activation 将最多 K≤4 个 distinct strict-prior token block 送入同一图。R1 另以 default-off carrier 保存 successive activation operation order，并只在 Shared Recall consumer boundary 适配既有 request；它不新增 memory。R2 的 bounded structural view 可同时保留多个 entity identity 与 explicit-provenance relation endpoint，v0.225/v0.227/v0.230 已能把 selected event 的显式 identity/provenance 逐条写入既有 view，但 current fact、candidate comparison、visited chain 与 generic operator 仍没有通用合同。所有 recall 都进入普通 graph accumulator，不直接拥有 Objective-Fact value 或 Action outcome。

极短暂 thought 与较长期 memory 必须共享同一种 ThoughtEvent 表示和 identity；未来 multi-history/read-head 只能扩展寻址/容量，不得引入第二套“短思维 token”。

面向 prediction 的 recall 仍复用这一个 memory owner。目标时序是 `current fact -> bounded strict-prior recall -> current fact + recalled state -> same-tick graph/prediction`；不得为 prediction 另建专用 memory，也不得读取同 tick 尚未提交的新 ThoughtEvent。关系历史可通过 entity-addressed memory/局部关系状态参与 recall，但关系意义必须由图学习而非 adapter 预设。

v0.248 source-first 复查补齐了 operation consumer 的一个通用接缝：graph operation 的
entity/relation structural address 先由既有 working-set owner 解析，只有在
`graph-token-ordered-addressed-cognition-operation-emission-v1`（default-off）下才随
request sidecar 进入 Shared Recall。既有 ThoughtEvent arena 按显式 `event_entity_tags`
与 `event_relation_ids` 对 strict-prior 候选做 provenance 交集；entity+relation 取交集，
ambiguous/stale/unresolved address fail-closed。该 route 不改变 token/query similarity、
`cognition_ordinal` 因果顺序或 legacy ABI，不新增 memory、selector、priority、Goal 或
operator；旧 request 默认路径继续丢弃 structural sidecar 以保持兼容。

v0.249 继续沿跨 tick 真实调用链复查，确认 carried request 不能只按 owner
entity/subject 做 row remap；target death、subject remap、relation endpoint 清除或
capacity eviction 后，旧 structural address 必须重新对照当前 immutable working-set
view。现有 addressed-operation consumer 在 `SubjectVMRuntime.activate()` 边界复用该
view 做 entity/subject 与 relation-event 存在性复核；view 缺失、row drift 或任一地址
不再唯一匹配时只置 `address_invalid` 并让 Shared Recall 零选择。legacy request、旧
schema、同 tick view immutability 与 request ABI 不变；这仍只是 lifecycle/可识别性
修复，不增加 memory、selector、priority、Goal、comparison 或 operator。

communication 只通过物理 SignalEvent channel 与中立 adapter 接入统一 graph。当前兼容 receiver seam 是 `physical direct message → ReceivedSignalEventBatch → legacy 3-channel adapter`；sender/target projection 从普通 graph state 产生无预设语义 carrier/score。adapter 可以独立演化/计费，但不拥有对象词义、价值、语法或社会角色；candidate discovery 和 world transport 仍由各自普通 owner 负责。

具体 language/communication 资格顺序属于 `docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md`；既有 Cx 结果只在 `docs/results/`。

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

## 9. Study 与操作员工具

正式 study 使用版本化 `workflow.toml` 与机器可读 target/decision identity。study runner 只消费声明式参数和 `se-workspace` 提供的 project-external result path；不得拥有用户工作区配置或科学结果后的自适应参数选择。

`se-workspace` 是操作员 workspace/result/patch 的统一入口，但具体 exploration、promotion、patch replay、灾备和验证命令只由 `docs/WORKFLOW_PROFILES.md` 维护；test tier/bounded FULL 只由 `docs/TESTING.md` 维护。架构文档不复制操作步骤。

release/archive/replay 工具只验证可迁移性与 Git/证据完整性，不改变科学结论。

## 10. 文档边界

本文只描述**当前系统组件、依赖方向和 owner**。不得追加：

- Txx/SGxx/F1/CAT/COMM 正式结果数字；
- 当前下一任务或实验授权；
- Git/promotion/replay 命令；
- test runner 参数。

上述内容分别由 `docs/results/`、`PROJECT_STATUS.md` / `SCIENTIFIC_ISSUES.md`、`WORKFLOW_PROFILES.md`、`TESTING.md` 管理。全局文档 ownership 只在 `PROJECT_GOVERNANCE.md` 维护。

## PRED-OW0 ordinary prediction commitment seam

Prediction-enabled production ticks use one bounded causal timing seam: **final ordinary control arbitration → existing prediction commitment → world mutation → ordinary ObjectiveEvent → existing prediction settlement**. The commitment is post-sample and therefore cannot change the already-finalized Action in that tick. If prediction is Action-neutral, the commitment carries no Action identity; if the already-configured predictor is Action-conditioned, it carries the final canonical Action only. This route owns no feasibility, comparison, value, reward, Q, winner, resampling, planning, or topology semantics.
