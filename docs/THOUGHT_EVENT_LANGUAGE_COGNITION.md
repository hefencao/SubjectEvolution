# ThoughtEvent、思维链与语言认知研究合同

定位：**ThoughtEvent、思维链、communication 与语言认知的长期研究合同；当前状态和冻结结果分别由 PROJECT_STATUS / docs/results 拥有。**
适用边界：统一 Subject Graph 后续 `[EVOLVE-SUBJECT]` 能力、通信/语言实验与观察者侧跨世界分析。

本文档将思维链、较长期记忆、主体间信号与语言研究放在同一设计边界内。当前统一能力实验以 **Subject Graph 本身**为被验证对象：adapter 只做通用转导，observer/select 可以验证下游链但不得把正在被验证的归因答案回流给主体；现有 `feedback → graph → lifetime learned delta → future graph/action` 闭环不再另建学习模块，default-off 的 bounded Shared Recall 寻址/读取/查询组件与 R1/R2 有序操作、实体关系引用组件构成当前能力底座，`mean(expressed graph state)` modulation 暂保留为固定 baseline。完整重对齐、既有实验降级和催化内生价值合同见 `docs/alignment/SUBJECT_GRAPH_UNIFIED_CAPABILITY_ALIGNMENT.md`。本文档不声明语言、对象词、组合语法或跨世界认知同态，也不授权固定 reward、confidence、词典或人工语义标签塑形主体。

## 1. 总体立场

项目采用以下统一关系：

```text
分布式 node_state
    负责当前连续计算

统一 ThoughtEvent arena
    保存可重新寻址的内部思考事件

Subject Graph
    决定旧 ThoughtEvent 与新 observation 如何共同参与后续处理

communication interface
    将内部图状态投影为可传播 SignalEvent，并将接收信号路由回统一图
```

思维链不是单独动作，也不是固定长度的显式文本链。语言不是与认知平行的独立网络，也不是外部词典。两者都必须建立在统一 Subject Graph、稳定 subject identity、物理信息通道和可审计成本上。

## 2. 思维链与较长期记忆的统一表示

### 2.1 一种 ThoughtEvent，而不是两种 token

极短暂思维链与较长期记忆必须使用同一种 ThoughtEvent vector、event identity 和 lineage 合同。不得建立：

```text
short_thought_token
→ 固定转译器
→ memory_thought_token
```

允许的差异只包括：

- age 与 remaining retention；
- 最近访问时间与可达索引；
- arena 容量竞争；
- 写入、保留和读取成本；
- 工程上的近期索引与稀疏远期索引。

工程缓存层级不能升级为认知类型边界。近期 token 与较旧 token 必须保持相同 comparator、readout format 和 graph ingress。

### 2.2 `node_state` 与 ThoughtEvent 的职责

`node_state` 负责：

- 当前连续 activation state；
- 局部 retention、routing 和 gate 状态；
- 高频且可能每 tick 更新的内部计算；
- 不需要逐次物化为事件的中间量。

ThoughtEvent 负责：

- graph-defined 时刻产生的有界内部表示；
- 跨 tick 重新寻址；
- 保存多个不同加工深度的思考片段；
- parent DAG 与 source/branch/checkpoint lineage；
- 与后续 Objective-Fact 保持表示层隔离。

不得把完整 node matrix 每 tick 复制进 ThoughtEvent，也不得因为当前 `node_state` 较薄而直接把 action logits 当作内部思考缓存。

### 2.3 ThoughtEvent 核心与结果附件

ThoughtEvent 的不可变核心至少应能够表达：

- token vector；
- origin tick、subject 与 activation/event identity；
- parent ThoughtEvent identities；
- parent contribution 或 read identity；
- graph/configuration/branch/checkpoint lineage。

世界结算后可以追加独立附件：

- sampled/realized action；
- Objective-Fact；
- association、modulation 或 transaction identity。

这些附件不得无条件拼入 thought vector。Objective-Fact 不具有固定正负价值，ThoughtEvent 也不得被系统标记为“正确”“错误”“有毒”或“无效”。

### 2.4 思考链是 DAG，不预设“第几轮”

一个新 ThoughtEvent 可以同时依赖：

- 当前 observation；
- 上一 tick 的连续 node state；
- 一个或多个旧 ThoughtEvent。

