# Subject Graph / Heritable Ownership Architecture Alignment

> 状态：**长期架构 authority / 当前重点设计 / 不构成实现准入**
> 语言权威：zh-CN
> 关联 Genome owner：`SUBJECT_GENOME_DEVELOPMENT_AUTHORITY.md`

## 0. 这份文件解决什么问题

当前 SubjectVM 已经是一张统一、固定容量、实体本地的 node/edge graph。节点/边结构可遗传，lifetime learned delta 不遗传；generic topology、feedback ingress、modulation、eligibility 又分别有自己的结构字段与演化 owner。

近期 Selection 证据链进一步暴露了一个架构问题：

- ordinary lifetime Learning 可以成立；
- capability-qualified exact-heredity reproductive leverage 也可以成立；
- all-pair prospective integrated panel仍显示 **Learning-active structure 与 Selection-active structure 不稳定共位**；
- local-activity credit 会产生大量 persistent writes，但其中很多不改变 canonical policy intent。

这些历史证据不是“某个 Selection negative 自动证明 owner 必须实现”的充分条件；但 owner 现在也不能继续只被当作 negative repair mechanism。随着 two-parent fixed-locus heredity 深化，**genotype 如何重复生成 organized phenotype** 已成为独立 architecture debt，因此 Genome × birth-compiled Ownership 可以在不等待另一个局部 negative 的前提下进入 source-first architecture priority。这里说明长期架构不应继续默认：

> “多个相互独立的结构字段随机拼起来，最终自然会形成稳定的执行/写入责任共同体。”

因此这里记录一个更一般的候选自由度：**heritable ownership organization**。

核心原则不是预定义模块，而是：

> **让演化决定哪些稳定 node/edge genes 在一个实体中形成责任共同体；owner assignment 是遗传发育产生的图表型，而 owner 的语义不是设计者提供的答案。**

---

## 0.1 Unassisted baseline non-regression authority

本架构线长期区分 **自然/无辅助 baseline** 与 **搜索辅助/因果夹具**。这不是实验命名差异，而是 scientific external-validity authority：

### U0：unassisted architecture baseline

若实验要把观察解释为一般 Subject Graph 的形成/表示/遗传瓶颈，baseline 必须满足：

- 从真实 `SubjectVMRuntime.initialize()` empty graph开始；
- graph morphology 只由 generic node/edge expression、operator/phase/input/trace/output/modulation、edge routing/parameter 等既有结构 owner 形成；
- `NGLK OFF`；
- 不调用 fixed/random founder scaffold，不做 standing high-rate bootstrap 后 structural copy；
- 不做 inherited strategy neutralization 或其它 genotype surgery 来替 SubjectVM 清场；
- task/joint classifier 不进入 fitness、parent choice、mutation target 或 founder selection；
- fixed semantic intermediate ABI 可以作为待审边界继续存在，但其存在必须显式计入 representation debt，不能把它当作“网络已经自己形成该语义”。

已有 U0 mechanical evidence 证明 generic owner 可以从 empty graph 形成 node/edge/input/trace/Action-output structure；因此 fixed scaffold 不拥有“graph genesis prerequisite”地位。具体历史 ABI 与 evidence identity 只由 registry/result owner 保存。

### A1：assisted search/source-health control

以下机制可以继续用于机械 reachability、source-health、因果隔离或搜索几何对照，但必须标为 assisted：

- fixed 8-node/8-edge recurrent carrier；
- `0.75 × 3 generations` standing bootstrap；
- NGLK ON；
- schema-factorized input-address prior；
- matched donor→mate structural copy；
- inherited strategy neutralization；
- 任何为某个 diagnostic conjunction 预先保证 host/readout/port supply 的 fixture。

A1 结果本身可以完全有效，但 claim 只能是 **conditional on assisted substrate**。

### Non-regression rule

一旦 U0 对某个更上游能力已经机械资格化，后续 A1/Causal-fixture 上的 negative **不得静默覆盖 U0 authority**。A1 发现只有在满足至少一项时，才可升级为一般架构 root cause：

