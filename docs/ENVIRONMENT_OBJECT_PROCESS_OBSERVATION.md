# 多元环境对象、过程与观测边界

版本：ENV-A～F、ENV-E2/ENV-E3A interaction/custody settlement、SUBJ-OI1/OM1/OA1 ordinary subject owners 已实现

## 1. 目的

本文档定义 ENV-01 在 v5 可组合时空资源场与 v6 可组合非资源物理场之后的下一代环境建设边界。

目标不是增加更多带有人类语义的“资源类型”，而是提供少量可组合的世界原语，使多轴对象、局部过程、空间—时间条件和部分观测自然形成高维 opportunity structure。

本设计不把复杂环境同时当作主体 capability test，也不预注册新的 communication、language、planning 或 natural-selection 结论。环境机制先独立获得正确性、守恒、身份和计算边界，再由后续单独实验使用。

## 2. 核心原则

### 2.1 正交性从世界本体退回实验与审计坐标

资源/环境轴不再要求在正式世界中彼此正交。同一个具体环境对象可以同时具有多个 material、physical 与 emission 属性。

正交结构仍保留三种用途：

- 最小机制验证；
- causal ablation / intervention；
- observer-side projective audit。

因此“nutrition-only”“hazard-only”等单轴配置仍可作为控制工具，但不再定义世界对象必须如何存在。

### 2.2 世界属性不携带主体价值

环境只能描述客观状态和过程，不提供：

- reward / utility；
- food value / medicine value / valuable resource；
- friend / enemy / danger meaning；
- 由当前 population、lineage、fitness 或实验 outcome 反馈得到的资源保护量。

调试 UI 可以给对象模板显示人类可读名称，但名称不是主体可见语义，也不改变物理合同。

### 2.3 世界结构、感知物理和编码布局必须分离

后续环境接口应保持：

```text
World state
  → perception / propagation physics
  → subject-specific transduction
  → observation encoding
  → Subject Graph ingress
```

世界中的对象、传播和因果关系不能等同于主体收到的数组布局；主体也不得直接读取 EnvironmentObject 内部结构。

### 2.4 不要求 representation-free evolution

项目不追求消除所有感知结构先验。真实 sensory topology、空间连续性、传播延迟和主体自身传感结构都可以塑造网络。

需要避免的是：程序员任意选择的 channel order、object storage order、enum value 或 padding layout 被误认为自然形成的认知结构。

未来需要时可通过 channel permutation、同物理域内的可逆编码变换和 object-slot exchangeability 做表示稳健性对照；这些不是当前 ENV 建设阶段的独立实验链。

## 3. 世界本体的五层结构

### 3.1 Dense Fields

适合空间连续、密集或大范围传播的背景状态，例如：

- temperature / moisture 类 abiotic state；
- terrain resistance；
- signal openness；
- diffuse hazard；
- diffuse chemical / acoustic-like carrier concentration。

v5/v6 的 composable spatiotemporal component grammar 继续作为该层的时空生成基础。

架构只要求该层可批处理/向量化，不把 Compute Shader、CUDA 或某个具体后端写成科学语义。

### 3.2 Sparse Environment Objects

具体物品/材料载体是具有稳定 identity 与空间位置的稀疏对象。对象允许多轴组合，但不采用无界任意高维向量作为唯一结构。

首轮组件类别限定为：

```text
EnvironmentObject
  identity
  position / extent
  material_state
  physical_state
  emission_state
  process_state
```

其中：

- `material_state`：可转移、转化或守恒的物质/组分；
- `physical_state`：mass、temperature、integrity、mobility 等决定物理交互条件的状态；
- `emission_state`：对象对世界传播载体的贡献，不携带语义标签；
- `process_state`：生命周期、内部存量或下一次过程唤醒所需的最小状态。

ECS 可以作为实现技术，但“ECS”本身不是科学合同；科学合同是上述状态语义与所有权边界。

### 3.3 Generic Processes

世界过程由少量通用 operator 组合，而不是为每一种“果实/矿石/药物”编写专用规则。

