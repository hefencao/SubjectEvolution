# Subject Genome / Development Alignment

> 状态：**长期架构对齐 / 当前实现前置约束 / 不构成机制准入**
> 语言权威：zh-CN
> 当前重点：本文件只定义“遗传什么、出生时如何形成图表型”的边界；图与 ownership 的详细架构由 `SUBJECT_GRAPH_OWNERSHIP_ARCHITECTURE_AUTHORITY.md` 负责。

## 1. 为什么把 Genome 与 Graph 分开

SubjectEvolution 当前的 SubjectVM 已经有可遗传的节点、边、端口、门、retention、feedback ingress、eligibility 等结构字段，但“当前存储里的结构数组”仍接近**直接表型**。未来若要让网络组织方式本身进入演化，必须把以下两件事分开：

1. **Genome / development**：描述可遗传材料、关系和发育规则；
2. **Graph phenotype**：一个实体出生后真正执行、学习、被 probe 和被 world consequence 作用的网络。

这不是为了把网络拆成设计者预定义的功能模块。相反，分层的目的正是避免把“某个 gene 是 memory / Learning / reproduction / planner”这类语义写进基因型。

项目长期原则是：

> **基因描述局部结构材料、结构关系和组织自由度；基因的实际功能由整个图、连接、运行状态、环境交互和 lifetime Learning 共同产生，而不是由 gene type 名称预定义。**

## 2. 不采用 biosim4 式固定能力词表

`biosim4` 可作为一个有限的编码思想参考：genome 描述局部单元及其连接，个体再由 genome 形成运行时神经网络。但 SubjectEvolution 不迁移其固定 sensor / neuron / action 等语义词表，也不把有限 hard-coded capability 视为本项目 gene ABI。

原因是 SubjectVM 的节点功能具有强组合性和上下文依赖：一个节点最终表现为 retained-state carrier、feedback processor、policy contributor、oscillatory element 或其它角色，取决于：

- 自身 operator / bias / retention / ports / gates；
- incoming / outgoing graph；
- activation phase / delay；
- 与其它节点共同形成的 dynamical regime；
- lifetime learned deltas；
- world / feedback / policy context。

因此不得设计：

```text
GeneType = Memory
GeneType = Learning
GeneType = Selection
GeneType = Reproduction
GeneType = Planner
```

也不得因为某个实验当前缺某种能力，就新增一个以该能力命名的 gene type。

## 3. Genome 的候选分层

以下只是长期 representation boundary，不是已准入字段表。

### 3.1 Structural gene

节点与边继续是最基本的结构材料。长期可把当前 structural arrays 视为 node/edge gene 的 expressed fields，例如：

```text
NodeGene
  stable structural identity
  operator / phase / period
  bias / retention
  input / output / feedback / signal / target / recall ports and gates
  modulation / eligibility structural parameters
  latent organization key        # future candidate

EdgeGene
  stable structural identity
  source / target identity
  delay / bandwidth / forward gate / phase mask
  eligibility structural parameters
  latent organization key        # future candidate
```

这些字段仍然是**通用神经材料**，不声明节点“应该做什么”。

### 3.2 Ownership-development gene

长期候选可再增加 role-neutral 的 organization genotype，例如：

```text
OwnerGene
  stable owner-gene lineage identity
  latent prototype / key
  active-or-dormant structural state
  organization/development parameters
```

Owner slot 名称无语义。`owner 0`、`owner 1` 不对应 shared/private、Learning/memory、Action/reproduction 等固定角色。

### 3.3 固定的是物理上界，不是有效角色数

工程上可以固定 `K_max` 作为 bounded storage / compilation 上限，但有效 owner 数 `K_effective` 应由遗传状态决定：

- dormant owner 不参与当前 phenotype；
- owner 可以在遗传中复制、失活、漂移或被后代淘汰；
- owner label 必须 permutation-exchangeable；
- 跨代分析不得假设 `parent.owner_2 == child.owner_2`，只能依赖稳定 gene lineage / prototype ancestry / structural correspondence。

固定 `K_max` 是资源边界，不是预定义功能模块数量。更进一步，`K_max` 也**不是 genotype 的逻辑表达宽度**：organization genotype 不得被压缩成固定小词表的 owner category。遗传组织自由度应来自 gene relation / linkage / development 参数，最后才编译成 opaque bounded runtime handle。

### 3.4 Chromosome / linkage 是跨 gene 组合保持的长期 owner

当前 fixed-locus bridge 对每个 node/edge locus 独立选择 parental origin，适合先打通 two-parent ABI，但会持续拆散跨多个 loci 的共适应组合。长期不能用 task-specific motif binding 或“哪些字段应该一起”的 designer 列表修复；应引入 **role-neutral chromosome/linkage geometry**：stable gene identity 与遗传位置/连锁关系分离，重组在 linkage space 中发生 segment/crossover，而不是每个 locus 独立掷硬币。