因此 lineage 通常是有向无环图，而不是简单链或固定 ring buffer。研究者可以从 lineage 审计加工深度，但主体图不应获得人工注入的“这是第 N 轮思考”语义。

首版必须明确：

- parent 数量上限；
- 是否允许同一 parent 重复出现；
- 是否只读取前一 tick 以前已提交的 ThoughtEvent；
- 如何禁止同 tick 自引用和 lineage cycle；
- lineage metadata 的存储与计算成本。

### 2.5 不增加独立 `RETHINK` 或 confidence halt gate

当前计划不增加独立 `RETHINK` action。思考与外部行动可以跨 tick 并行延续，不需要模仿 LLM 的 final-answer halt condition。

不得通过：

```text
confidence < threshold
→ 抑制所有外部动作
```

重新引入 `NO_ACTION`。如果未来需要低代价/低扰动行为，应建立独立生态行为合同，明确物理效果、机会成本和 action competition。

只有未来引入同一世界 tick 内多轮内部子步时，才需要独立研究 internal scheduler 的停止条件与计算预算。

## 3. 前向 recall 的最小边界

### 3.1 Read head 只是候选实现，不是已验证认知模块

可研究少量内容寻址 read heads，但不得预设固定 `Exploit`、`Explore`、`Contrast` 角色。多个 read head 如果存在，应共享通用原语，并允许其参数、路由和使用方式在独立合同中演化或比较。

首版不应让每个 graph node 对全部历史 ThoughtEvent 进行稠密 temporal attention；这会形成全局记忆总线，旁路 graph topology，并使成本随节点数和历史容量相乘。

### 3.2 两阶段时序

为避免“本轮节点激活决定 recall、recall 又反向决定同一激活”的循环依赖，首个候选实现应保持确定性阶段：

```text
阶段 A：当前 observation / Objective Fact + 先前 retained state
→ **同 tick** query/read request

严格 prior 的有界 ThoughtEvent candidate selection
→ 少量 recalled vectors

阶段 B：**当前事实 + recalled vectors + retained state** 经获准 ingress 进入统一图
→ 完整 activation / prediction / ThoughtEvent / action potentials
```

第一版不允许读取本 tick 尚未提交的新 ThoughtEvent。

同时不允许把 Phase-A query 延后到完整 ThoughtEvent activation 之后再供下一 tick 使用，从而人为制造一 tick prediction lag。是否需要多历史、多 read-head 仍由能力边界打开；首先要保证**当前事实驱动的 strict-prior recall 与当前事实能在同一 tick 共同进入 prediction/cognition**。

### 3.3 防止 echo chamber

仅做相似度 top-k 可能造成重复召回与 lineage 垄断。第一版必须观测：

- 连续 tick 候选重叠率；
- recalled token age 分布；
- parent 与 child 的内容相似度；
- 单一 lineage 的 arena 占比和后代数量；
- 新 observation contribution 与 recall contribution；
- recall 前后 token diversity；
- 同一 token 或近重复 token 的重复读取。

lineage cap、near-duplicate suppression、多 head、temperature、stochastic retrieval 或 novelty-sensitive route 只能在观察到相应问题后作为独立分支实验，不能预装为最终认知角色。

### 3.4 成本与容量

下列活动必须分别支付可审计成本：

- node activation；
- edge transmission 与 bandwidth；
- retained node state；
- ThoughtEvent emission；
- arena retention；
- candidate search；
- top-k/read-head 读取；
- recalled vector 的 graph ingress。

带宽和成本可以形成信息选择压力，但不能提前宣称必然产生抽象。若图读取多个旧 thought 后生成 summary ThoughtEvent，该 summary 必须是 Subject Graph 的正常输出，而不是存储系统强制压缩。

## 4. 思维链能力资格顺序

这里定义能力阶梯，不保存每轮正式 panel 数字。对应已冻结证据见 `docs/results/`。

### T1：统一 ThoughtEvent 基础设施

要求：统一 token/event identity、parent DAG、bounded arena、lifecycle、checkpoint/clone、默认关闭与成本计量。只资格基础设施，不资格思维链。

### T2：表示退化/低秩审计

要求：能够识别重复 coordinate、低秩 readout、局部高相似 echo 等表示退化。observer 只读，不反馈给主体。