首轮候选 operator：

```text
transfer
transform
emit
decay
```

后续可独立扩展 growth、diffusion、regeneration、migration 等，但不要求首轮全部实现。

operator 可以是线性、矩阵化或非线性的。不得把所有 interaction 强制压成一个固定矩阵，因为饱和、阈值、催化、温度依赖和容量限制可能需要非线性过程。

### 3.4 Low-semantic Interaction Operators

主体对环境应优先通过低语义物理操作接触对象，例如：

```text
contact
transfer
carry
deposit
break
combine
move
emit
```

首轮不把 `eat / craft / farm / trade` 作为环境本体中的高级语义原语。若未来出现类似行为，应尽量由底层 interaction 与 process 组合出来。

### 3.5 Partial Observation

主体读取的是世界经传播与感知物理形成的 observation，而不是 world struct。

观测至少区分：

1. **field sampling**：连续扩散载体或环境背景；
2. **local sparse-object observation**：通过空间索引取得有限附近对象的可观测投影。

不能把全部视觉/对象信息预聚合成单个 field value，否则会丢失 object identity、relative direction、multiplicity、occlusion 与 object permanence 所需的结构。

## 4. 多轴对象与生态机会

多轴对象允许一个实体同时携带多个 material/physical/emission 属性。例如一个对象可以同时含可代谢组分、水、某种不利组分、质量和信号发射特征。

这些属性本身不等于“资源价值”。主体能否利用它取决于：

```text
world state
× available processes
× subject mechanism
× spatial / temporal condition
```

因此生态复杂度不应主要由“对象类型数量”产生，而应由对象属性、过程图和局部条件的组合产生。

## 5. 局部依赖与生态闭包

### 5.1 条件依赖来自物理过程，而不是训练关卡

某些 transform/decay/growth 过程可以依赖局部 field 条件，例如 temperature、moisture 或其他 abiotic state。

这可能自然形成加工带、迁移窗口、储存位置或运输需求，但环境代码不得以“催生规划/语言/仓储”为目标函数。

### 5.2 闭包是过程闭合，不是人口保护

目标是逐步形成类似：

```text
abiotic material
  → producer-like process
  → object/material stock
  → subject interaction / decay
  → residue
  → conversion / regeneration
  → abiotic material
```

这样的局部物质—过程闭包。

闭包不保证主体存活、谱系均衡或资源永不枯竭。实体过度消耗、迁移失败和 lineage extinction 都允许发生；环境过程不得按 alive 或 lineage distribution 自动补贴。

## 6. 计算架构

### 6.1 Dense / Sparse 分轨

- Dense Fields：批量/向量化更新；
- Sparse Objects：紧凑对象存储 + spatial hash / cell list；
- 不使用 `world_area × object_type_count × property_count` 的全密集对象张量作为默认表示。

### 6.2 三类时间推进

对象过程分成：

1. **analytic lazy process**：可由 `state(t0), Δt` 直接结算；
2. **scheduled discrete process**：保存 `next_event_tick`，由优先队列或等价结构唤醒；
3. **active local process**：只在活跃 chunk / interaction neighborhood 高频更新。

不要求所有对象与 Subject VM 每 tick 同频更新。

### 6.3 感知成本

扩散型 signal/chemical field 可在 field update 中批量维护，主体按位置采样；需要 identity 的对象感知通过局部稀疏查询完成。

未来性能优化必须保持 observation identity、传播延迟和 CPU/reference 语义，不允许为了 O(1) 感知把对象身份偷偷压缩掉。

## 7. 审计原则

### 7.1 Projective audit

世界本体可以耦合，但 observer 仍应能把交互结果投影到原始物理维度。

例如一次 transfer 可记录 compact delta：

```text
subject internal material Δ
object material Δ
energy / physical debit Δ
relevant process identity
```

正交性因此成为观察坐标，而不是世界构造限制。

### 7.2 分层日志

不建立默认永久全量 Event Sourcing。优先三层：