linkage 本身必须可遗传、可变异并保持 role-neutral：不得存在 Goal/Memory/Learning/Planner chromosome，也不得读取 fitness、probe、hidden task role 或历史成功 motif。chromosome adjacency 只改变跨代共同保存概率，不直接声明 runtime owner membership。NGLK 只是同一 node 上 mutation host covariance 的局部 bridge，不能替代 chromosome-level organization。

第一设计不自动授权 variable-length genome、duplication、inversion 或 transposition；但 representation 必须给这些后续扩展保留 stable identity 与 provenance 边界，避免 fixed positional layout 再成为永久 ABI。

## 4. 出生/遗传边界：当前优先方向

当前优先设计是 **Genome × Ownership 联合的出生时一次性发育/编排**，不是实体生命周期内动态 owner：

```text
parent genotype
    ↓ inheritance / mutation / recombination
child genotype
    ↓ developmental graph decode
    ↓ birth-time ownership compilation
child graph phenotype + immutable lifetime owner map
    ↓ dynamic neural execution / lifetime Learning
entity death
```

即：**owner assignment 只在遗传/出生时重新形成；同一实体生命周期内保持不变。**

这个选择不是说 fully dynamic owner 永远不需要，而是当前阶段有三项直接优势：

1. **因果分析简单**：first-write、same-owner、policy divergence、fitness consequence 不需要再追踪中途 owner drift；
2. **并行编译稳定**：昂贵 latent assignment / worklist preparation 可放在 birth preprocessing，一生复用；
3. **状态语义稳定**：node/edge recurrent state、learned delta、eligibility 继续绑定稳定结构身份，不需要 owner split/merge migration。

## 5. 遗传什么，明确不遗传什么

若未来实现 birth-compiled ownership，长期原则应保持：

### 可遗传

- 通用节点/边结构；
- topology / port / gate / retention 等已授权 structural variation；
- latent ownership keys / prototypes / active owner slots（若该机制以后独立准入）；
- owner assignment **生成规则的遗传参数**。

### 不直接遗传

- lifetime learned deltas；
- local / sampled-policy eligibility values；
- runtime node states；
- 当前 world observation；
- experiment probe labels；
- fitness / reward / “成功 owner”标签；
- fully dynamic 模式下的瞬时 runtime owner assignment，除非未来另有明确 developmental heredity contract。

newborn 必须从 genotype 重新形成 phenotype；不得把亲代运行时的“哪个 owner 最近更成功”作为隐式 Lamarckian sidecar复制给后代。

## 6. Birth compiler 的职责边界

未来 `BirthGraphCompiler / BirthOwnerCompiler` 如果实现，只允许读取：

- child genotype；
- genotype 内的 stable structural relationships；
- bounded resource constants / compiler schema。

它不得读取：

- 亲代或历史 lifetime fitness；
- reproduction outcome；
- assessor / probe 结果；
- correct Action；
- experiment pair label；
- hidden task role。

第一版 compiler 必须 deterministic、只读 genotype，但不再把 `latent key → K 个 prototype → argmax owner slot` 视为默认终局，因为这会把组织逻辑宽度重新压成固定小词表。允许的最低设计应比较 factorized/relational organization 参数、chromosome-linked developmental relation 与 bounded handle compilation；`K_max` 只约束最终执行资源。复杂 learned partitioner 或 outcome-conditioned developmental program 仍不应作为第一实现，因为它们会把“什么是好组织”重新硬编码进 compiler。

## 7. 与当前 SubjectVM inheritance 的关系

当前生产机制仍以 `SubjectVMStorage.structural_array_names()` 为结构继承边界，dynamic state / eligibility / learned deltas 在 newborn reset；本文件不改变该实现事实。

未来 genome abstraction 若进入代码，必须先证明：

1. **default-off exact parity**：禁用新 genotype/development schema 时，当前 structural inheritance 字节/语义不变；
2. **genotype→phenotype deterministic identity**：同 genotype / compiler version 得到可复验 graph/owner manifest；
3. **clone/checkpoint 可审计**：genotype 与已编译 phenotype 的身份关系清楚，禁止 positional silent fallback；
4. **不把 acquired learned state 误归入 genotype**。

## 8. 与图架构文件的分工

本文件回答：

> “哪些信息可以成为遗传材料，以及出生时怎样从遗传材料形成实体网络？”

`SUBJECT_GRAPH_OWNERSHIP_ARCHITECTURE_AUTHORITY.md` 回答：

> “形成后的图如何表达 owner、如何保持 stable identity、如何并行执行、如何被 probe，以及 fully dynamic owner 若未来开放需要哪些 transaction/credit 约束？”