### T3：最小前向 recall

要求：严格读取 prior retained ThoughtEvent，经普通 graph ingress 进入下一轮；selector 本身是 bounded bootstrap，不得被解释为 attention/归因。

### T4：延迟信息恢复

验证历史内容能否跨 observation gap 继续影响 graph-produced representation，同时用 no-recall/zero-content/equal-cost control 排除纯执行差异。

### T5：图中介 parent-child 变换

历史内容必须经过普通 node/edge/operator 形成 child，而不是由实验代码直接线性复制 parent token。

### T6：历史 × 当前信息组合

验证历史 ThoughtEvent 与独立 current observation 能否在同一 graph 中共同形成新的 child representation。

### T7：多代重组合

验证 composed child 能否成为后续真实 parent 并再次与新 observation 组合；仍不自动资格 branching/multi-history。

### T8：有界链动力学

验证多代 recurrent processing 的稳定性、衰减/吸引子和成本边界；不得把单路径 recurrence 直接叫完整思维链。

### T9：可演化 recall 结构

允许 recall port/gate/routing 成为有界遗传结构，并要求非法路径中和、成本与 checkpoint identity。

### T10：source-health / hereditary variation

验证 recall 结构在普通 birth/death、inheritance/mutation 下可持续、可审计；mutation exposure 不是认知价值或自然选择证据。

后续是否需要 multi-history、多头、retention promotion 或更复杂 addressing，必须由独立能力边界证据打开，不按 T 编号自动推进。

## 4.0 当前归因阶段与后续预测/泛化阶段的边界

当前阶段先验证**现有 Subject Graph 的 ThoughtEvent 归因能力边界**，不为了归因 benchmark 增加显式预测层或新的拓扑机制。实验中的“归因到哪个 ThoughtEvent/哪一层”是 observer 对分布式内部 credit 的 relative/dominant readout；主体内部允许多个 ThoughtEvent token、retained graph pattern同时拥有不同权重，并共同参与后续 value/context→Action routing。

因此 secondary historical contribution非零不自动等于错误；更关键的是，当 world 的 causal structure改变时，内部相对权重和行为贡献是否相应重排，以及 intervention 是否显示更相关历史表示具有更大的功能贡献。

显式 prediction representation 暂不加入当前 ATTR 阶段。它与跨任务泛化、可复用中间表示以及 topology growth/pruning/rewiring 高度耦合，后续应在“泛化学习 + 拓扑结构”阶段统一设计，而不是为了当前抢夺实验过门提前加入。详细阶段authority见 `docs/迭代/v0.193_归因能力边界与预测泛化阶段分层.md`。

## 4.1 原始分层归因显化基准

ThoughtEvent 能力研究长期保留一个不可由 surrogate task 替代的物理显化基准：

```text
直接持有物品 → 被攻击 → 失去物品 → 存在性降低
```

核心观测不是“是否找到一个正确 Action”，而是延迟后果最终改变哪一层历史 ThoughtEvent 所对应的未来行为：较早层位对应后续提前改变持有/contained 行为，较晚层位对应遭遇攻击时改变 exposed→contained 响应。contained / exposed、口袋、保护均不是 Subject Graph 内置语义。

该基准允许 controlled-value middleware 作为**价值已给定后的归因诊断**，但禁止 middleware/A7/binder/observer 把 causal locus 或 write target送回主体。R10/R13 与 SG-30 分别只资格了“物理显化后半链”和“无 selector 的 bounded temporal credit”两个半边；后续必须把二者闭合后，才可以根据结果讨论是否需要 multi-history/read-head 等通用 substrate。

只要这个闭环尚未直接检验，任何 acquisition/reproduction/value-selection component 都只能回答其自身前置问题，不能被写成“ThoughtEvent 分层归因已经验证”或替代本基准成为归因主线。

## 5. 通信、信号与语言

### 5.1 统一图上的 communication interface

未来“语言区域”只能被定义为 communication interface region：

- 将内部图状态投影为可发送 signal；
- 对 signal 进行时序化和物理传播；
- 记录来源、强度、延迟、噪声与成本；
- 将接收到的 SignalEvent 通过中立 adapter 路由回统一 Subject Graph。

