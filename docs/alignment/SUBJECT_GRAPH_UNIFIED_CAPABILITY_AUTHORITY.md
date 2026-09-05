# Subject Graph unified capability alignment

> **ACTIVE ALIGNMENT AUTHORITY。** 本文件只保存跨迭代仍然成立的 Subject Graph 方向、阶段边界和不可绕过的科学解释规则。它不保存版本日志、单轮设计、panel 数字、seed、target hash 或未冻结的下一步方案。

当前状态、活动任务和 capability 判定以 `state/governance_manifest.json`、五个 canonical registry、`docs/PROJECT_STATUS.md` 与 `docs/results/` 为准；具体实现合同以 manifest 登记的迭代 source 为准。

## 1. 根问题

项目要测量统一 Subject Graph 的能力边界，而不是预装一个能通过指定 benchmark 的算法。长期问题有四层：

1. graph 是否能在跨 tick 的普通输入、内部状态、recall 与反馈中形成可持续的认知过程；
2. graph 是否能从自身 Action 之后的延迟客观后果形成可识别的学习改变；
3. 这种改变是否经普通 policy 与 world consequence 显化，而不是由 observer/select 直接写入；
4. 在没有 designer scalar reward 的前提下，普通生命周期后果能否形成跨代的选择压力，筛出有用的学习结构。

“能观测 causal truth”“给定正确 locus 后能安全写入”和“主体自主形成归因”是不同能力，任何一层的证据都不能替代另一层。

## 2. 统一运行闭环

长期架构边界保持为：

```text
ordinary observation / body state
        + retained graph state
        + bounded prior ThoughtEvent recall
        + ordinary delayed feedback
                    ↓
              Subject Graph
              ↙          ↘
       ThoughtEvent      Action / candidate
              ↓               ↓
           retention      ordinary world
                              ↓
                     delayed objective consequence
                              ↓
                 graph feedback and local plasticity
                              ↓
                     future graph computation
```

遗传 base 参数与 lifetime learned delta 必须保持可区分。反馈可以影响 graph computation 和已有 eligibility/plasticity，但不因此产生独立的 attribution engine、critic、Q、planner 或 semantic reward owner。

## 3. 输入、身份与事实边界

- `Objective-Fact` 是客观事实，不是价值、reward 或 designer preference。任何 adapter 只能完成普通转导和尺度合同，不得把答案标签、正确 target、correct Action 或期望选择送入主体路径。
- 稳定 entity、subject、event、item、row、tick 和 cognition identity 属于 structural sidecar/lifecycle/provenance；进入 neural float 的内容必须有独立的中性 schema 和 exact owner binding。
- recall 只能消费满足时序、身份和生命周期合同的既有事件。strict-prior、same-tick exclusion、过期、驱逐、重映射和歧义都必须 fail closed；observer 能看见 identity 不等于主体获得了正确解释。
- cognition emission order 是因果顺序，不是 priority scalar。operation 没有隐含的 `continue/stop`、Goal、winner 或 completion 语义；adapter 不得用 `argmax`、latest、top-k 或 selector 代替主体能力。
- response knowledge、candidate、residual 和 carrier 可以作为中性结构/事实接口，但它们不能自动成为 Goal、value、teacher 或 selection pressure。

### 3.1 Representation boundary non-regression

关闭一个 identifiability seam 不等于允许把所有 structural sidecar 展开成长期 neural vocabulary。任何 graph-visible representation extension 都必须同时满足：

- **producer / declared / consumer / actuator capacity 一致**：声明给 graph 的容量必须能由 ordinary producer 实际产生，并能由 downstream actuator / consumer 完整解释；纯兼容保留的 dormant 容量不得进入 birth mutation 或自然选择面；
- **identity 与 content 分离**：stable entity/event/item/source identity继续由 sidecar证明；若 exact reference需要进入 graph，只暴露完成计算所需的最小中性关系，不把 raw identity、slot编号或 observer label变成 semantic embedding；
- **graph-derived intermediate 不做无界 echo**：candidate、parent、relation、source-match 等若本来就是 graph operation / ThoughtEvent 的派生结构，不能因为 downstream 需要再次读取就默认按固定 one-hot 大规模回灌。优先让 unresolved composition 保持在 graph state / ThoughtEvent / recall 中；fixed structural codebook 只能作为明确 treatment/control，不能自动代表自然认知表示；
- **proposal neutrality 与 consumer neutrality 分开证明**：mutation sampler 对 coordinate 置换对称，只能证明 proposal prior 不读语义；若 consumer 把 coordinate固定解释为 Action/entity/query 等角色，整个 representation 仍然包含设计者 codebook，必须单独计入 representation debt。