```text
runtime counters
→ compact aggregated audit
→ study/debug-only detailed delta trace
```

只有具体研究需要时才开启高吞吐细粒度 trace。

### 7.3 未来干预接口

未来可按具体实验需要支持：

- world/component intervention；
- process intervention；
- perception-channel intervention。

checkpoint paired branch 已能承担部分 ghost/shadow 需求；当前不另建完整 Ghost Simulation 平台。

## 8. 表示布局与主体特异感知：研究 tip

世界的物理传播域不要求与主体的 sensory / ingress 轴一一对应。

例如声音样和光样传播在普通实体上可以由相对独立的传感结构接收，但特殊实体、人工仪器或不同演化谱系可能：

- 使用同一 transduction mechanism 读取多个物理域；
- 在 observation encoding 中让多个域部分重合；
- 形成跨域 sensory window；
- 让窗口中心、宽度、重叠程度或 ingress projection 随实体结构不同而偏移。

因此“声音轴”“光线轴”更适合作为 observer 对世界传播机制的描述，而不应自动成为所有实体共享的固定认知轴。

不同实体的 **cross-domain window displacement / overlap** 与其 Subject Graph topology、区域偏置和后续功能结构之间的关系值得研究，但当前只保留为 tip：

- 不登记为新的活动实验；
- 不阻塞 ENV-A～ENV-F 环境建设；
- 不要求首轮 runtime 立即支持可演化跨域窗口；
- 只有未来研究表征来源、跨实体认知同态或传感结构共演化时，再独立设计对照。

当前架构要求只是：不要把“一个世界物理域 = 一个固定 subject input channel = 一个固定 graph region”写死成不可替换的本体关系。

## 9. 建设顺序

### ENV-A — Multi-axis Object Substrate — DONE

已实现 `sparse-multi-axis-object-substrate-v1`。当前机器合同刻意保持最小：

- 每个对象使用正 `uint64` `object_id` 作为稳定身份；
- `position` 为世界坐标，首轮不提供 extent / shape；
- `material_state` 为 4 个非负 objective world coordinates，它们不是 Subject input channel，也不携带 reward / utility；
- `physical_state` 首轮只包含 `mass / temperature / integrity / mobility`；
- 配置载入后按 `object_id` canonicalize，JSON 列表顺序不具有世界语义；
- runtime 使用独立 sparse store，不展开成 `world_area × object_type × property` 密集张量；
- full checkpoint / clone 保留对象身份与逐值状态，旧 checkpoint 缺少该 store 时按 authoritative config 恢复；
- `disabled + empty` 从冻结 config identity 中剥离，旧配置与旧 checkpoint identity 不漂移；
- run manifest 记录 schema、object count、material dimension、configured state identity，以及当前不存在 action / observation / process consumer。

ENV-A 对象在运行中完全 inert。当前没有 lifecycle、transfer、transform、emit、decay、spatial index 或 Subject observation 路径；因此 ENV-A 只资格化“对象底物已经存在且可重放”，不资格化环境多元性、生态闭包、对象认知或规划能力。

### ENV-B — Generic Process Operators — DONE

已实现 opt-in `generic-object-process-operators-v1`，只作用于 ENV-A sparse object store，不读取 Subject、lineage、group、policy、fitness 或实验 outcome。v1 冻结以下 reference semantics：

- `transfer`：显式 process edge 将一个对象 material channel 的量转移到另一个对象 material channel；edge 本身是配置中的世界拓扑，不等价于主体搬运或空间邻接；
- `transform`：同一对象内一个 material channel 以 1:1 amount unit 转到另一个 channel；
- `decay`：首轮采用守恒 residue 语义，即 source channel 以 1:1 转入显式 residue target channel，不把物质量静默删除到不可审计 sink；
- `emit`：从 post-settlement material state 投影出 object-local 4D `emission_state` carrier strength；它是非物质状态，每 tick 清零重算，当前没有传播、observation 或 Subject consumer。