1. 同一 failure 在 U0 上独立复现；或
2. source-first 证明该 failure 对 assistance choice 不变；或
3. 明确把 claim 写成 assisted-substrate conditional，并把下一一般架构动作重新落回 U0。

因此，固定 carrier上的 sign/coexpression、joint supply、address motif 等都不能单独授权 sign forcing、semantic binder、更多固定 port、提高 mutation rate/代数或把 NGLK 升为自然默认。

该 non-regression rule 是长期 authority；iteration 文档不能通过“production profile”“role-free scaffold”“mechanically qualified”之类措辞隐式降级它。

---

## 1. Stable graph identity 与 owner interpretation 必须分离

### 1.1 Stable identity 是第一身份层

node / edge 的稳定结构身份负责：

- graph connectivity；
- persistent node state / edge state 的语义归属；
- checkpoint / clone / replay；
- causal ancestry / probe；
- inherited structural correspondence。

owner assignment 不能替代 stable node/edge identity。

### 1.2 owner 是第二解释层

owner 表示某组稳定结构在当前 phenotype 中共享的**执行/读取/写入责任关系**。它不是物理数组位置，也不是节点本身的永久身份。

```text
stable node / edge identity
        ↓
heritable developmental ownership rule
        ↓
compiled owner handle / access plan
```

因此：

```text
stable gene identity != owner slot != runtime execution index
```

owner label 本身是 exchangeable 的；`owner 0` 没有比 `owner 3` 更高的语义地位。

---

## 2. 明确禁止语义化 owner

第一原则：不得新增如下 ABI：

```text
LearningOwner
MemoryOwner
SelectionOwner
ReproductionOwner
PlannerOwner
GoodOwner
SharedExpertOwner
PrivateExpertOwner
```

owner 不能读取 experiment claim，也不能由 benchmark role 命名。

长期可以有多个**责任平面**：

- execute exposure；
- read exposure；
- plasticity write exposure；
- future resource allocation exposure。

但这些是通用 access semantics，不是认知功能标签。是否最后涌现类似 shared/private、state-heavy/compute-heavy、feedback-specialized 等结构，应由遗传和自然 consequence 决定。

---

## 3. 近期优先设计：birth-compiled、lifetime-immutable owner

### 3.1 所谓“动态”只发生在跨代

当前优先方向定义为：

```text
generation g phenotype
    ↓ reproduction
inherit + mutation / recombination
    ↓
generation g+1 genotype
    ↓ birth-time development / owner compilation
immutable lifetime owner map
    ↓
all entity-lifetime ticks
    ↓ death
```

也就是说，同一个实体出生后：

```text
node_owner_map(t_birth) == node_owner_map(t) == node_owner_map(t_death)
edge_owner_map(t_birth) == edge_owner_map(t) == edge_owner_map(t_death)
```

现阶段**不允许实体生命周期内 owner refresh**。这是当前实施优先级而不只是保守 baseline：chromosome/genome 已承担跨代组织，birth compiler 可以一次性完成昂贵 assignment/worklist 编排；当前没有必要同时支付 fully dynamic owner 的 runtime recompilation、delayed-credit responsibility snapshot、owner-bound state migration 与 probe identity 成本。

### 3.2 为什么先选 lifetime immutable

#### Probe / causal attribution

所有 lifetime observer 都可以绑定：

```text
stable entity/subject id
stable node/edge id
birth-compiled owner manifest
```

first persistent write、same-owner B2→B4、sampled-policy causal ancestry、clone、checkpoint 不需要解释 owner drift。

#### Delayed credit

ordinary feedback 到达时 owner map 与 Action/eligibility 形成时相同，不需要额外 responsibility snapshot migration。

#### 并行执行

latent assignment / graph organization 可以在出生时做一次 preprocessing，后续热路径只读 compact metadata。

#### Persistent state