当前研发重点改为二者共同设计：Genome 负责 chromosome/linkage 与可遗传 organization parameters，Graph Ownership 负责把它们在出生时编译成 lifetime-immutable execution/read/write responsibility manifest。两边都不得单独固化成永久 positional ABI。

## 9. 参考项目边界

### biosim4

只借鉴“genotype 描述局部结构/连接，个体从 genotype 构造 neural phenotype”的思想。明确不迁移：

- 固定 sensor/action/neuron gene capability 词表；
- benchmark/world-specific gene semantics；
- 把有限 hard-coded behavior primitives 当作本项目进化空间。

参考：`https://github.com/davidrmiller/biosim4`

### HeteroSpikingStateNet

只作为本地独立项目的工程思想参考，不作为 SubjectEvolution 科学证据，也不共享其项目状态。可借原则只有 stable identity / runtime handle 分离、role / morphology 正交和 compiled execution；FunctionalDomain、shared/routed、固定 K 等概念不得直接成为 SubjectEvolution genotype 语义。


## 10. 当前准入的第一 bridge：same-config fixed-locus two-parent recombination

当前 source-first mechanism-admission 已确认：当前 production 的 single-parent clonal heredity 是一般 search-geometry restriction，而 `SubjectVMStorage` 已在所有同-config实体上使用固定 `node_id=1..N / edge_id=1..M` structural identity template；当前 single-parent inheritance 也一直按这些 loci 复制 structural fields。

因此，**第一版 genome bridge 允许把这些 config-scoped stable structural IDs解释为 role-neutral hereditary loci**，在同 schema/config/capacity/region layout 的两个 parent之间选择完整 `NodeGene` / `EdgeGene` allele。该 bridge：

- 不把 locus ID解释为认知角色；
- node allele必须整组继承，禁止逐field crossover；
- edge allele必须整组继承，source/target继续引用stable node loci；
- node / edge parental-origin默认独立，不预装模块linkage；
- recombination后由只读child genotype/config bounds的deterministic birth compatibility compiler处理机械冲突，并显式记录recombination load；
- acquired learned delta、eligibility、runtime state仍不遗传；
- parent pair交换必须保持遗传结果exact；
- same-config fixed loci只是阶段性bridge，不资格化variable-length genome、gene duplication或evolvable linkage；当前 architecture priority 正是重新审查 chromosome/linkage + birth-compiled ownership，不能继续把 independent fixed-locus origin 当终局 organization。

工程仍按三层分开：default-off recombination kernel/compiler 已完成组件实现与 FULL；optional sparse two-parent genetic parentage、即时 ancestry、checkpoint/clone 和 Birth ABI integration 也已完成 FULL；第三层的首个 default-off natural local reciprocal producer 已完成 shared-runtime implementation 与 fresh post-refactor bounded FULL。它复用双方各自已 accepted birth及普通 debit，不创造 passive donor；科学激活、其它双亲物理成本模型与 Selection 不得与前三层自动合并。不得把显式 donor sidecar或默认关闭的 producer 误写成已验证自然配偶选择。

### 10.1 natural genetic exchange 的首选桥接原则

在 production 仍以 ordinary `REPRODUCE` Action、既有 energy/fertility eligibility 与 capacity arbitration 产生 birth 的前提下，第一版 natural horizontal genetic exchange 优先考虑**局部 reciprocal accepted-reproduction pairing**，而不是 passive donor 或新 mate-selection network：

- 只允许同一 tick 已分别通过 ordinary reproduction eligibility 与 capacity acceptance 的 distinct actors进入 pair；
- 物理 locality 复用现有 periodic spatial-cell 邻域几何，但不得把 `policy.partner_samples`、signal detection、social relation、knowledge、fitness、lineage 或 probe label变成 mating eligibility；
- pairing 一对一；paired actors各自原本的 accepted birth都保留，各自原 ordinary reproduction debit也保持不变，pairing只改变 hereditary donor set；
- unpaired accepted birth继续单亲，不得为了满足 two-parent ABI 强造 mate；
- passive non-acting donor、active mate search、mate preference、扩大 mating radius与 semantic/genetic-distance matching均需另立机制/成本审查；
- mixed single/two-parent batch representation 与 ancestry-aware observer必须先于 natural integration；legacy `lineage_id` 不能拥有 recombinant heredity/Selection claim；
- 在 shared-runtime integration 前，必须先以 recombination OFF 的 ordinary-world observer量化真实 local reciprocal opportunity；若供给不足，优先审查 population density / spatial scale / encounter regime，而不是 result-first 放宽 locality。

这一路径是**facultative local reciprocal recombination bridge**，不是 obligate sexual reproduction，也不是对 mate preference 的长期否定。它的目的只是先消除 single-parent search geometry，同时最大限度避免免费 genetic donor、designer assortative mating 与新增认知协调任务。