所有 material-changing process 同步读取同一 pre-step snapshot。若多个 process 对同一 `object_id × source_material_channel` 的总请求超过库存，则统一按同一比例缩放；因此 process JSON 顺序与 process_id 排列不决定抢占结果。global material-coordinate sum 在该 1:1 v1 中守恒到 float32 roundoff，并有累计 roundoff ledger。

ENV-B 仍采用 eager per-tick reference execution，只用于冻结正确语义；不把它当作可扩展性能方案。checkpoint / clone 保存 process counters、last settled tick、material 与 emission state；旧 ENV-A/更早配置保持 `disabled + empty` identity。主体 action、现有 dense fields 与 Subject Graph 仍不读取该 process layer，因此 ENV-B 不资格化生态效用、对象认知或环境多元性。

### ENV-C — Sparse / Dirty Execution — DONE

已实现 opt-in `sparse-dirty-scheduler-v1`，并保留 `eager-reference-v1` 作为冻结 ENV-B 语义的 reference executor。当前实现遵循：

- material-changing process 按 `source object index × material channel` 建 dependency group；每 tick 只遍历当前 source stock > 0 的 active groups，不扫描 dormant process；
- dormant source group 只有在 settlement 的 material delta 再次触达该坐标并使其变为正库存时才唤醒；这保持“本 tick 新流入、下 tick 才可作为 source 使用”的 ENV-B pre-step snapshot 语义；
- 固定的 requested-material audit 不通过全 process 扫描获取，而是从冻结 process config 预计算 per-tick operator totals；
- emit dependency 以 source material coordinate 建 dirty index，首次结算后只重算被 material delta 影响的 emission output group；
- checkpoint/clone 保留 active/sleep/wake 与 scheduler counters；旧 ENV-B eager checkpoint 可升级为 eager runtime state，启用 sparse scheduler 的 checkpoint 若缺 scheduler history 则硬失败，不伪造历史；
- paired eager/sparse 测试要求逐 tick material、emission、requested/settled counters 与 roundoff ledger 完全一致。

当前明确 **不做跨 tick time skipping**。`transfer / transform / decay` 都是每 tick 固定请求并可能共享 source coordinate；若把 decay 等过程任意合并成 analytic jump，会改变同步 oversubscription/competition 语义。只有未来出现能够证明不改变 dependency graph 中间状态的 process class，才允许引入 analytic time skipping。

ENV-C 也没有提前实现 object spatial query；当前 process edge 由显式 object identity 连接，不需要按空间搜索。真正的 sparse-object spatial index 应在 ENV-D local object observation 或后续主体/object interaction 首次需要邻域查询时由该 owner 建立，避免为不存在的 consumer 预付复杂度。

### ENV-D — Observation Boundary — DONE

已实现 opt-in `partial-object-field-observation-v1`，环境侧边界冻结为：

```text
World state
  → perception physics
  → subject-specific transduction
  → EncodedSensoryObservationBatch
```

首轮 field perception 从 `oxygen / terrain / wear / signal_openness / hazard` 五个客观 field feature 采样，再通过配置化 `4×5` linear transduction matrix 形成四个无语义 carrier。local sparse-object perception 使用静态 periodic cell-list 查询、主体特异 effective radius 和有界 slot capacity；对象侧可观测 feature 首轮只含 4D `emission_state` 与 `log1p(mass) / tanh(temperature/100) / integrity / mobility`，再通过独立 `4×8` matrix 转为 carrier。`material_state` 不直接暴露。

对象 slot 按物理距离排序，稳定 `object_id` 只作为不可见 deterministic tie-break 与 observer provenance，不进入 encoded carrier，因此 ENV-D 不赠送 object permanence。现有 `sensor_quality` 只缩放有效半径和 carrier gain，使不同主体已有感知能力差异，但没有启动可演化 cross-domain window 实验。