node state、learned delta、eligibility 继续绑定 node/edge stable identity；第一版完全不需要 owner-level recurrent state split/merge。

---

## 4. Ownership genotype 到 graph phenotype

### 4.1 第一实现应当简单

若未来机制独立准入，第一版必须低成本、确定性、birth-only，但不应把组织空间先验压成 `q_i → K prototypes → argmax` 的固定小词表。优先比较：

```text
NodeGene / EdgeGene stable relation
+ role-neutral chromosome/linkage relation
+ factorized / relational organization parameters
        ↓ deterministic birth development
logical responsibility domains
        ↓ bounded compilation
opaque owner_handle / masks / worklists
```

这里的 `owner_handle` 是编译产物，不是 genotype category。一个 bounded K 可以存在于 runtime resource plane，但 genotype 的组织表达能力不能由 K 个 label 的分类宽度定义。

禁止第一版直接使用：

- lifetime activity cluster；
- fitness-conditioned partition；
- reproduction result；
- assessor labels；
- correct Action；
- hidden benchmark role；
- historical experiment-specific “哪些结构成功”名单。

### 4.2 K_max 与 K_effective

`K_max` 可以固定为物理/执行上界；它不定义 genotype 的逻辑宽度。`K_effective` / runtime handles 由 birth development 的实际 domains 决定，必要时 compiler 可以在 bounded resource 下 fail closed 或记录 compilation load，而不能通过 designer semantic slots 强行压平组织。

自然演化可以得到：

- K=1 的无分工系统；
- 多 owner 系统；
- 空 owner；
- owner duplication / retirement；
- 近似 shared/private 或其它不预定义组织。

owner slot permutation 不应改变 phenotype语义；compiler / checkpoint 必须做 permutation-safe identity 处理。

---

## 5. 并行计算：owner 动态语义不得变成动态内存布局

这是未来实现的硬约束。

### 5.1 保留当前 SoA 物理布局

SubjectVM 继续以固定容量数组作为 host/runtime semantic storage：

```text
[entity, node]
[entity, edge]
[entity, node, state_dim]
```

不得因为 owner 不同而在出生后把 stable node/edge 状态搬到 owner-specific Python objects。

### 5.2 Birth-time 编排预处理

出生时可以生成 `CompiledOwnershipManifest / OwnerExecutionPlan`：

```text
node_owner_handle[entity,node]
edge_owner_handle[entity,edge]
active_owner_mask[entity,Kmax]

optional:
node_indices_by_execution_bucket
edge_indices_by_execution_bucket
owner_segment_offsets
execute_mask / read_mask / write_mask
plan_schema / compiler_version
```

latent keys/prototypes可以保留在 genotype/analysis plane；**hot path不必每tick重新算 latent affinity**。

### 5.3 morphology / operator bucket 优先，owner 不制造 kernel 碎片

GPU / vectorized backend 的 primary bucket 应仍由真实 execution morphology 决定，例如：

- operator；
- activation phase；
- delay；
- tensor shape / backend shape。

owner 只是 bucket 内的 handle/mask，不应变成：

```text
kernel_for_owner_0
kernel_for_owner_1
...
```

否则演化出来的 owner 数会直接变成 kernel fragmentation。

### 5.4 第一 backend：dense masked semantics

最早实现不必承诺 owner 能省算力。先保证：

```text
current dense graph execution
+ owner execute/read/write masks
```

与 default-off / single-owner reference 有 exact parity。

### 5.5 后续 backend：compiled sparse worklist

如果 owner organization 后来真的产生低 occupancy，可增加纯 backend optimization：

```text
stable semantic arrays
   ↓ compiled index list / segment offsets
vectorized gather → kernel → scatter
```

`dense masked` 与 `compiled sparse` 必须语义等价；backend crossover 是机械性能问题，不是 evolution fitness shortcut。

### 5.6 birth/death 的局部编译