### 10.2 frozen opportunity audit 后的 mixed parentage / ancestry prerequisite

frozen ordinary-world opportunity audit 已排除 primary reciprocal supply 的“绝对为零”解释，但观察尺度仍很稀疏；该稀疏性只作描述，不形成结果后 adequacy threshold。它使 natural integration 前的工程 prerequisite 从抽象要求收敛为两个明确 owner contract：

- **mixed parentage**：default-off Birth ABI 已支持 sparse request-indexed two-parent override；unpaired accepted births继续 exact single-parent，不使用 zero/sentinel donor，也不强造 mate；
- **ancestry measurement**：长期 ancestry 不重解释 legacy `lineage_id`，也不在 EntityState 常驻无界历史 DAG；committed `BirthAllocationPlan` + 注册后的 child subject identity 已可物化 bounded per-birth single-parent/two-parent ancestry event，study/observer按需要流式递推 tracked ancestry。

这两个 prerequisite 已作为 shared-runtime/default-off substrate 完成工程与 FULL。后续 source-first insertion/cost/observer 审查进一步准入的**仅供独立工程、默认关闭** natural bridge现已实现并通过 dedicated/focused：在 ordinary resolver 已冻结 accepted `BirthRequestPlan` 后、`BirthAllocation` 前，以 frozen local reciprocal accepted-`REPRODUCE` hash-greedy rule纯粹附着 sparse genetic parentage；ordinary eligibility/capacity、birth count、physical parent、position/endowment与既有 energy/fertility debit不变。production spatial-bucket edge enumeration对 frozen exhaustive reference exact parity，unpaired birth保持single-parent，pre-existing parentage/malformed identity fail-closed；bounded `last_birth_ancestry_events`只作checkpoint/clone provenance。**该实现已工程 FULL 接受，但 canonical/default 配置仍 disabled**；zero-Simulation activation/estimand review 已冻结首次 scientific activation 必须采用 common untreated prehistory → prospective first opportunity → exact tick-start branch，并要求在任何 world activation 前另行冻结 fresh、checksum-bound preregistration。该 review/target 只准入可识别的实验路径，不是 producer 已在 canonical production 中启用。environment/encounter调整、passive/global donor、mate preference/search、Selection/V7仍需后续独立准入。

### 10.4 default-off reciprocal producer 的 scientific activation estimand

工程 FULL 只证明 producer 可以安全存在，不能把 default-off capability 直接当 fitness/Selection 证据。首次 scientific activation 必须使用 **common untreated prehistory → prospective first local reciprocal opportunity → exact tick-start checkpoint branch**：机会由与 production 相同的 pure pairing transform 在 disabled common world 上 observer-only 计算，不能事后按 enabled outcome 选择 source。

首个 exposure tick 上所有 recombinant request-row newborns 构成两臂同一 landmark cohort；长期 genetic contribution 由 study-local birth-event ancestry credit 递推，而不是 legacy `lineage_id` 或 physical-parent successful-parent 统计。primary 是固定 follow-up 终点的 living genetic ancestry mass / landmark founder。供给不足与 effect direction 必须分别判定；固定 panel 不允许 unexposed seed replacement、run-until-k、window extension 或 environment/locality/donor rescue。任何 development-grade positive heredity effect 也只进入独立 Selection review，不自动资格化 Selection/V7。

### 10.5 first activation 后的 heritable-contrast requirement

首次 checksum-bound reciprocal ancestry/fitness activation 已证明 common local pair opportunity 可以达到预注册 support floor，但没有资格化 positive descendant-ancestry direction。后续 frozen-raw source review 又把 null direction 分解到更上游：exposed parent 的 BODY genotype 只含极少 strategy-locus variation，而两亲 SubjectVM heritable structural arrays 在 observed pairs 中 exact identical；scratch recombinant inheritance 也没有制造 SubjectVM structural child contrast。

因此 natural genetic exchange 的下一 prerequisite 不再是“再证明 pair 非零”，而是 **pair 内必须存在可交换、可遗传、可表达的 variation，并且不同 heritable branches 要能在不引入 designer mate semantics 的条件下自然混合**。同一 legacy lineage 只可作描述，不能直接升级成 kin-avoidance eligibility。提高 mutation、扩大 locality/density、global/passive donor、active search、offspring dispersal或 genetic-distance preference 都属于不同机制/成本域，必须 source-first 比较后独立准入。Selection effect 在 treatment contrast 足够前不可由 null ancestry panel单独识别。

### 10.6 standing-variation provisioning 与 local mixing 必须独立审计