**ENV-D 刻意停在环境侧 encoding boundary。** `InformationObservation.environment_observation` 携带该 batch，但 legacy policy 与 Subject Graph 均不读取它。Subject Graph ingress 属于主体架构所有权；未来若启用，必须另立 `[EVOLVE-SUBJECT]` ingress 合同，不能由环境把世界物理域硬编码成固定 input port / graph region。

spatial index 是由 authoritative object position 派生的 cache，不进入语义 checkpoint；恢复时重建。ENV-D 默认 disabled/inert 并从历史 config identity 中剥离。当前不资格化 object cognition、object permanence、planning、environmental plurality 或 language。

### ENV-E1 — World-only Minimal Material Closure — DONE

已实现 opt-in `closed-object-material-cycle-v1`。ENV-E1 **不新增 material operator**，而是复用 ENV-B 已冻结的 `transfer / transform / decay`，要求启用闭包时全部 material-changing object process 在 `object_id × material_channel` 坐标上构成单一强连通有向图；每个 participant coordinate 必须同时存在入流与出流，并具有有限非负库存。代表配置使用 5 个 material coordinates 和 5 条 process edge 构成最小环。

闭包的守恒对象是 ENV-B 的 **material-coordinate amount**，不是尚未定义单位关系的物理质量或能量。observer-side audit 记录 participant initial/current inventory、既有 float32 material roundoff ledger、closure residual 与 settled throughput；闭包本身不改变 ENV-B settlement、scheduler、对象状态所有权或主体策略。2048-tick world-only 机制运行中闭包持续循环且 participant inventory 仅按既有 roundoff ledger 漂移。

ENV-E1 明确 `world_only=true`：不读取 entity、lineage、group、alive、population 或 experiment outcome，不根据主体状态调节 source/sink，也不提供 subject-object action。主体不同生命周期/能力阶段对未来生态循环的参与强度可能成为重要干扰因素，但当前只保留为 **future tip**：等低语义 subject-object interaction 真正引入、且阶段依赖耦合成为观察到或设计上实际相关的问题时再处理，不为此提前开实验分支。

### ENV-E2 — Subject/Object Interaction Runtime Ownership — DONE-STAGED

已实现 opt-in `conservative-contact-transfer-deposit-v1`，但当前只建立 runtime ownership seam，不把新交互塞进 legacy `Action` 枚举，也不把 ENV-D carrier 直接映射成 Subject Graph port。

- `contact`：仅验证主体/对象身份与周期空间接触半径，不改变 material；
- `transfer`：object material → `EntityState.resource_store`；
- `carry`：不是新的高语义动作或对象状态，材料进入已有 `resource_store` 后即由主体携带；若配置启用既有 `raw-store-mobility-burden-v1`，后续移动继续由 `runtime.load_burden` 结算客观负载成本；
- `deposit`：`EntityState.resource_store` → object material；
- material movement 另支付冻结的 `energy_cost_per_material_unit`，不添加 reward/utility；
- 同一 object stock、同一 subject store room/stock 与同一 subject energy budget 的竞争请求都从不可变 pre-state 同步读取，并按需求比例缩放，因此 intent/list 顺序不是世界语义；
- ENV-E2 resolver 本身不拥有意图来源；显式 staging API 若实际提交 interaction，会在 `scientific_validity()` 中标记 provenance violation。SUBJ-OI1 已另行提供主体侧 endogenous owner，但仍不属于 Subject Graph mediation；
- checkpoint/clone 保存 interaction accounting；启用 ENV-E2 时若 checkpoint 缺该历史则硬失败，不从当前配置伪造历史。

ENV-E2 不承诺主体已经“学会拿取/搬运/存放物品”。它只冻结主体进入 object/material circulation 所需的低语义物理 seam。主体不同生命周期/能力阶段的参与强度仍只保留为 future tip；等 endogenous interaction 真正存在并出现阶段依赖扰动时再处理，不预设补偿机制。

### ENV-E3 — Object Custody / Containment / Contested Access — DONE-STAGED