它不拥有对象概念、方位概念、危险/高价值语义、固定词义或预设语法角色。receiver batch、sender projection、target projection 等 adapter 可以独立实现和演化，但只负责 carrier/transduction/routing；stable sender/receiver/event identity 只用于 transport/审计，不得偷偷成为 action/value owner。

当前已实现机制的字段和 owner 只在 `ARCHITECTURE.md` / `PARTITIONED_SUBJECT_GRAPH_VM.md` 描述；历史 COMM-Cx 资格只在 `docs/results/`。未来 ST-0/structured sensory ingress 若启用，只能作为同一 neutral receiver event 的另一种通用 transduction adapter，而不是重写 transport 或预装语义。本研究合同只规定 evolved communication、language qualification 的门。

区域只是塑形和接口偏置，不是独立语言认知网络。语言单位可以成为分布式认知状态的公共可传输把手，但不等于完整认知状态。

### 5.2 ThoughtEvent 与 SignalEvent 必须分离身份

内部 ThoughtEvent 与外部 SignalEvent 是不同事件：

```text
ThoughtEvent / node state
→ signal emission mapping
→ SignalEvent 经世界传播
→ receiver sensory ingress
→ receiver graph activation
→ 新 ThoughtEvent
```

二者可以共享可学习/可演化投影，但不得共享事件 identity。SignalEvent 必须具有发送者、传播路径、接收范围、时序、噪声和物理成本。

### 5.3 语言资格层级

必须区分：

1. **共享信号约定**：任意 signal 在多个主体间稳定改变行为；
2. **跨情境对象指称**：signal 的稳定成分跟随对象身份，而不是固定路径、地点、结果或发送者；
3. **组合结构**：对象、关系和状态成分可以在未见组合中重组；
4. **认知复用**：接收 signal 后形成可保留、可继续加工的内部状态，而不是直接触发固定动作。

达到较低层级不能自动宣称达到更高层级。

## 6. 催生语言的环境约束

### 6.1 非对称可观测性

危险区或高价值区可以对接收者不可直接观察，但必须存在自然获得该信息的主体、历史或感知路径。若只有外部系统知道答案，则产生的是 oracle 指令，不是原生主体间语言。

### 6.2 跨情境解纠缠

若“花盆”始终位于通往高价值区的同一条路径，signal 可能只表示：

- 沿路前进；
- 安全方向；
- 高价值；
- 跟随发送者；
- 固定动作序列。

要资格化对象指称，花盆必须跨位置、方向、危险状态、价值状态和发送者出现；高价值、危险和方向也必须独立变化。

### 6.3 因子化与未见组合

可构造对象、关系与状态的因子化环境，例如：

```text
对象：花盆 / 石头 / 树 / 门
关系：北侧 / 南侧 / 内部 / 后方
状态：危险 / 安全 / 高价值 / 空
```

通信带宽应不足以给所有完整组合分配独立整体码。组合资格必须在保留的未见组合上测试，不能仅根据训练场景内成功推断语法。

### 6.4 强反馈的边界

强生态后果可以加速筛选共享 code，但不能定义词义。极端单一反馈容易选择固定路线、无条件服从或 sender identity shortcut。语言优势应来自跨场景复用，而不是单一环境漏斗。

## 7. 通过原生语言反向干预世界

观察者可以在原生通信形成后尝试发布消息，但必须使用同一物理 SignalEvent channel：

- 相同带宽；
- 相同序列约束；
- 相同传播延迟、噪声和衰减；
- 相同感知入口；
- 可识别但不具有天然绝对可信度的来源。

不得直接向主体图写入推断出的概念向量。世界频道也不能无成本、无延迟、全局可靠，否则主体可能只学习“该来源永远正确”。

外部解释必须通过反事实测试：新位置、对象/状态拆分、token 替换、顺序打乱、冲突消息和来源替换。只有在这些条件下仍保持组合效果，才有资格声称观察者识别了原生语言结构。

## 8. 跨 seed/区域的对象指称差异

### 8.1 不按词形、node ID 或 region 硬对齐

不同 seed、地理区域、谱系或群体可能对同一对象形成：

- 不同 SignalEvent 形式；
- 不同 token 坐标方向；
- 不同 node/edge topology；
- 不同区域分布；
- 不同对象—关系分解方式。