当 scientific baseline 通过 outcome-independent founder bootstrap 提供 standing structural variation 时，**该 variation 的存在只证明该 baseline 有可用全局 variation，不等价于 production initializer 或 birth mutation 已具备同等 de-novo diversity-generation capability**。反过来，若全局 standing variation 丰富但 reciprocal accepted-reproduction neighborhood 仍高度同质，则首先应独立量化 existing mechanism 的 direct heritable-contrast / mixing supply，而不是结果后提高 mutation 或改 encounter ecology。

该 supply audit 应优先读取直接遗传量（例如 BODY genotype loci 与完整 SubjectVM structural heredity surface），legacy lineage 只能作描述性 sidecar；不得把 lineage avoidance、genetic-distance preference、global donor 或 active search 偷渡为观测器。若 unchanged baseline 的 direct contrast supply 确认不足，offspring/adult dispersal、radius/density/geometry、mutation/development 与 mate-search/preference 仍是不同机制/成本域，必须分别 source-first admission。

### 10.7 hard-cap capacity 与 reciprocal transaction 语义必须分开

当 ordinary reproduction 的 physical capacity owner 是“一条 accepted request消费一个实体slot”时，post-acceptance reciprocal pairing若要求双方各自保留一份 birth，就天然需要同一 tick 至少两个 free slots。若 unchanged-baseline evidence 已显示 local双方均为valid reproduction candidates但 two-slot availability缺失，则**只改变 capacity priority/rank不能被视为充分修复**；必须显式区分：(a) 保留两份 ordinary birth/debit但引入跨tick reservation/transaction，或 (b) 定义 one-slot joint two-parent birth并重新审 cost、fertility、genetic credit、physical parent、placement/endowment与progress accounting。不得用提高population cap、降低proposal pressure、temporary over-cap或mate-search绕过这组语义。任何 joint/deferred model都必须default-off、source-first独立准入，lineage/genetic distance不得成为capacity priority。

### 10.8 one-slot joint reproduction 必须以 contribution-weighted transaction 守恒

若 hard-cap evidence 已证明 ordinary eligible/final-REPRODUCE pair 有 genetic mixing需求但同tick two-slot supply缺失，则可 source-first审查 **one physical birth event / two acting genetic parents**，但不得把 second parent变成free donor或把 two-parent sidecar本身重解释成付费合同。可准入的通用边界是：双方仍各自满足完整 ordinary reproduction eligibility；对固定 genetic contribution weight，energy debit、fertility debit与offspring endowment使用同一 contribution weight分摊/合成，使每个parent的 cost-per-genetic-credit与single-parent保持同尺度，并保持一个child的总event debit/endowment守恒。acting participation必须由独立 transaction sidecar拥有；legacy physical carrier只能由role-neutral stateless rule选取并继续拥有placement/lineage compatibility字段，genetic ancestry仍由parentage/ancestry owner维护。joint capacity应以birth event为slot单位，不能用lineage/genotype/fitness作为priority。deferred two-slot queue因跨tick reservation/staleness/checkpoint/fairness债务必须独立准入。任何joint transaction必须default-off，shared implementation完成FULL后仍需另做scientific activation；Selection/V7不自动开放。 当前 0.277.0 `local-reciprocal-joint-birth-v1` 已完成 shared-runtime FULL 并作为 default-off substrate接受；canonical仍是 `independent-birth-v1`。该工程完成只关闭 transaction-owner 缺口，不构成 natural fitness/Selection 证据。

### 10.9 joint expression 之后：participant breadth、genetic credit 与 pairing contrast 必须分开

首次 repaired fresh joint activation 已证明 one-slot/two-acting-parent transaction 在 ordinary lifecycle 中真实表达，但没有资格化 positive living descendant-ancestry effect。后续 zero-Simulation frozen-raw review 进一步冻结三条长期边界：

- **acting-parent breadth != physical descendant throughput**：one-slot joint event 可以让两个付费 parent 同时成功，却仍只产生一个 physical child；successful participant count 因而不能替代 birth throughput；
- **two-parent event count != ancestry mass**：genetic contribution 必须按 parentage/ancestry credit owner递推，event数量不能替代 ancestry-weighted descendant birth mass；
- **pair availability != useful heritable contrast access**：actual first-effective role-neutral landmarks 可以落在 near-clonal local patch。当前 frozen landmarks 的 BODY variation 极稀疏，SubjectVM heritable structural surface全同；legacy lineage只作描述。

因此下一层不是把 genotype distance 或 lineage avoidance 直接写成 mate priority。若未来审查 partner choice / compatibility，必须先定义**主体可观察的 phenotype/signal、decision owner、机会/能量成本、遗传或learning路径与失败语义**；hidden genotype/lineage/fitness/outcome 只能作 observer diagnostics。active search、扩大 locality、dispersal/mixing、mutation/development 与 partner preference 属不同机制/成本域，不能互相代换。production pairing 只有在独立 source-first mechanism admission 后才能改变；Selection/V7仍HOLD。