ENV-E3 区分 **material carry** 与 **identity-preserving object custody**。ENV-E2 的 `resource_store` 继续表示材料进入主体内部/负载后不保留离散 object identity 的 material carry；ENV-E3 则在 `EnvironmentObjectStore` 上保留稳定 object identity，并记录 `carrier_entity_id + custody_mode` 的客观物理关系。`carrier_entity_id` **不是社会 ownership**，不会进入 ENV-D carrier。

首轮 custody mode 只有 `free / attached-exposed / attached-contained`。attached object 的位置随 carrier 物理位置更新；carrier 死亡时不会瞬间“掉落”，只要历史 entity identity 仍存在，对象保留在其最后位置且防护能力归零；只有 carrier identity 消失/槽位复用时才释放为 free。这样“尸体口袋中的对象”和“对象已经被世界释放”是两个物理状态。

`attached-contained` 会分别衰减 object emission 与可见结构 feature，并通过 `sensor_quality × exposure` 的 detection gate 决定该对象是否进入主体的 ENV-D local-object slot。custody mode 与 carrier ID 本身不对主体可见；高观察能力可以发现低 exposure 对象，低观察能力可能完全没有该 slot。当前也不自动给 carrier 一个“我拥有/我知道口袋里有什么”的语义输入；这种持续关系需要后续记忆/主体机制形成。

对其他主体携带的对象，ENV-E2 contact/transfer/deposit 在接触半径之后还需经过两层物理门：先 detection，再 contested access。contested access 使用双方现有 locomotor gene、当前 energy/integrity 与 carrier alive 状态形成相对防护能力；contained 只降低基础可操作机会，不形成绝对不可交互。确定性 draw 由 actor/carrier/object/tick identity 生成，保证 replay；引擎不使用 thief、property、owner、drunk/corpse 等社会语义。低能量/受损 carrier 自然更难防护，dead carrier 防护为 0。

explicit staging 的 attach / expose / contain / release 仍保留为 intervention，并继续使 strict unintervened provenance 失效。ENV-E3A 新增 owner-neutral `settle_transition` 普通物理 seam：任意 actor 都必须在同一 contact radius 内；free object 可转为 exposed/contained attach，当前 physical carrier 可 expose/contain/release，其他 carrier 则必须先 detection 再走既有 contested-access。transition attempt 可配置统一 energy debit；contested loss 的 integrity consequence 由 ENV-E3 统一 owner，并同时适用于 custody transition 与 ENV-E2 contested material access；两者都不读取 entity identity 之外的社会标签、lineage/population/fitness/outcome，也不产生 success reward。重复请求当前同一 custody mode 返回 `NO_STATE_CHANGE` 而不是免费成功。ordinary batch 对同 tick / 同 object 的请求使用冻结 pre-state 一次性仲裁：free object 多 actor 请求按 agility + participant-set deterministic draw 对称选胜者；已有 carrier 时把 pre-tick carrier 作为 incumbent，单 challenger 的概率精确退化到原 pairwise logistic。所有 challenger 先按 stable entity ID 排列后再累计权重，因此 request/world-row 顺序不能决定 winner。`attached-contained` 还可配置统一 per-object/tick carrier maintenance energy debit：它只读取当前 physical custody relation 与 carrier energy，不读取 action/lineage/population/fitness/outcome；默认 0 对旧 ENV-E3 identity 完全 inert。该成本专门避免“保护更强且永久免费”把 always-contained 变成静态支配策略。

ENV-E3A **仍不拥有 intent**：谁提出哪种 transition 必须由主体侧普通 runtime owner 决定；因此 endogenous pickup/drop/contain、action activation、Subject Graph mediation 与生态有效性仍未资格，也不资格化 stealing、ownership cognition、property norm、planning 或 object-use learning。

### SUBJ-OI1 — Inherited Subject/Object Intent Owner — DONE-SUBSTRATE

已实现 opt-in `inherited-linear-local-object-intent-v1`，所有权归 `[EVOLVE-SUBJECT]` 而非环境。它不扩 legacy `Action`，而用独立 append-only 55-gene block 产生 `NONE / CONTACT / TRANSFER / DEPOSIT` 四类低语义 ENV-E2 intent。旧 ENV-E2 在 owner disabled 时继续保持 704-gene width 与冻结 config identity；启用后 owner 位于 `704..759`。