因此相同对象指称不要求相同词形、相同 node identity 或相同 region。region 是发育偏置，不是语义所有者。

### 8.2 四个比较层级

跨世界比较至少区分：

1. **形式等价**：信号形式恰好相同；通常不应期待；
2. **指称分区等价**：不同 signal 对世界对象/状态作出相似区分；
3. **关系结构等价**：对象、关系、状态和组合之间的变换结构相似；
4. **干预功能等价**：对候选内部结构或 signal mapping 的干预产生相似的行为与 ThoughtEvent 后果。

不能从第 1 层失败推断语言或认知不等价，也不能仅凭第 2 层就宣称图结构同构。

### 8.3 对齐方法的约束

观察者侧对齐应使用标准化 probe 和反事实：

- 同一对象在多情境下的 signal/ThoughtEvent 响应；
- 对象存在、位置、关系和状态的独立操纵；
- sender/receiver identity 交换；
- 候选 subgraph/region 的有界消融；
- 在部分对象/关系上估计映射，在未见组合上验证；
- 保留符号置换、node permutation 和冗余 topology 的等价可能。

任何 observer-side decoder 或映射都不得反馈进 runtime cognition，也不能把分析坐标当成主体自己的语义轴。

## 9. 基础认知/语言的结构收敛假设

### 9.1 成本约束编码同态假设

在相似环境统计、带宽和代谢成本下，不同 seed/区域可能形成不同表面编码，却在以下方面收敛：

- 常见或高复用区分具有更低表达/读取成本；
- 稀有组合通过较长或组合式路径表达；
- 对象、关系和状态的组合结构可由一个世界映射到另一个世界；
- 相对 code cost、路径深度或 signal length 的排序相似。

这可以暂称为**成本约束编码同态假设**。它与哈夫曼编码的相似性仅在于：有限带宽下，环境出现频率和使用需求可能推动不同长度/成本的编码。

### 9.2 不是字面上的哈夫曼编码

不得预设主体编码必然：

- 离散；
- 无损；
- prefix-free；
- 静态；
- 由单一符号树表示；
- 达到信息论最优；
- 只由对象出现频率决定。

主体编码还受行动、空间、来源、噪声、身体成本、时间延迟、群体互动和图拓扑约束。更准确的研究对象是：

> 不同世界的认知/语言结构之间，是否存在保持指称关系、组合运算和相对成本序的映射。

### 9.3 同态、同构与功能收敛必须分开

- **表面同构**：token、树或图几乎一一对应；预期很弱；
- **结构同态**：多个 seed-specific 状态可以映射到共同功能结构，并保留部分组合关系；
- **功能收敛**：即使内部拓扑不同，也能在标准化反事实中完成相似的信息区分和通信；
- **成本序收敛**：常见/高复用区分在各世界中相对更便宜，但具体 code 不同。

项目优先检验后面三层，不以图节点逐一匹配作为前置要求。

### 9.4 资格证据

该假设至少需要：

- 多个独立 seed、区域或文化谱系；
- 相同或明确可比较的环境统计与成本合同；
- 未见组合上的跨世界映射验证；
- code length、能量、延迟和 graph-path cost 的分离报告；
- 与符号置换、随机 code、固定路线和 sender shortcut 的对照；
- 不在同一 panel 上发现映射并宣称独立验证。

可能结果包括完全不收敛、只功能收敛、成本序收敛但结构不同、局部同态或环境依赖方言；任何一种都不能被提前排除。

### 9.5 感知轴与跨域窗口偏移：保留 tip

世界中的相对独立传播域不等于主体侧固定、互斥的感知轴。不同实体、特殊感知结构或仪器可以把多个物理域映射到重叠甚至共享的 transduction / ingress 空间；不同实体也可能拥有不同窗口中心、宽度、重叠关系与 graph region 偏置。

因此，未来若研究跨实体认知同态或网络结构来源，可考察 **cross-domain sensory-window displacement / overlap 与 Subject Graph topology 的关系**。当前只保留为 tip：不新增活动实验，不阻塞环境建设，也不要求现阶段实现可演化跨域窗口。架构只需避免把“一个物理域 = 一个固定 input channel = 一个固定 graph region”写死。环境侧完整边界见 `docs/ENVIRONMENT_OBJECT_PROCESS_OBSERVATION.md`。