### 10.10 local mate choice 不能创造不存在的 physical branch contrast

两亲遗传中的 partner choice 与 branch mixing 是两个不同层次。若 current physical reproduction neighborhood 本身没有 materially different heritable branch，那么再强的 local selector 也只能在同质 patch 内选择；此时不能把 hidden genotype distance、lineage、ancestry、fitness 或 observer outcome写成 mate priority来“制造”contrast。

长期边界是：

- **choice 只作用于可达候选**：主体选择不能替代 physical access；
- **stable entity target 是通用地址，不是 mate oracle**：若未来开放 mutual targeted reproduction，应复用 Subject Graph 的一般 entity-addressed Action transport，并要求双方普通 reproduction intent/eligibility 与当前 physical locality，而不是新增第二 cognition network；
- **扩大 mating radius 不等于 search**：没有 discovery、movement、time/energy debit、target expiry/failure 的 radius expansion 属于免费 long-range genetic transport；
- **active search 与 dispersal/mixing 分开**：active search 是主体行为 owner，要求可观察 cue、地址保持、movement trajectory、成本和失败语义；dispersal/mixing 是改变 spatial autocorrelation 的生命周期/生态 owner；两者不得互相代换；
- **mixing 必须 role-neutral**：offspring placement、adult movement 或其它 future mixing mechanism 不得按 lineage/genotype/fitness 定向把“不同 branch”搬到一起；如果可遗传/可学习，其控制参数也必须由普通遗传/Subject Graph 路径获得，而不是实验标签；
- **物理代价必须显式**：任何跨空间 access 都必须通过 movement、placement、time、energy 或其它明确 physical owner 支付，不能用 global/passive donor 或 teleport 隐去成本。

因此在 local contrast supply 不足时，合法顺序是先独立审查 role-neutral physical mixing/dispersal 的 owner、成本、evolvability 与跨生态副作用，再决定是否需要 subject-directed mate search / mutual target。不得从 null fitness result直接调整 radius、density、world geometry、birth jitter或mutation。Selection/V7仍需独立证据。

### 10.11 spatial mixing owner 与 contrast-bearing event alignment 必须分开

first joint landmark 的 local heritable contrast 很低，并不自动等价于 world 缺少 spatial mixing owner。若 ordinary paid movement 已能让不同 standing branches进入同一 local neighborhood，并且不同 branch也能在同一 tick达到 ordinary reproduction candidacy，那么新的 dispersal/jitter/radius机制不能以“transport owner缺失”为理由加入。

必须区分四层：

1. **lifecycle physical transport**：实体是否通过普通 movement / birth placement真实改变空间关系；
2. **local reproductive co-opportunity**：不同 heritable branches 是否在同一时间、同一物理邻域并同时成为 ordinary reproduction candidates；
3. **joint event realization**：role-neutral matching + capacity/event ordering 是否把其中某些 co-opportunity变成 joint birth；
4. **scientific exposure / estimand**：实验如何在不读取 hidden genotype/lineage/fitness来选择 treatment 的前提下，测到 recombination真正依赖的 heritable contrast。

前三级任何一级已有非零自然供给，都不能被后一级的 conditioned null 结果抹掉。尤其不能因为 first arbitrary joint event通常低contrast，就增加 fixed newborn jitter、generic random-walk Action、免费扩大 mating radius或用 genetic distance挑 mate。

如果 two-parent mechanism 的信息效应只在 parent heritable state不同时才可能表达，**contrast 可以作为 observer mediator / descriptive stratum，但不能未经独立准入就成为 production selector、seed/source chooser或 treatment eligibility。** scientific design可以考虑 outcome-independent whole-mechanism ITT，再把 event-level contrast作为中介解释；不得把“more contrast”本身定义为 fitness/value。Selection/V7仍需 ordinary ecological consequence证据。

### 10.12 full transaction effect 与 hereditary-composition effect 必须有不同 intervention owner

production-arbitrary first joint event 可以作为合法 causal anchor，只要 exposure 在 treatment 前由 production role-neutral planner 决定，且 hidden genotype/structure/lineage/fitness/outcome不进入 event/source选择。但这种 `independent vs full-joint` 对比只拥有 **完整 transaction effect**：event grouping、capacity success、两位 acting-parent settlement、carrier、BODY recombination、SubjectVM structural recombination及其后续 lifecycle 都共同属于 treatment，不能把结果直接重命名为某一 hereditary content owner 的效应。

若要隔离 SubjectVM two-parent structural composition，合法方向是 study-local **post-birth / pre-next-activation structural neutralization**，而不是删掉 genetic-parentage sidecar或等待 hidden-contrast pair。production joint transaction、acting participation、parentage/ancestry、BODY heredity、physical child与debit必须先完整结算；cut只允许改变 `SubjectVMStorage.structural_array_names()`，replacement source必须由 treatment-independent / role-neutral owner确定，并验证 entity/nonstructural SubjectVM state不变。该类 cut 在进入 fresh science前必须单独 mechanical preflight；mechanical pass也不自动授权 panel。