输入只包括 ENV-D encoded object carrier、相对位置/距离以及主体自身 energy / `resource_store` occupancy/room。raw object material、stable object ID、reward/utility、lineage/group/population/outcome 与 Subject Graph 都不是输入。object ID 只在 inherited slot scorer 已选定 slot 之后，由 runtime 用于解析 ENV-E2 的实际 object target。

非 `NONE` intent 必须至少存在一个 objective contact-reachable slot：用 ENV-D normalized relative distance × effective radius 恢复物理距离，再与 ENV-E2 contact radius 比较。这个 affordance mask 只表达“当前动作是否物理可执行”，不是价值或 reward；visible-but-out-of-contact object 不能产生 CONTACT/TRANSFER/DEPOSIT。

endogenous owner settlement 由 ENV-E2 resolver 正常结算，不自动破坏 strict evolutionary provenance；显式 staging API 仍是 intervention。checkpoint/clone 保存 owner accounting，启用 owner 时缺失历史 hard-fail。当前只资格化**自主低语义 intent generation substrate**，不资格化 object-use learning、object permanence、planning、ecological effectiveness、fitness/selection，也不声称 Subject Graph 已介入。

代表自然 smoke 不通过移动对象、挑 seed 或调基因来制造接触成功；如果该 seed 没有 contact-reachable opportunity，`NONE` 是合法结果。SUBJ-OM1 已接续解决 observation 对**既有 locomotor direction** 的 inherited mediation；action category activation 与 Subject Graph mediation 仍继续分开治理。

### SUBJ-OM1 — Inherited Object-bearing Movement Mediation — DONE-SUBSTRATE

已实现 opt-in `inherited-linear-object-bearing-direction-v1`，以独立 append-only 16-gene block（`759..775`）消费 ENV-D encoded object carrier、relative bearing/distance 与主体 energy / `resource_store` occupancy。它只在 legacy policy 已经选择 `MOVE_RESOURCE / MOVE_SOCIAL / FLEE` 时工作：inherited slot scorer 选择 visible object slot，另一个 inherited signed projection 产生 `[-1,1]` bearing strength，把既有 movement vector 朝或背离该 bearing 偏转；**不新增 Action，也不重采样 action category**。

正/负 sign 不携带世界价值语义；stable object ID、raw object material、reward/utility、lineage/group/population/outcome 与 Subject Graph 都不是 mediator 输入。object ID 只保留 observer/runtime provenance。owner disabled 时旧 SUBJ-OI1 的 759-gene width 与冻结 config identity 精确保持；checkpoint/clone 保存 mediator accounting，启用后缺 state hard-fail。

代表自然 `54002×24` smoke 中 768 个 subject rows 有 41 个 visible+locomotor rows，41/41 实际发生 mediation，其中 19 正、22 负，但 SUBJ-OI1 intent 仍为 768/768 `NONE`。这个结果只证明新 substrate 在普通运行中真实被使用，不说明 contact acquisition 失败或成功，也不据此后验移动对象/换 seed。独立强制 inherited-genotype 机制测试保持 action 为 `MOVE_RESOURCE`，单 tick 将对象距离从 `5.0` 降至 `4.773412704467773`，只证明方向介入链可达。

### SUBJ-OA1 — Canonical-Action Custody Actuator Owner — DONE-SUBSTRATE

SUBJ-OA1 不新建 reward/action，也不重采样 canonical Action。配置冻结一个 8-entry `Action -> custody transition` actuator map；普通 runtime 只在对应 canonical Action 的原 resolution success 后，读取 ENV-D 的 `object_mask + relative_distance/effective_radius`，选择最近的 contact-visible slot，再把该 slot 的 observer-only stable object ID 交给 ENV-E3A 结算。stable ID 不参与选择，raw object material/custody identity、Subject Graph、reward/utility、lineage/group/population/fitness/outcome 均不是 owner 输入。