birth 只编译新 child row；death 只释放对应 row；不应为一个 newborn 重编整个 population。实体 compaction 时 stable owner manifest必须与 stable node/edge identity一起搬移或由 stable identity重新解释，禁止 positional fallback。

---

## 6. Probe / analysis contract

birth-compiled immutable owner 的另一个主要目的，是让科研分析保持可解释。

未来若实现，每个实体必须能导出 observer-only：

```text
CompiledOwnershipManifest
  entity_id / subject_id
  genotype identity/hash
  compiler schema/version
  effective K
  owner slot lineage ids / prototypes hash
  node stable id -> owner handle
  edge stable id -> owner handle
  execute/read/write plane hashes
```

这个 manifest：

- 不回流给 policy/world；
- 可参与 clone/checkpoint identity；
- 可用于 exact branch / causal probe；
- 不包含“哪个 owner 更好”或实验解释标签。

分析时可以说：

> “stable node 17 在该实体出生时被编译到 owner lineage X。”

不应说：

> “owner 2 就是 Learning module。”

---

## 7. Lifetime Learning 与 ownership 的第一边界

第一版不增加 `owner_memory[k]`、`owner_recurrent_state[k]` 或 owner-level learned parameter pool。

继续保持：

```text
persistent neural state -> stable node/edge
learned delta            -> stable node/edge
eligibility              -> stable node/edge / causal event
owner                     -> access/responsibility interpretation
```

如果 owner write plane 未来被开放，它只能决定**哪些稳定参数当前属于可写责任集合**；写入结果仍落在稳定 node/edge learned arrays。

这样即使子代 owner partition改变，亲代 acquired learned delta仍不会借 owner container偷渡进遗传。

---

## 8. 与当前 Selection / credit 证据的关系

近期 co-localization / sampled-policy diagnostics 只提供设计动机，不构成 owner mechanism admission。

当前已经知道：

- all-pair integrated panel有 primary exact-heredity leverage；
- local-activity persistent write也大量存在；
- 两者没有稳定共位；
- sampled-policy causal eligibility 是已有、更靠近实际 sampled Action 的 failure-discrimination owner。

历史 sampled-policy/current-owner diagnostics 继续作为 evidence，但不再拥有“做完这些诊断后才允许讨论 ownership”的前置地位。Genome chromosome/linkage 与 birth-compiled Ownership 的最小 shared substrate现已 default-off实现并通过 shared-runtime FULL；其工程验收没有使用某个 Selection panel PASS作为目标。

**Heritable ownership 的长期价值假设**仍未因此得到科学证明：当前实现只确认演化拥有比“独立随机字段 + independent fixed-locus recombination”更一般的 role-neutral组织自由度，并可在出生时重建 lifetime-immutable owner plan。execute/read/write responsibility的行为语义、owner-level learning以及 fitness/Selection价值仍要独立准入和实验，不能从 substrate工程通过反推。

`CORRELATED-PLASTICITY-MOTIF-MUTATION` 因而可以被视为更窄的子假设/可能 phenotype：若 latent ownership以后成立，相关 motif 可能自然从 organization evolution 中产生，而不必由设计者硬编码一组字段必须一起突变。

---

# Part II — Fully Dynamic Lifetime Ownership（长期完整设计，当前不实现）

## 9. 为什么仍然要记录 fully dynamic 方案

当前选择 birth-only immutable owner 是明确的实施优先级，不应让文档把更一般的动态 ownership可能性遗忘。Fully dynamic 只有在 birth-compiled organization 已实现且出现其无法解释的 lifetime reorganization blocker 后才重新打开。未来如果证据表明：

- 同一实体长期发育需要重新组织 responsibility；
- world phase / learned internal regime 使固定 birth partition成为明确 blocker；
- owner organization 本身需要 lifetime adaptation；

则可以重新打开 fully dynamic owner。

**但本节只定义未来 contract，不是当前 mechanism admission。**

---

## 10. Fully dynamic 也必须 stable identity first

即使 owner 在 lifetime 中刷新：