科学 estimator 还必须区分 **all-predeclared-source treatment-policy effect** 与 **naturally exposed conditional effect**。没有 prospective exposure 的 source可以按预注册 dynamic-regime contract贡献 zero treatment delta，但不能 replacement、extension或 run-until-contrast；pre-treatment contrast最多是observer effect-modifier sidecar，post-branch contrast是mediator，二者都不得成为 primary execution censor。Selection/V7仍需后续独立 ordinary ecological consequence 证据。

### 10.13 J-SH0 mechanical preflight 将 structural composition 变成可控 intervention

Historical/nonfresh mechanical preflight 已证明：在 production joint transaction 完整 birth commit 后，study-local runner可以仅凭 `JointReproductionParticipationPlan.birth_request_indices` 与 production `compatibility_carrier_entity_ids` 定位 joint newborn，并在 newborn 下一次 SubjectVM activation 前把 `SubjectVMStorage.structural_array_names()` 恢复到 carrier 的 pre-birth snapshot。duplicate production J replay在6826个checkpoint-authoritative semantic leaves上exact；BODY genotype、parentage/ancestry、physical allocation、acting-parent settlement与所有nonstructural SubjectVM state均不属于cut。sparse mixed batch也能只切joint newborn、不碰singleton；cut state full-checkpoint roundtrip exact。

因此 **SubjectVM two-parent structural composition 已有一个 mechanically clean、study-local、无需 shared-runtime seam 的 causal control**。这只准入下一独立 preregistration 设计，不构成科学效应。future `I/J/J-SH0` estimator可以把完整joint effect拆成 `D_full=J-I`、`D_SG=J-J_SH0` 与 `D_remaining=J_SH0-I`；但所有预注册source仍必须进入primary，no-exposure source按冻结dynamic-regime contract贡献0，hidden BODY/SubjectVM contrast仍只能observer-only。任何 BODY-specific cut、mate selector、ecology rescue或Selection/V7仍需独立准入。

### 10.14 global standing diversity 与 locally accessible reproductive contrast 不是同一供给

全局存在多个 heritable structural class，不能自动推出 two-parent reproduction 能在局部获得不同 class；反过来，first joint event 的 structural contrast 很低也不能自动推出 mutation/development 缺少 global diversity generation。长期诊断必须把至少五层分开：

1. **global standing structural diversity**：world 中是否同时存在多个直接可遗传 structural class；
2. **local physical access**：不同 class 是否实际进入 production pairing 所允许的物理邻域；
3. **ordinary reproduction candidacy**：物理可达的不同 class 是否同时通过普通 fertility/resource/action eligibility；
4. **role-neutral joint realization**：candidate-level contrast 是否在 capacity/order/hash-greedy matching 后真正成为 joint event；
5. **hereditary consequence**：已实现的不同-class event 是否在后续 lifecycle/fitness endpoint 上产生可测影响。

若第一层丰富而第二层贫乏，优先审查 spatial autocorrelation、birth placement、paid movement 的尺度/时序和 lifecycle mixing owner，而不是提高 mutation 或把 hidden genotype/lineage写进 mate selector。若第二层已有异类 access 而第三/四层消失，再审 reproduction timing/candidacy/matching；只有在 contrast 真正进入 treatment 后仍无 consequence，才有资格把问题下推到 recombination semantics 或 downstream propagation。任何 observer structural class 都不能未经独立 mechanism admission 变成 production selector。

### 10.15 clonal birth regeneration 与 locomotion decorrelation 必须比较时间尺度

即使 ordinary paid movement 已持续发生，也不能仅凭“存在 locomotion owner”推断 heritable branches 在 reproduction 前已经充分混合。若普通 birth 对 heritable structure 是精确/近精确复制，并且 newborn placement 与 physical parent 强局部相关，那么每次 reproduction 都可能重新注入 spatial autocorrelation；此时真正相关的是 **local clone regeneration timescale 与 role-neutral spatial decorrelation timescale 的相对关系**。

长期诊断至少要区分：

- founder / standing variation 初始是否已经 spatially assorted；
- descendant birth 是否把同一 heritable class 重新放回 parent neighborhood；
- ordinary locomotion 是否真实付费并改变位置，而不只是存在 Action 名称；
- parent–child / same-class neighborhood 随 age 的 decorrelation 速度；
- ordinary reproduction eligibility / opportunity 是否能在 decorrelation 完成前重新出现。