## 10. 当前禁止项

在单独实现与实验合同建立前，不得：

- 增加 `RETHINK`、`NO_ACTION` 或 confidence gate；
- 建立短期/长期两套 thought 表示；
- 把 Objective-Fact 直接写入 thought vector；
- 给 thought 赋正确/错误/毒性标签；
- 固定 `Exploit/Explore/Contrast` read-head 角色；
- 以 reference count 自动延长 retention；
- 把通信区域定义为具体词义或语言认知所有者；
- 通过内部 API 注入“土著语言”概念；
- 把路标触发码称为对象词；
- 把成本瓶颈导致压缩当作已证实抽象；
- 把跨 seed observer mapping 反馈回主体或用于选择性演化。

## 11. 统一 Subject Graph 能力实验合同

当前实验不再把“思维链、归因、feedback network、select”当成四套互相串接的主体模块。被验证对象是**同一个 Subject Graph**：

```text
current observation / body state
+ retained node state
+ bounded ThoughtEvent recall
+ ordinary feedback ingress
+ graph edges
→ same Subject Graph activation
→ Thought token + Action potentials
→ ordinary categorical Action
→ ordinary world consequence
→ later feedback
→ existing eligibility / plasticity
→ future graph computation
```

ThoughtEvent 是 graph-produced temporal event/可审计记录；observer 可以追 Action→world→Thought ancestry，但不得把 causal answer 作为 subject-side selector。

### 11.1 探针与 component test

- A7/causal provenance/oracle selector 可以验证“正确 locus 已知以后”的 write→policy→world；
- 如果实验声称 autonomous attribution，则上述探针只能事后比较；
- candidate/current-field 等历史原型可以作为诊断或 component fixture，不能成为“Subject Graph 已自主归因”的证据；
- 实验允许 study-only fixture 给定 value sign 来验证后半 learning loop，但必须明确不资格化 evolved value。
- SG-30 已在该边界内资格化预分离 A/B temporal loci 的 controlled-value bounded attribution：A7/历史 selector 不进入 subject path，existing sampled-policy eligibility + delayed plasticity 可把 learning 集中到真实 causal stage；这不等于 arbitrary event-id selector 或 multi-history credit assignment。

完整长期治理见 `PROJECT_GOVERNANCE.md`。

### 11.2 当前 recall 边界

当前 forward recall 的 legacy/default path 仍是 bounded single-history bootstrap；v0.230 的 opt-in R4 path 已提供 K≤4 token-block 读取，但仍不是 multi-head 或跨 activation working-set。是否需要更强 multi-history/read heads 必须由独立能力失败定位，而不是因为架构审美提前实现。未来若增加多历史读取，应允许多个历史项按主体自身 addressing/weight 聚合；实验不得选择“正确 thought”。

### 11.3 当前价值/学习边界

催化实验的职责是让客观资源、生存、繁殖和 interaction consequence 对可遗传 Subject Graph 结构形成选择梯度，使“如何解释 feedback”能够被演化筛选；不是由实验代码提供 designer reward。

G0～G4 与 SG-30 的冻结结果不在本文复制，统一见 `docs/results/THOUGHT_EVENT_RESULTS.md`。SG-30 只关闭 controlled-value、预分离 temporal loci 的 bounded attribution，不关闭 multi-history/general attribution。当前下一科学边界见 `PROJECT_STATUS.md` 与 `SCIENTIFIC_ISSUES.md`。

## 12. 文档边界

本文只维护 ThoughtEvent、思维链、语言认知的**研究合同、未来设计和禁止越级解释**。以下内容明确不属于本文：

- Txx/SGxx 正式 source 数、数值、SHA、assessment：`docs/results/`；
- 当前下一任务：`PROJECT_STATUS.md`；
- 当前 unresolved issue：`SCIENTIFIC_ISSUES.md`；
- 已实现 VM 字段/phase owner：`PARTITIONED_SUBJECT_GRAPH_VM.md`；
- workflow/test/replay 命令：`WORKFLOW_PROFILES.md`、`TESTING.md`。

主体图统一能力实验重新对齐的形成过程保留在 `docs/alignment/SUBJECT_GRAPH_UNIFIED_CAPABILITY_ALIGNMENT.md`，它是迭代设计记录，不替代本文长期合同。