```text
stable node/edge identity     NEVER changes merely because owner changes
owner interpretation          may refresh
runtime execution plan        may be recompiled
```

不得通过 owner refresh隐式重编号 semantic node/edge。

建议未来保留：

```text
OwnerExecutionPlan generation = g
node_owner_handle_g
edge_owner_handle_g
compiled masks/worklists_g
```

refresh 成功后发布 `generation=g+1`。热路径只消费一个完整、原子发布的 generation，不读半更新 plan。

---

## 11. Fully dynamic 的两个时间尺度

即使以后开放，也不建议“每个神经原语任意重新聚类”。应该至少区分：

### membership / responsibility refresh（慢）

改变 node/edge → owner mapping；需要 transaction / compiler / safety check。

### owner activation / exposure（快）

在固定 membership generation内，可以每tick改变哪个owner active、gate强度或执行暴露；这可用 `[batch,K]` dense mask实现，不需要搬图。

因此：

```text
owner membership dynamic != physical topology migration
owner activation dynamic  != owner membership refresh
```

---

## 12. Fully dynamic 并行编排

未来 owner resolver 可以用 batched tensor：

```text
node keys      [B,N,D]
owner keys     [B,K,D]
score          [B,N,K]
argmax/top-k   [B,N]
```

但 score 结果不能直接在 Python hot path中逐节点执行。refresh boundary 应编译：

1. owner handles；
2. changed mask；
3. affected rows；
4. morphology buckets中的 new masks / segment plans；
5. plan generation hash；
6. atomic publish。

只重编 affected entity rows；不要因少量owner变化重建全population topology。

---

## 13. Delayed credit 的硬约束：responsibility snapshot 必须冻结

fully dynamic 模式最危险的错误是：

```text
t0 Action由owner A责任结构产生
↓
t1 owner refresh，相关参数改归owner B
↓
t2 world consequence到达
↓
错误：用当前owner B解释t0 credit
```

这会把 owner refresh 变成 post-hoc credit selector。

未来 contract 必须是：

```text
Action / eligibility / causal event formation
        ↓
freeze responsibility snapshot
  - stable entity/subject id
  - stable node/edge ids or support mask
  - owner-plan generation
  - owner responsibility handles
        ↓
world feedback later
        ↓
apply against frozen event-time responsibility
```

所以 fully dynamic owner 不能替代已有 sampled-policy/canonical causal ancestry identity；它只能成为被 causal event引用的一个版本化责任解释层。

---

## 14. Transient / persistent state 的 transaction boundary

未来 refresh 必须区分至少三类 payload：

### stable-identity-bound

只保存 stable node/edge/entity/event identity。可在新 owner plan 下 late-bind重新解释。

### owner-bound transient

已经把 owner handle写进payload。refresh时必须：

- block；或
- 有显式转换；或
- 明确 discard并记账。

禁止 silent reinterpretation。

### owner-level persistent state

如果未来真的引入 `owner_memory / owner_recurrent_state / owner_optimizer_state`，owner split/merge就会变成真正的 state migration 问题。它必须另立独立 transaction mechanism；**不能作为 fully dynamic owner第一实现的附带功能。**

当前 birth-only design 正是为了暂时避免这个高风险层。

---

## 15. Fully dynamic refresh 的安全 transaction

长期候选流程：

```text
observe endogenous pre-refresh state
  ↓
propose owner mapping
  ↓
validate stable-id / live-payload obligations
  ↓
compile candidate OwnerExecutionPlan
  ↓
verify candidate plan internal consistency
  ↓
atomic publish generation+1
  ↓
old generation retained until no frozen causal/transient reference needs it
```

refresh policy本身不得读取：

- assessor结果；
- fitness label；
- correct Action；
- hidden task role；
- reproduction success as an explicit oracle selector。

若以后让 lifetime neural state驱动 refresh，必须先证明它是内生、通用的organization signal，而不是 task failure oracle。

---

## 16. Fully dynamic checkpoint / clone / replay