如果 reproduction-before-dispersal 成立，不能把问题简化为“move rate不够”后直接调速度，也不能结果后固定增大 newborn jitter、pairing radius、density 或 mutation。新的 mixing owner若有必要，必须 role-neutral、physical-costed，并且其强度/方向若可演化应由普通遗传/Subject Graph 路径获得；hidden structural class、lineage、genotype distance、fitness 或 assessor outcome不得控制 dispersal。offspring dispersal、adult locomotion capability envelope 与 subject-directed mate search 仍是不同 owner：前两者属于 lifecycle/embodiment mixing，后者属于 cognition/action search，必须分开 admission。

### 10.16 natal dispersal 若进入遗传必须是独立、付费、可演化的 life-history owner

当 evidence 指向 reproduction-before-dispersal 时，不能把 historical newborn placement noise直接调大，也不能把 adult locomotion envelope当作 heredity-specific rescue。若未来引入 natal dispersal，长期架构要求它拥有独立的 lifecycle 语义：**default-off、role-neutral、physical-costed、evolvable，并与 adult behavior owner分开。**

首选遗传表示应遵守项目现有 append-only extension 原则：disabled时 genome shape与所有既有 offsets exact；enabled时在现有 genome 尾部增加独立 life-history locus，而不是复用已经承载 movement/resource/reproduction/sensing语义的 morphology locus。two-parent birth必须让该 locus经过同一 generic caller-order-neutral fixed-locus recombination，不能由 compatibility carrier、lineage或hidden structural class决定。

dispersal direction只能来自 child-local / event-local stateless physical randomness或未来另行准入的可观察主体控制，不得朝“不同 branch”定向。distance若可遗传，必须有随 displacement 增长的明确 energy/material/time代价；cross-class contact本身不是 reward。birth-time mutation与placement的先后关系也属于语义合同，必须在mechanical preflight中显式冻结，不允许因实现方便形成隐含一代lag或RNG漂移。

该 owner 即使机械准入，也只代表一般 dispersal capability；当前 shared-runtime 已完成 default-off engineering 与 impact-required FULL，但这仍只证明 capability 可以安全存在。它是否值得 scientific activation、是否改善或损害 survival/resource/social/heredity，必须由独立 source-first activation review + preregistered ecology evidence决定。active mate search、maturity、adult locomotion envelope仍是不同 owner，不能并入 natal dispersal。

### 10.17 natal dispersal mechanical qualification boundary

当前 mechanical preflight 已冻结长期实现边界：disabled 必须保持现有 genome width、parent-local placement 与 RNG identity exact；enabled 只在完整 genome tail 追加一个普通 scalar life-history locus。founder 初始化与 birth mutation 继续复用既有 generic scalar owner，两亲继承继续复用 caller-order-neutral fixed-locus recombination。

natal placement 读取 transmitted/recombined **pre-mutation** allele：保留历史 parent-local compatibility jitter，在 offspring endowment 已知后、same-birth mutation 前叠加 child-ID-local isotropic displacement，并从 newborn endowment 按 realized physical distance结算成本。same-birth mutation 不 retroactively 改写已发生的 natal placement，只影响该个体以后向下一代传递/表达的遗传状态。

这一机械资格已经完成独立 default-off engineering：enabled checkpoint/parallel/config/version compatibility 与 impact-required FULL 均已验证，canonical/default仍 disabled。工程实现使用 transmitted/recombined pre-mutation allele、child-local stateless direction与 newborn-energy cost；但任何 scientific max-distance/cost仍未冻结。engineering pass 不等于 production scientific activation，更不等于 survival/resource/social/heredity benefit 或 Selection/V7 qualification。

## 11. 当前治理状态

- Genome / developmental ownership：整体长期架构仍为 **ARCHITECTURE HYPOTHESIS / PARTIALLY IMPLEMENTED**；same-config fixed-locus two-parent recombination、sparse mixed-parent Birth ABI、即时 parentage/bounded ancestry、default-off one-slot/two-acting-parent joint transaction 与 default-off inherited energy-costed isotropic natal-dispersal owner均已完成 shared-runtime substrate/FULL。但 independent fixed-locus origin 只保留为 bridge/control；继续扩 heredity 前优先设计 role-neutral chromosome/linkage 与 birth-time ownership development，避免高阶 gene combination 债务继续累积。
- birth-time ownership：提升为当前 architecture priority，但仍是 **DESIGN PRIORITY / NOT IMPLEMENTED**；要求一次性 compile、lifetime immutable、parallel/probe/checkpoint 绑定，并避免固定 K 变成逻辑 owner 词表；
- fully dynamic lifetime ownership：在 graph alignment 中保留长期设计，因 runtime recompilation、delayed-credit、state migration、并行与检测成本，**当前 PARK / 不实现**；
- Selection 的近期 scientific next action 只由 active machine state 与 fresh evidence 决定；本架构文件不能替代实验准入、结果或下一实验决策。