这个 resolution gate 是为了保持“resolved intent 才能产生普通 world mutation”的既有执行合同，但也暴露一个必须保留的科学限制：canonical Action 的旧物理语义可能改变某个 action 是否能进入 custody actuator。因此 action-map permutation 机制测试只证明 recoding seam 可审计，**不能**证明 static-action shortcut 或 legacy-action confound 已排除。下一步必须在独立 world-only feasibility 中显式比较 random/context-sensitive/always-X/action-frequency 与 action-recoded 条件；在此之前不得预注册 chronic feedback selection，也不得声称 object-use learning 或 feedback-dependent policy 已出现。

当前只资格化 **encoded object observation 可内生改变既有 locomotor direction 的 substrate**。不资格化 observation-conditioned action activation、autonomous contact acquisition、object-use learning、planning、ecological effectiveness、fitness/selection，也不声称 Subject Graph 已介入。下一主体建设点应是 observation-conditioned locomotion/action activation；物理传播域与 Subject Graph port 的映射仍不在本阶段定义。

### ENV-F — Spatial Niche Composition — DONE

已实现 opt-in `abiotic-process-window-gates-v1`。ENV-F 不新增 material operator，也不改变 ENV-B 的同步 pre-step settlement；它只把现有 object process 与独立配置的 composable abiotic fields 组合成**时空 process opportunity window**。每个 gate 绑定一个 `process_id`、一个客观 field（`terrain / signal_openness / hazard`）、采样位置（source；transfer 还可选 target）与 `[lower_bound, upper_bound]`。同一 process 的多 gate 使用逻辑 AND。

Gate 在每个 tick 按当前 composable abiotic field 的 object-cell 值判定 process 是否物理可用。关闭 gate 只让该 process 本 tick 不参与 demand/settlement；它不创建材料、不销毁材料、不修改 process rate，也不读取 entity、alive、population、lineage、group 或 outcome。ENV-E1 的 material closure 因而仍只通过既有 material roundoff ledger 漂移。

代表配置 `mvp_short_spatial_niche_composition_v1.json` 在同一 5-edge 强连通闭包上叠加 terrain/hazard 的时空 gate；128 tick 中不同 edge 出现不同 open/closed 历史，同时 `closure_residual=0`。这证明已有对象×过程可以被独立 abiotic geography 切成不同的时空机会窗口，但**不构成 ecological niche differentiation 或 environmental plurality 的正式资格证据**。

ENV-F 仍是 world-only。subject-object interaction、Subject Graph ingress 与主体生命周期阶段对闭包的干预都没有加入；后者继续只作为 future tip。正式多元性资格审计仍保持 PARKED，下一步转向低语义 subject-object interaction 的所有权与守恒边界。

### Runtime orchestration ownership

ENV-E1 同轮把 `Simulation` 中已经独立的 coarse run/checkpoint orchestration 移入 `src/se/runtime/run_orchestration.py`：`run()`、周期 compact checkpoint、metrics cadence、termination/final metadata 由 mixin 拥有；权威 per-tick scientific settlement 仍留在 `Simulation.step()`。`sim.py` 从 2499 行降至约 2204 行，`<2500` 架构门不放宽，从结构上留出后续增长余量，而不是继续贴阈值修剪。

## 10. 当前非目标

当前阶段不做：

- 以《环世界》《文明》的物品/收益类别直接建模；
- 大量 object archetype 枚举；
- 为了得到规划、语言或 communication 正结果而反向设计环境；
- 全量 Event Sourcing；
- 完整 Ghost Simulation 平台；
- 跨实体 sensory-window / network-topology 正式实验；
- 正式环境多元性资格面板。

游戏系统只可借鉴 source→stock→transform→transport→consume→sink→regenerate 的系统闭环，以及地形/空间条件对 opportunity structure 的影响，不借用 gold、food、production、happiness 等人类压缩价值语义。