若将来开放，checkpoint 至少要明确：

- stable genotype；
- stable graph phenotype identity；
- current owner-plan generation；
- current compiled owner manifest或其可确定性重建输入；
- still-live frozen causal responsibility snapshots；
- pending owner-bound payload obligations。

restore必须验证：

```text
stable ids exact
plan generation exact / deterministically recompilable
no missing owner lineage
no positional fallback
```

clone parity也必须覆盖 owner plan与pending responsibility，而不是只比graph arrays。

---

## 17. Fully dynamic 的启用门

在任何代码实现前，至少需要独立证据回答：

1. birth-compiled immutable owner 是否已经不足；
2. lifetime owner refresh 的 unexplained observation 是什么；
3. existing topology/plasticity/causal-credit owners为什么不足；
4. refresh signal为何不是 task oracle；
5. owner-bound transient/state如何处理；
6. parallel compile成本是否可接受；
7. probe/causal identity是否仍可精确复验。

没有这些证据，fully dynamic owner保持：

**LONG-TERM DESIGN / NOT ADMITTED / NOT IMPLEMENTED。**

---

## 18. 与 HeteroSpikingStateNet 的关系

HSSN 是独立项目，只提供工程设计启发，不作为本项目science evidence。可借原则：

- persistent stable identity 与 runtime dense handle 分离；
- role / execution exposure 与 morphology 分离；
- ownership metadata变化不应自动搬参数/topology；
- stable-id transient可late-bind，owner-bound payload需fail-closed/transaction；
- static semantics可编译成device-resident dense tables / selected worklists。

明确不迁移：

- FunctionalDomain 作为固定owner语义；
- shared/routed expert label；
- fixed K；
- HSSN当前任务定义/训练目标；
- HSSN实验状态和证据结论。

SubjectEvolution 若形成类似的组织形态，应由本项目自己的遗传和 ordinary lifecycle consequence筛选出来。

---

## 19. 当前实现/研究优先级

### 已实现事实

- fixed-capacity SubjectVM node/edge graph；
- stable entity/subject owner identity；
- structural inheritance + newborn dynamic/learned reset；
- generic topology / feedback ingress / eligibility等独立结构owner；
- current runtime已有 default-off `GenomeOrganization` relation genotype与 birth-compiled lifetime-immutable owner scheduling plan；没有 fixed-K latent owner prototype、owner behavioral permission/state/learning或 lifetime owner refresh。

### 当前科学动作边界

chromosome/linkage × birth-compiled ownership 的 shared substrate工程层已关闭；当前不继续用 owner行为语义扩张这个单元，也不恢复 fully dynamic lifetime owner。下一架构依赖回到 unified structured Knowledge，之后再依据真实 observation决定是否需要 owner execute/read/write permission或更强 organization expression。暂停的 representation shared migration继续由 active machine state决定何时复审。

### 首个 shared substrate 已实现边界

当前已具备：

1. default-off relation genotype + deterministic birth compiler；
2. lifetime-immutable owner scheduling manifest/worklist，且 derived state不成为第二 checkpoint authority；
3. disabled/no-linkage exact historical parity；
4. role-neutral owner-bucket scheduling metadata，同时保持 canonical float execution order；
5. checkpoint/restore/clone/death/compaction identity；
6. single/two-parent heredity与 generic CHLK/ORGN mutation lifecycle。

仍未授权：owner-specific execute/read/write permission、owner persistent memory/value/optimizer state、lifetime membership refresh，或以 Selection PASS反向定义组织。

---

## 20. 一句话边界

> **当前：chromosome/linkage 与 organization genotype 已能以 default-off shared substrate在出生时编译为实体一生不变的 owner scheduling plan；K/handle只属于执行资源面，物理 node/edge identity保持稳定。下一步先回到 unified Knowledge；owner行为语义与 fully dynamic refresh继续分离，后者只有在 birth-compiled organization出现明确不足时才重新审查。**