结构化知识也服从同一边界。长期 natural route 应复用一个 physical information transport owner 和一个 Subject Graph cognition owner；legacy knowledge copy/verification/storage 可以作为内容与成本 substrate，但独立 knowledge→Action residual、第二 latent router 或绕过 physical SignalEvent 的平行 transport 只能保留为 baseline/control，不能与统一图共同成为生产 cognition authority。

## 4. 学习与内生价值

项目禁止的是 designer-defined scalar reward，而不是普通客观后果对 graph 的作用。最低可接受的 reinforcement-like learning 闭环是：

```text
ordinary action consequence
        → graph-owned interpretation / existing feedback route
        → lifetime plasticity
        → changed future graph/action
```

行为是否改变必须由 ordinary policy/world outcome 与适当的 cut、recoding、memory 和 identity controls 共同判断。不能从 observer 计数、residual sign、carrier support、slot、ordinal 或单次 bias 差异推出价值学习。

## 5. 催化筛选的前置门

催化实验的选择压力必须由普通世界后果产生，而不是环境读取主体的 desired policy、value sign、alive、population 或 lineage 后定向调参。长期准入至少需要分别关闭以下三道门：

1. **Exposure**：普通随机探索有机会产生可审计、联合且不靠答案注入的有效行为上下文；
2. **Learning**：主体能在 ordinary consequence 下形成可重复、身份可识别且可由 cut 隔离的 lifetime learning；
3. **Selection**：该学习结构在普通跨代 lifecycle consequence 下获得可重复的 heredity/fitness 差异，而不是由筛选器、固定比例、单一资源库存或人工 reward 制造。

受控组件、recording-only observer、局部 transport/lifecycle 接缝、普通 feedback 更新或单次行为成功，都只能关闭各自明确覆盖的局部 owner/exposure/identifiability 问题；它们不能相互替代，也不能直接授权催化筛选。

### 5.1 Baseline genetic selection 与 horizontal knowledge 必须正交

结构化知识传播可以显著加速 discovery reuse、降低重复探索，并让 sender/receiver/storage/routing/verification 与 lifetime content 共同演化；但它**不是 ordinary long-horizon genetic selection 存在性的前置条件**。在 knowledge route 关闭的 U0 中，只要存在可遗传表型差异和 ordinary reproductive consequence，足够长程仍应允许出现非中性的 heritable selection response。若完全没有这种响应，首先审查 representation/action reachability、heredity/mutation survival、ecological gradient/stationarity 与实际 horizon/scale，不能仅归因“尚无知识传播”。

这里要求的是 population/ancestry 层面的非中性遗传响应，而不是某个设计者命名的 cognition 指标在所有 source/world 都单调上升。合法 evidence 可以包括 heritable variant 与 ordinary reproductive consequence 的可重复关联、descendant/ancestry mass 相对 neutral drift 的 enrichment/depletion、以及 cohort-level ordinary function 的跨代适应性变化。

knowledge-ON 是之后的正交 treatment：它可以改变 adaptation rate、sample efficiency、information reservoir 与 selection landscape，但不能用 ON 的 positive 替代 OFF baseline 的 genetic-selection existence；同样，OFF baseline较慢也不能推出 knowledge 没有长期价值。

## 6. Observer、probe 与受控组件

observer/oracle/select 可以用于验证主体之后的链路，或用于受控组件的诊断；但在验证某项主体能力时：

- probe 答案不得进入该能力的主体输入、policy、settlement 或 learning route；
- controlled middleware 可以固定要隔离的外部条件，但必须显式声明它没有承担被验证的 locus、target、value、winner 或 semantic stop；
- observer 字段只能改善可识别性和审计，不能按观察率改变 graph、capacity、ports、horizon、policy、resource 或 learning；
- 正面结果必须保留 negative、cut 和 ambiguity accounting，不能用重命名把缺失 exposure 写成 learning。

## 7. 阶段边界与文档职责

- 长期方向和阶段硬门只写在本目录的 active authority；不得把每一轮的假设、实现细节、临时解释或下一步计划追加到本文。
- 当前状态与开放问题由 `docs/PROJECT_STATUS.md`、`docs/SCIENTIFIC_ISSUES.md` 和 machine registries 维护。
- 当前迭代的设计、停止条件、迁移记录和未冻结判断写入 `docs/迭代/`；冻结数字、source identity、assessment 和完整结果只写入 `docs/results/`。
- 机制合同归 `docs/ARCHITECTURE.md`、`docs/PARTITIONED_SUBJECT_GRAPH_VM.md` 或对应专项 owner；本文只保留跨迭代边界和链接。
- 如果新设计会改变上述方向，必须先走独立准入审查并更新唯一 owner，不能在实验实现或状态补丁中静默改写。

## 8. 明确不授权

当前长期边界不授权：

- designer reward、固定 value/Goal/Desire coordinate、semantic completion 或 stop channel；
- selector、winner、A7、causal binder 或 current-field 代替主体选择要学习的 locus；
- 用不断增加的 audit、seed、horizon、density、resource、threshold 或 response window 救既有 negative；
- 用局部 target/address 暴露、受控 transport、ordinary feedback 更新或 observer trajectory 代替真实 entity-local solving、lifetime learning 或跨代 selection；
- 在 exposure、learning、selection 三道门独立关闭前启动催化筛选。

## 9. Genome / Graph ownership 的长期架构分层

统一 capability 主线现在把“遗传表示”和“运行时图组织”拆成两个长期 authority：

- `SUBJECT_GENOME_DEVELOPMENT_AUTHORITY.md` 负责可遗传材料、gene relation 与 birth-time development 边界；
- `SUBJECT_GRAPH_OWNERSHIP_ARCHITECTURE_AUTHORITY.md` 负责 stable graph identity、heritable ownership organization、并行编译、probe/credit identity，以及 fully dynamic lifetime ownership 的长期 transaction 设计。

该拆分不改变本文件的 Exposure / Learning / Selection 三道门，也不把任何 owner 设计自动升级为 capability evidence。当前优先架构候选若以后独立准入，是 **出生时由 genotype 编译 owner map、实体一生 immutable**；fully dynamic lifetime owner 虽完整保留为未来设计，但当前明确 `NOT IMPLEMENTED / NOT ADMITTED`。

`biosim4` 只提供“genotype 描述局部结构与连接、个体再形成 neural phenotype”的编码启发；不得迁移固定 sensor/action/neuron capability 词表。HeteroSpikingStateNet 只提供 stable identity / dense handle、role / morphology 正交和 compiled ownership transaction 等工程启发，不是本项目 science evidence，也不得把 FunctionalDomain、shared/routed 或固定 K 变成本项目语义。

最重要的治理边界是：**历史 co-localization mismatch 只能作为长期架构动机，不能证明 latent ownership 已经必要。** 当前科学动作只由 active machine state 指定，并应优先完成更便宜的 existing-owner causal / policy diagnostics；只有这些既有 owner 诊断仍不足，并出现独立 unexplained evidence 后，heritable ownership 才能进入正式 mechanism-admission。
## 10. Stable entity address 与 locomotor execution 必须分层

稳定 entity address 可以作为普通 Action 的结构化参数，但它不是位置 oracle、value、mate label 或 action selector。若未来把 entity address 接到 locomotor execution，必须保持以下长期边界：

- canonical Action 仍由普通 policy / Subject Graph 既有 arbitration 决定；address mediation 不得重采样或覆盖 Action 类别；
- stable ID 只有在当前可观察/可绑定的 objective surface 上才能取得 current physical bearing。retained address 在当前不可观察时必须 fail closed，不能由 world 直接恢复远距离位置形成免费 GPS；
- world 可以在 Action seam 用当前 physical positions 解析 minimum-image bearing，但坐标、hidden genotype/lineage/structural class、fitness 或 observer outcome 不因此成为 neural target feature；
- entity-targeted locomotion应复用普通 movement 的 time/energy/terrain/load/embodiment成本和 stale/dead/remap 生命周期语义；不能通过扩大 sensing/mating radius、teleport 或 free donor 获得 contact；
- unparameterized movement语义必须保持不变；与其它 bearing mediator 同时启用时必须定义显式 precedence，禁止 silent double steering；
- reproduction、communication、cooperation、competition等可以共享同一 role-neutral entity interaction transport；若一个设计只为 mate search服务，必须证明通用 owner不足并另立机制准入。

因此“observed entity address 可被行动化”与“主体知道哪个 entity 值得接近”是两个不同能力。前者可以是通用 world-action substrate；后者仍必须由主体可观察事实、普通学习/遗传与世界后果形成，不能由 observer label补上。
