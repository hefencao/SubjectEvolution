# ThoughtEvent、思维链与语言认知研究合同

状态：**T29 证明 donor crossing 在 5/6 source 的基因边界内可行，但方向特异性仅 3/6、未资格；当前 donor route 关闭，语言与通信仍未实现**
适用边界：统一 Subject Graph 后续 `[EVOLVE-SUBJECT]` 能力、通信/语言实验与观察者侧跨世界分析。

本文档将思维链、较长期记忆、主体间信号与语言研究放在同一设计边界内。它不声明当前 runtime 已经具有前向 ThoughtEvent recall、语言、对象词、组合语法或跨世界认知同态，也不授权通过固定 reward、confidence、词典或人工语义标签塑形主体。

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
阶段 A：当前 observation + 先前 retained state
→ query/read request

有界 ThoughtEvent candidate selection
→ 少量 recalled vectors

阶段 B：recalled vectors 经获准 ingress 进入统一图
→ 完整 activation
→ 新 ThoughtEvent 与 action potentials
```

第一版不允许读取本 tick 尚未提交的新 ThoughtEvent。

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

## 4. 分阶段实现与资格

### T1：统一 ThoughtEvent 基础设施

已完成。当前实现包括 schema、identity、parent DAG、bounded arena、lifecycle metadata、checkpoint/clone/branch identity、成本计量和默认关闭。事件核心复用 graph-produced token，但与 action、Objective-Fact 和 modulation 结果分离；当前 runtime emission 的 parent_count 为 0，不接入前向 recall。

### T2：只读退化审计

已完成。正式 panel 使用 9 个新 seed、16 个稳定主体和 12 tick 窗口，对比 `port 11 + port 11` 重复坐标负对照与 `port 11 + port 7` rank-two 候选。两臂保持 event identity、action、sampled probability 与 action potentials 一致，只允许第二个 readout coordinate 不同。

负对照在所有 seed 中稳定为 centered rank 1，精确重复比例为 95.83%～98.44%。rank-two 候选在所有 seed 中产生 192/192 个精确不同事件并保持 centered rank 2，但连续同主体 token 的 cosine 中位数仍为 0.999049～0.999097。arena 生命周期、expiry 和成本计量符合 T1 合同，runtime parent_count 保持 0。

该结果证明诊断可以识别 rank-one collapse，也证明候选 readout 避免了完全重复；但它仍是低秩、高局部相似的 fixed-bootstrap 表示。不得据此声明已经形成思维链、分布式认知或语言。

### T3：最小短期前向 recall

已完成。当前实现使用一个确定性的最近严格历史事件 selector，不使用 query network、随机检索、temperature 或固定认知角色。recalled coordinate 通过 fixed-bootstrap readout-only node 9 的声明式 ingress 进入普通 node accumulator；commit 后将实际 selected event 记录为 child 的 parent DAG edge。

正式九 seed panel 使用 `no-recall`、`identity-recall`、`rotate-one-coordinate-control` 与 `zero-content-equal-cost-control`。每 enabled arm/seed 形成 144 条严格滞后一 tick 的 parent link，enabled 三臂搜索、读取、ingress 与 parent-link 成本一致；zero-content 与 no-recall 的 token 完全一致；identity/rotate 只改变 coordinate 30，且可由 parent token 与 ingress gate 精确重建。四臂 action、sampled probability 与 action potentials 不变。

该结果只证明最小 recall 机制、真实 parent DAG 和等成本 control 可以运行。identity parent-child cosine 的跨 seed 中位数仍为 0.999081～0.999789，必须解释为低秩 fixed-bootstrap 下的 echo risk，而不是已形成思维链。

### T4：延迟信息恢复与 lineage echo 审计

已完成。T4 在不改变 T3 selector、ingress、成本和 action 语义的条件下，使用平衡双 cue probe 验证历史 ThoughtEvent 能在当前 probe 输入归零后保留最近 cue。identity arm 的隐藏 cue 符号恢复率为 1.0；rotate control 为 0.5；no-recall 与 zero-content 不保留 cue。

同时，latest-parent selector 在每个主体内形成单 root、最大深度 9 的完整 lineage 集中，coordinate 30 严格遵循 `current + 0.25 × parent` 的标量递归。相反 cue 到来时旧 echo 仅占 `0.00390625`，未压制新 cue，但也没有观察到跨 coordinate 的图内加工。

该结果只资格化内容特异的延迟表示恢复，不资格化生态效用、完整思维链、分布式认知或语义记忆。

### T5：图中介 parent-child 变换审计

已完成。T5 保持 T3/T4 的 latest-prior selector、统一 arena、真实 parent DAG 与 action 语义不变，把历史 coordinate 31 依次送入 node 8 `tanh`、phase-ordered zero-delay edge 1 和 node 10 `tanh` integrator，再从 coordinate 31 产生 child ThoughtEvent。

正式九 seed panel 同时包含直接回灌、graph no-recall、identity、内容坐标置换、routing shuffle 和 zero-content 等成本 control。图路径最大重建残差为 `2.1920419812637704e-08`；在当前 input 为零的 lag 中，最佳固定 scalar parent 系数仍留下 `0.00039002192223752674` 最大残差。routing shuffle 将 recalled effect 改道到 coordinate 30，child coordinate 31 回到 no-recall；zero-content 与 graph no-recall 完全一致。

该结果证明历史内容可以经过普通 node、edge 和 nonlinear operator 后再形成 child，而不再只是 T4 的直接线性残差。但 parent 与 child 仍使用同一个 coordinate 31；每主体仍只有一个 root、一个 latest parent，最大 depth 为 9。T5 不构成完整思维链、分布式认知或抽象资格。

### T6：跨 coordinate 历史—当前图组合审计

已完成。T6 保持统一 arena、latest-prior selector、真实 parent DAG、单 recall ingress 与 action 语义不变，将 parent coordinate 31 和独立 current signal-1 分别经过 node 8 / edge 1 与 node 10 / edge 2，再由 node 11 `tanh` integrator 产生 child coordinate 29。

正式九 seed panel 覆盖平衡的 history/current/distractor 组合，并比较 no-composition、history-only、current-only zero-history equal-cost、joint identity、rotated-history 与 routing-shuffle 六臂。图路径最大重建残差为 `2.1920419812637704e-08`；移除历史来源的最小 child 变化为 `0.9550930857658386`，移除当前来源为 `0.9601118564605713`；同号分层出现 `0.029615819454193115` 的非加性交互。routing shuffle 将历史贡献转移到 coordinate 28，coordinate 29 回到 current-only。

该结果证明固定图可把一个历史 coordinate 与一个独立当前 observation 组合为不同 child coordinate。但 lineage 仍是单 root、单 latest parent、最大 depth 9；没有 multiple historical-parent composition，也没有证明 composed child 可在下一代继续加工。

### T7：多代重组合审计

已完成。T7 保持统一 arena、latest-prior selector、每 tick 最多一个 recall ingress、真实 parent DAG、retention 与 action 语义不变。固定 probe 先执行 `A + B → C`，再在下一 tick 将真实 recalled C 与新 observation D 组合为 grandchild E。

正式九 seed panel 中，第一代与第二代图路径最大重建残差分别为 `7.2324346511720705e-09` 和 `2.2886927353304998e-08`。grandchild 的直接 parent identity 精确等于上一 tick 的 C event，grandparent identity 精确等于再前一 tick 的 A event。移除 C、D、祖先 A 或祖先 B 均改变全部注册 recomposition event；内容、routing、第一代断链和 zero-content 等成本 controls 均按声明生效。

该结果资格化固定图中的两代重组合，但每一代仍只有一个历史 parent，maximum lineage depth 仅为 2，没有 branching 或 multiple historical-parent composition。它不能自动升级为完整思维链、分布式认知、语义记忆或抽象资格。

### T8：有界链动力学审计

已完成。T8 保持统一 arena、latest-prior selector、每 tick 最多一个 recall ingress、真实 parent DAG、retention 与 action 语义不变，将同一 graph-mediated recurrence 连续运行八代。前四代加入新的交替 observation，后四代关闭新输入。

正式九 seed panel 表明：history gate 0.5 产生快速衰减，gate 1.0 产生缓慢衰减，gate 1.5 在 clip 内趋近非零有界吸引子。八代路径均可精确重建，新 observation 在驱动阶段保持必要性；但 lineage 仍是单 root、单 coordinate、每代单 parent。

T8 因此资格化有界 repeated processing，同时否定“lineage 越深就越接近思维深度”的简单解释。它不资格化开放式思维链、branching、多历史 parent、长期 retention 或语言。

### T9：可演化 recall 结构底物

已完成。recall ingress port、gate 与相关 routing 已成为有界、可遗传、可表达、可中和的 Subject Graph 结构参数。出生 mutation 由稳定 identity 确定性派生，不消耗仿真随机流；clone、checkpoint、disabled-neutrality、非法结构中和和计数成本合同已建立。

正式九 seed smoke 只证明底物可运行，不证明选择已偏好任何 recall 结构，也不构成思维链、语义记忆或认知优势。

### T10：source-health 与遗传变异审计

下一阶段只允许在健康 source 中观察 recall 结构变异能否跨后代持续，并建立 population、descendant、generation-depth、founder-replacement 与 neutral-control 合同。不得把 mutation 频率或后代保留直接解释为认知价值。

第一阶段只记录 reactivation、reference count、age 与后代数量，不立即让它们决定寿命。高调用频率既可能表示复用，也可能表示自激回声，不能自动解释为“有用”。只有在 T7 之后且另有成本、消融和反垄断合同，才可讨论 retention promotion。

## 5. 通信、信号与语言

### 5.1 统一图上的 communication interface

未来“语言区域”只能被定义为 communication interface region：

- 将内部图状态投影为可发送 signal；
- 对 signal 进行时序化和物理传播；
- 记录来源、强度、延迟、噪声与成本；
- 将接收到的 SignalEvent 路由回统一 Subject Graph。

它不拥有：

- 对象概念；
- 方位概念；
- 危险或高价值语义；
- 固定词义；
- 预设语法角色。

COMM-C1/C2 已实现 receiver 侧最小 seam：direct physical message 先形成 `ReceivedSignalEventBatch`，保留独立 event key、sender/receiver stable ID、emit/scheduled-receive/observation tick、carrier coordinates 与 transport/reception confidence；随后才由 legacy adapter执行历史三通道 classification，并继续送入现有 `signal-0..2`。该 seam 不增加新的 Subject VM port，也不把 event metadata 作为 action owner。未来 ST-0/structured sensory ingress 若启用，应复用同一 neutral batch作为另一 adapter，而不是重写物理 transport。

COMM-C3 已在统一 Subject Graph 节点上增加 `node_signal_port/node_signal_gate` role-neutral sender readout。ThoughtEvent 仍先经普通 recall ingress 形成 node state，再投影为三个无语义 direct carrier；projection structure可继承并接受有界 mutation，成本只按 active path 数结算。公共环境 signal field仍保持历史三通道语义，C3 不增加语言区或专用认知网络。

COMM-C4 v1 的 generic cross-subject shuffle 在二值 cue 面板中仍保留过多 own-cue information，因此正式拒绝；没有降低门或调整 carrier/receiver threshold。C4b 使用独立 seed 与 study-only balanced opposite-content intervention，在保持全局 content multiset 和 sender projection/transport 成本的同时逐 pair 破坏 own-cue mapping，并资格化完整 `ThoughtEvent → physical SignalEvent → receiver Subject Graph → real action` 因果链。该固定协议仍只是科学仪器，不是演化语言。下一步 C5 只能检验非对称可观测生态中的 communication off/on effect；语言资格仍需5.3的跨情境、未见组合与认知复用合同。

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

## 11. T10：source-health 与遗传变异审计

T10 使用 16 条稳定 lineage，连续完成 4 次全量 birth/death 代际替换，并比较结构演化关闭、开启但零 mutation 与 bounded hereditary variation。正式九 seed 结果表明：

- disabled/zero-mutation 在每一代保持精确继承；
- bounded arm 最终保留 13～16 种结构；
- 变异父代在未再次 mutation 时的精确保留率为 36.36%～65.38%；
- 最终有效 recall path fraction 为 93.75%～100%；
- clone/checkpoint、gate bounds、中和和成本合同保持有效；
- 人口规模由审计 harness 固定，selection 与 fitness 解释均未启用。

因此 T10 只资格化多代遗传变异的 source health 与可诊断性，不证明自然选择偏好任何 recall 结构。

## 12. 下一实现边界

下一项为 T11 shared-source neutral drift versus downstream selection audit。T10 已满足：

1. recall ingress port、gate 与 routing 成为有界结构参数，而不是实验 runner 每 tick 外部指定；
2. 参数可遗传、clone、checkpoint，并能在非法引用时确定性中和；
3. 默认关闭保持 v0.171 以前配置、checkpoint、branch identity、action 与随机流不变；
4. 搜索、读取、ingress 和结构维护具有明确成本；
5. mutation 只改变通用结构，不预设记忆角色或语言语义；
6. 首轮只验证机制与中立性，不宣称演化已选择思维链；
7. 不增加 multi-head、随机检索、reference-count retention、多历史 parent selector、语言或世界频道。

T10 已确认这种变异可在受控健康 source 与四代真实 birth/death lifecycle 中持续，同时保持 neutral control 和可诊断性。T11 必须在共享 source/checkpoint 下分离中性漂移、结构成本与任何下游选择差异；在此之前仍不得作适应性或认知优势结论。

## 12. T11：共享 source 选择分离审计

T11 在完全共享 source/checkpoint、分支后关闭 mutation 和匹配 birth/death 预算下，分离 neutral drift、downstream-expression 与 score-permutation control。九个 source 均出现 downstream-expression 条件响应，但该 observer-side readout 只是一种预注册表型，不具有 reward、value、fitness 或认知正确性语义。

当前 count-only maintenance cost 只计算 active path 与 routed edge。八个 source 的有效单路径表型都为 12；一个 source 仅因 inactive path 出现 0/12。故成本轴没有有效结构表型的跨 source 分辨率。T12 必须先建立对 port、gate、bandwidth、search/read、routing 和 neutralization 状态敏感的成本合同。

## 13. T12：表型敏感、价值中立的结构成本

T12 将粗粒度 active/inactive 计数扩展为 active path、单 coordinate ingress、gate magnitude、routing gate、bandwidth、cross-region 和 neutralization 的可分项成本。相同宽度 port identity 不被赋予不同价格；identity 与 zero-content 也保持等结构成本。

这些成本尚未扣除实体 energy，不具有 reward、fitness、正确性或认知价值语义。T13 只能研究声明式物理扣除和消融，不能把 T11 observer score 直接转成收益，也不能提前授权语言、multi-head 或 retention。

## 14. T13：价值中立的物理成本耦合

T13 将 T12 count units 经普通实体能量结算路径扣除。结构与操作分项精确相加，identity/zero-content 在结构相同时等成本，study-only no-recall control 使用相同物理扣除但没有 recalled content。Objective-Fact、value、observer score 和语言语义均不参与成本。

八 tick 内没有立即人口崩落，但没有 birth/death，故不能宣称健康周转、自然选择、适应度或认知价值。T14 必须在共享 checkpoint 下检验真实多代周转，语言、multi-head 和 retention 继续阻塞。

## T15：真实周转物理成本尺度面板

T15 在相同三个 shared source、480 tick 和 T14 健康门槛下比较 `0～0.0005` 预注册尺度。最低正尺度 `0.00003125` 仅 2/3 source 合格，因此不能升级为周转安全尺度。该失败不否定物理成本机制，只说明当前面板仍过高；下一步只能建立新的、更低预注册面板。

## T16：更低物理成本尺度资格

T16 在 13701～13703 的冻结 shared source 上预注册连续二分尺度。`0.000001953125`、`0.00000390625`、`0.0000078125`、`0.000015625` 均通过 3/3 source 健康门槛，`0.00003125` 仍仅通过 2/3。等成本 zero-content/no-recall controls 全部精确成立。

该结果只资格化当前 source 上的成本尺度边界，不等于自然选择、生态适应度、认知价值或通用安全性。下一步必须在新独立 source 上复现。

### T17：独立 source 成本边界复现

新 source 13801～13803 中，`0.000015625` 与 `0.00003125` 均只通过 2/3 source。Accounting baseline 为 3/3，等成本 controls 精确成立，因此复现失败属于物理尺度跨 source 稳健性不足，不是 recalled content 差异。该结果继续阻塞自然选择、lineage-frequency、认知价值与语言机制。

### T18：独立 source 更低成本尺度资格

T18 在 13801～13803 上测试 `0.0000009765625～0.000015625`。`0.0000078125` 及以下均为 3/3 source 合格，`0.000015625` 仍为 2/3；identity、zero-content 和 no-recall 等成本 controls 精确成立。该结果只恢复物理成本尺度的跨面板资格，不证明自然选择、适应度、认知价值或语言。T19 只能审计共享 source 下的 lineage-frequency 响应。

### T19：共享 source 成本介导谱系频率审计

T19 在 `0.0000078125` 安全尺度下使用四类 phenotype 平衡 founder 和五臂 shared-checkpoint control。期末 3/3 source 均出现低成本方向；zero-content/no-recall 和 equal-total controls 证明该方向不依赖 recalled content，也不能只由总体扣除解释。

但预注册资格还要求每个 source 至少两个检查点重复相对 equal-total control 的 mean-cost 下降与 low-cost frequency 上升。source 13801 仅在期末满足，因此 T19 不获稳定谱系频率资格。T20 只能在相同尺度、source、horizon 和健康门下增加预注册时间分辨率，审计 onset、sign reversal 和连续稳定窗口；不得把期末单点称为自然选择或认知优势。

### T20：成本介导谱系频率时序稳定性审计

T20 保持 T19 的 source、尺度、五臂控制和 480 tick，只增加每 40 tick 一次的只读观察。期末 3/3 source 均表现为平均结构成本下降、低成本 phenotype 频率上升和负成本斜率，但只有 source 13802 满足期末连续四点、覆盖 120 tick 的稳定窗口。

source 13801 在中期反复失去 low-frequency 方向，期末连续三点；source 13803 在早期连续四点后发生反转，期末只恢复一个点。因此 T20 不获跨 source 时序稳定资格。下一项只能分解出生、死亡、存续和 lineage expansion/extinction，不能把期末方向或单个 source 的窗口称为自然选择、认知优势或语言前兆。

## T21 冻结：phenotype-specific 人口流分解

T21 没有修改通用 Subject VM runtime。它保持 T20 的 source、安全尺度、五臂 shared-checkpoint controls、480 tick、mutation-off 和密集观察点，直接从 committed BirthAllocationPlan 与 DeathEventPlan 记录每个 phenotype 的出生、死亡、founder/descendant survival 与 lineage expansion/extinction。

所有 arm/phenotype/observation 的 `initial + births - deaths = alive` 恒等式精确成立；三个 source 的每次完整方向切换均伴随实测人口流差异。但 source 13801 的期末 equal-total 差异主要来自 low-cost birth advantage，13802/13803 主要来自 low-cost survival advantage；相对 accounting 的高成本 birth suppression/mortality 也不统一。

因此 T21 只资格化可观测的人口流分解，不资格化单一普适选择机制。T22 只能在新的独立 source 上复现这些模式；不得引入 reward、value、multi-head、retention 或语言。

## T22 冻结：独立 source 人口机制类别部分复现

T22 没有修改通用 Subject VM runtime。它在新 source `13901～13903` 上复用 T21 的安全尺度、五臂 shared-checkpoint controls、480 tick、mutation-off 和 committed lifecycle 人口流记录。

正式结果只复现 birth-driven 类别：相对 equal-total 的期末主导项在三个新 source 中均为 high-cost birth suppression；T21 的 low-survival / high-mortality survival-driven 类别没有在新 panel 成为主导项。部分 source 仍复现 low-cost lineage expansion 或 high-cost lineage extinction，但不足以资格化完整机制异质性。

因此 T22 冻结为部分复现失败。T23 只能记录精确 entity-ticks、lineage-ticks、reproduction opportunities，并比较 raw count 与 exposure-normalized birth/death hazard；不得改变 safe scale、source、horizon、控制或类别定义，也不得引入 reward、value、multi-head、retention 或语言。

## T25：精确注册状态与 overlap 前置条件

T25 不增加 ThoughtEvent、recall path、action-logit route 或语言机制。Study-only observer 注册决定 action probability 的完整 policy-time 状态，并验证 physical、zero-content、no-recall 的注册状态 digest 一致。Physical 与 equal-total 只允许在实际共有的精确 lineage-state 上共同随机数重放。

正式六 source 结果中，12 个 source×phenotype 组的 exact policy-state 与 exact lineage-state overlap 均为零。该结果说明物理成本改变后的轨迹立即进入不同的精确状态支持；它不说明哪一个 exclusive state 具有认知意义，也不允许用粗分箱、nearest-neighbor 或浮点量化替代精确支持。T26 只允许对实际 exclusive-support state 做预注册 policy-time intervention。语言、对象指称、跨 seed 编码同态、world channel 和 signal 反向干预继续阻塞。

## 8. 长 tick 思维链有效性实验的前置门

### 8.1 思维链专属科学资格顺序

长程思维链有效性实验必须依次通过 `P1 content→policy`、`P2 multi-step delayed chain→action`、`P3 temporal-contingency environment` 与 `P4 ecological integration/source-health`。任一门缺失时不得用增加 tick、seed 或环境难度替代前置实现。`Communication interface / SignalEvent mapping` 是与内部思维链主效应正交的后续因子，不得以通信结果替代 P1～P4 的内部链资格。

这是 ThoughtEvent/思维链专属科学协议，而不是仓库所有任务都必须加载的通用代理规则。迁移到本文件只改变治理归属，不改变既有 P1～P4、1920-tick 长程有效性和独立 256-founder 复现的冻结身份、资格结论或解释边界。

单步 action prerequisite 已证明 retained ThoughtEvent 内容可以通过普通图 action-output port 改变真实 policy，并已具备切断、跨主体确定性打乱、零内容等成本和无思维无成本控制。该结果不能自动推广到多步 chain 或生态有效性。

正式长 tick 实验必须先完成：4～8 tick 无当前 cue 的 delayed chain-to-action；reactive/delayed 成对的 temporal-contingency environment；ordinary entity memory 与 retained node state 旁路消融；shared-checkpoint、等成本与无思维零成本验证。

Communication 作为独立后续面板：先建立 ThoughtEvent 与 SignalEvent 分离 identity、发送/传播/接收成本和 receiver graph ingress，再在非对称可观测环境中比较通信是否替代或增强内部链。完整机器合同见 `protocols/targets/subject_vm_thought_chain_long_horizon_effectiveness_v1.json`。
### 9. P2/P3：多步行动桥与 temporal-contingency environment

P2 已在 4、6、8 个 zero-current-input hidden ticks 中验证 latest-parent ThoughtEvent 连续传播到真实 policy。复审发现旧 `_arm_subject_vm("cut-chain")` 实际从初始化起关闭 recall，使历史 cut arm 是 whole-run no-recall，而不是文档所称单次中途 ingress cut；本轮已改为 identity recall，仅在 preregistered `cut_tick` 关闭一次 ingress，并重新执行原 6-seed × 4/6/8 formal panel：仍通过，intact/shuffle/zero 分别为 `288/88/54` cue-consistent actions，且 cut tick 精确断 parent。故 P2 主资格保留，但旧 cut-run 不再作为“单次中断”证据。普通 policy memory 仍为零，每次激活前清空 node state，图只使用非 retained operators。

P3 使用左右对称双走廊，四资源总量、hazard 总量、terrain 与移动距离在 reactive/delayed 和两种 latent cue 间匹配。Reactive decision 重新显示 cue，并因果静默 history→decision edge但保留 recall 成本；delayed decision observation 不含答案且 history edge 有效。双 cue XOR generator 已实现，但尚未完成 policy 资格。

这仍不是长程思维链有效性：在 P4 将任务嵌入健康 birth/death source、完成 480-tick paired-support/source-health 前，不得执行 1920-tick正式面板或宣称生态效用。Communication interface / SignalEvent mapping 应作为之后的正交维度，而不是替代内部链主效应。
### 10. 独立 256-founder 长程复现与下一通信边界

`14301～14306` 新 seed 的 256-founder、16×16 reservoir、1920-tick 独立 panel 已在不合并 paired scale-repair 数据的条件下通过冻结 assessment。四个 480-tick block 均保持 task-demand-specific `intact > shuffled`，support 下界为 12，reactive/delayed validity、equal-cost/no-cost 与 registered integrity consequence 均通过。
该结论只资格化无 communication、单 cue delayed-contingency 下的 ordered own-ThoughtEvent continuity，不等于人口/适应度优势，也不授权语言或世界频道。下一阶段应先建设 `ThoughtEvent/node-state → SignalEvent → physical medium → receiver ingress` 的身份、延迟、噪声和成本合同，再建立 communication off/on 的独立 factorial。双 cue composition 保持另一个正交环境难度，不与 communication 首轮资格混合。
### 11. SG-11：延迟归因链的效度复审与修复边界
SG-11R0 对 A～E0 从代码与冻结 smoke 重新审查后，撤销此前“窄 attribution→guarded write→behavior bridge 已资格化”的表述。A 的 `historical-parent-shuffle` 只是 ledger 中交换 early/late event ID，`zero-content-no-recall` 只是关 eligibility；B 的 smoke 直接把被操纵 exposure/defense 状态编码为 ±1 token，并搜索能保证物理双解离的 RNG tick，因此更像容易的 panel classifier，而不是已排除 shortcut 的历史因果归因。
C 是当前最基础阻断：`_historical_targets` 根据 event-ID 奇偶选择 node 101/102，随后人工写入 eligibility=0.5、age=2，并把 `family_proposal=1.0` 交给写桥；所以 Stage 3C-2/3/4 的 update-safety、shadow transaction、CAS、rollback 仍被真实执行，但“selected ThoughtEvent→其真实历史 eligibility/proposal→target”的 provenance 没有被证明。D 又固定把 target 101 翻译为 exposure actuator、102 翻译为一步 avoidance，experiment helper 承担了本应由主体控制层完成的 target→behavior 映射，只保留 transduction smoke。
E0 确实把接口扩到 5 个非空 parent-linked event，并验证 candidate permutation 与 causal-cut→none；但两个世界都是 causal association=1、三个 distractor 全为 0，parent chain 由 helper 构建且 selector 根本不读取 DAG。它只证明五候选接口与 permutation/cut 机械性质，不证明相似 distractor、等价编码或困难任务下的 attribution。底层 32 维 token / 4 parent / 8 Action 也不能替代 SG-11 行为侧证据，因为 D 没有进入 ordinary action-selection competition。
SG-11R1/R2 已把 provenance 缺口分两步收口：R1 从真实 `SubjectVMRuntime.activate()` 冻结 pre-activation eligibility；R2 再按 immutable event ID 只读恢复 ordinary committed trace 的 graph-produced proposal + exact binding，且改码、node-slot permutation、非 latest lookup 与 eligibility/proposal cut 均 fail-closed。R3 将 historical candidate membership 收回 retained ThoughtEvent arena；R4 建立无 role 输入的 runtime-history token-linear scorer，却反向证明冻结任务仍可被简单线性关联解决。R5 因而固定 5 个 parent-linked、高相似 child token 的 relational panel：parent→child relation 才携带 consequence association；held-out DAG bilinear scorer 5/5，旧 R4 token-linear 2/5，甚至给 ground-truth 训练 role 的 consequence-conditioned token-linear ridge 仅 1/5，permutation、dense token/fact orthogonal recoding 与 event-ID affine recoding 均保持。但 causal candidate cut 只有 4/5 返回 none，故 R5 no-fallback gate 为 negative。R6 保持 R5 relation/score gate，冻结 48-fit + 16 label-free residual-max calibration并用 baseline SHA 派生8个holdout；仅4/8通过。R7 又在执行前冻结31个history-correspondence derangement null与8个新SHA holdout：它保留DAG/token/候选以及训练Objective-Fact多重集，只打乱fact与历史edge context的对应，并要求真实best严格超过全部null最大竞争分；结果cut-none 40/40但intact每seed仅0～2/5，0/8全门通过，因此global correspondence max-null判定为系统性过拒，禁止改percentile、缩null family或调R5 gate救结果。R8 随后在任何结果前冻结四个互不重叠的16-episode历史support block，不改变R5全历史门；同一候选必须四块得分均为正且至少两块成为严格局部winner。8个新SHA holdout仍仅4/8全门通过：部分intact因base ambiguity或support sign disagreement被拒，另有causal-cut distractor在不同support block中重复获证，说明“历史重复支持”本身仍不是充分的absence-aware credit标准。当前 `PARKED-AFTER-R8`：停止在同一R5 synthetic task上继续调threshold/null/block规则；只有新的内生evidence representation/multi-history能力或独立因果任务理由出现后才重开SG-11。automatic owner、SG-11C live-write 与 ≥5 behavior owner 均未授权；机器决定见 `subject_vm_thought_event_sg11r8_disjoint_support_agreement_v1.json`。
A0～A9 的 ordinary-runtime 归因链现在构成了上述“新的内生 evidence representation/独立因果任务”条件，但它们本身不是 SG-11 的终点。项目原始显化问题仍是：延迟 consequence 能否从 causal Action/effect 继续归回产生该 Action 的 ThoughtEvent，并沿 ThoughtEvent parent DAG 向上到达真实历史思维链层位。ordinary runtime 已有一个关键身份事实：当本 tick Subject VM emitted ThoughtEvent 时，ThoughtEvent 使用与 canonical Action objective event 相同的 immutable event ID；因此 A7 bound effect candidate 的 `source_action_event_id` 可以作为不依赖 token/value 的 ThoughtEvent 根 identity。
为此新增只读 `thought_event_causal_ancestry` substrate：depth 0 是与 causal Action 同 event-ID 的 ThoughtEvent，depth 1+ 只沿该 subject retained `parent_event_id`；过期/缺失 parent 明确报告 missing，不允许 nearest/latest fallback。SG-11R9 已把它接入真实 `thought-chain→ordinary policy Action→OA1 effect→OI1 consequence→A6/A7`：8/8 source、7/7 gate 资格，hidden4 在 reception 时可回到 root（depth5），hidden6/8 受 retention=8 限制只能解析到 depth6；mid-cut 精确截断上层 ancestry，zero-content 保留结构/成本却消除 cue→Action 内容因果，no-thought 保留 A7 effect binding 但 ThoughtEvent fail-closed。R9 只证明“延迟归因路径可达”，不等于 credit 已传播。SG-11R10 因而恢复原始双层显化：`exposure-causal` 让早期普通 custody effect 持续、后期重复 Action 为 no-state-change，使 A7 回到较早 ThoughtEvent；`defense-causal` 在后期前加入 cue-independent physical release，使后期普通 Action 重建 custody 并成为 A7 cause。最终同一 frozen target 正式 8/8、7/7 gate 资格：exposure/defense 分别稳定选择 latest ancestry depth4/depth2 的真实 ThoughtEvent；selected-stage recall cut 会让被选层位的 paired cue→ordinary Action 显化坍缩，zero-content 保留 DAG/成本却消除内容因果，no-thought 保留 ordinary A7 effect binding 而 locus resolution fail-closed，8/4 workers scientific payload exact。至此已经关闭“归因链上层必须接回真实思维链”的双层行为显化，而非仅重复 ThoughtEvent 可机械影响若干层。下一阶段直接在 attribution-selected real ThoughtEvent locus 上研究低语义 consequence 的因果知识传播/写入；R10 本身仍不授权 reward/value、credit sign/magnitude、RL、遗传或催化选择。 SG-11R11 已在 formal 前把该入口具体化为 `A7 selected real ThoughtEvent event-id → 该 event ordinary committed eligibility/target/proposal provenance → existing update-safety/shadow transaction/guarded live-write`；delayed signed consequence 只参与前面的因果事件选择，不参与 write sign/magnitude，旧 SG-11B panel scorer 不再是写入 authority。正式 target 将用 intact-write / plasticity-disabled / selected-provenance-cut 验证 exact selected-locus write 与 no-fallback。 正式结果为 7/8 source 资格：A7 locus/provenance/no-fallback/rollback/no-value 输入均 8/8，guarded commit/graph-produced distinct delta/plasticity paired preparation 为 7/8；唯一失败 source 的 cue=-1 provenance 存在但内生 candidate 低于既有 update-safety `min_abs_delta=0.005`，故 fail-closed 为 `update-not-proposed`，未调阈值救结果。8/4 workers scientific payload exact。至此归因链已真正写回 attribution-selected real ThoughtEvent locus；R12 才检验该写入能否在后续 ordinary policy/Action 中产生因果显化，仍禁止 synthetic actuator、consequence-value credit、reward/value、遗传或催化选择。

## SG-11R12～R13 与后续归因主线：两条路径必须作为一个整体
R12/R13 已证明：若用 objective ground truth 选中真实 ThoughtEvent locus，则该 locus 自身历史 provenance 可以 guarded write，并经 ordinary policy/Action 产生真实 custody 行为差异；R13 formal 为 7/8 source 全门、11 个 custody divergence / 6 source（early 6、late 5），且真实竞争中 Action 改变不保证物理成功。该证据只资格化 reachability/ground-truth manifestation，**不再视为 autonomous attribution、RL、utility 或 knowledge qualification**。
后续归因能力只允许沿一个不可拆散的上位合同推进：路径 A=`催化选择→演化出能利用反馈的网络→action/state/event 客观反馈→内生 credit/归因→未来 Action`；路径 B=`演化形成 response-knowledge substrate→个体/传播知识进入同一反馈网络→action/state/event 客观反馈校正→内生 credit/归因→未来 Action`。两条路径都禁止直接提供正向价值网络、scalar reward、good/bad 标签或预制 action 评估体系；fitness/lifecycle 差异只存在于世界外层选择压力。
当前能力审计：CAT-S1/I0/R0、FB-I1/I2、SG-06A 与 A9 已提供催化选择、可遗传反馈端口/图结构和低语义 delayed consequence carrier；ordinary A9/A6 carrier 现已按 reception capacity **全部、无选择地**追加到同一 Subject Graph feedback ingress，event/relation identity、A7 答案、价值和 target 均不进入 graph。新增 selector-free lifetime plasticity 只允许真正经 `node_feedback_port/gate` 路由后的 graph state 产生 role-neutral modulation，并把它并行作用于反馈 tick 之前仍有效的全部 local eligibility；无 cosine candidate、single winner、reward 或 outcome preference，更新成本按实际操作计入 energy，eligibility participation/gate 可遗传有界 mutation、动态 eligibility 值不遗传。实现审计进一步要求把遗传 graph 参数与 lifetime acquired parameter delta 分离：`node_bias/edge_forward_gate` 仍是可遗传结构基线，feedback plasticity 只写 checkpointed phenotype delta；出生只继承结构并把 acquired delta 清零，因此 F1 现阶段筛的是“怎样学习”的遗传结构，而不是把父代学到的具体参数直接传给子代。它只建立“演化可以筛 feedback-learning mechanism”的 substrate，尚不等于已演化出正向 RL/归因。
路径 B 继续复用 K1/K2 的 response `(context, action, multidimensional objective outcome)` 存储/传播，但 K3 的遗传 5D `outcome_preferences` consequence scalarization 以及 sparse Top-k router 不得作为新路线 authority。现已增加 all-copy response ingress：同一 subject 当前持有的每个 copy 都按稳定 copy 顺序进入容量覆盖全部物理可能副本的 slots；每 slot 只含 context bits、Action one-hot 与未标 good/bad 的 5D objective outcome，copy/source identity、confidence ranking、current-context match、best-response 与 K3 residual 均不进入 graph；slots 不足直接 fail-closed。由此传播知识只提供“别的经历中 context/action/outcome 的事实载体”，是否采用必须由同一 feedback/plasticity network 和自己的后续 action/state/event feedback 校正。禁止把固定 selector 当作主体归因能力：A7 relation/time binder 仅作 objective evaluator/ground truth；Stage-3B cosine+threshold/latest association 与 Stage-3C fixed single-winner target binding 仅作 bootstrap/工程基线；旧 SG-11 scorer/null threshold 亦不得复活。真正 attribution 必须由可遗传 feedback network 在完整历史活动/ThoughtEvent 竞争中形成 credit；“无充分解释”首先表现为没有形成集中 credit/write，而不是预置阈值标签。
后续顺序仍严格保持一个整体：两路径共同 substrate/source/shortcut audit → 催化 feedback-network 长程孵化 → response-knowledge 传播加速 → 完整 Action/ThoughtEvent 历史中的内生 credit 与 A7 ground truth 对照 → 回到最初“被抢后归因到哪层、因此收纳还是保护”的物理显化；不得重新拆成互相替代的局部资格树。clean-v7 已给出比 clean-v5 更清楚的边界：在 v7 geometry/cause 硬门全部通过后，2× attributable experience 把同8 seed shared response slots 从89754提高到167917（约+87%），aggregate paired Action divergence从1259/1.403%提高到3072/1.829%，证明“经验不足”确实是 mediation 稀疏度的一部分，但不是充分根因。只有5/8 source的divergence fraction提高，5204在25071 shared slots下仍0 divergence，first-onset也不一致；intact-write相对write-cut的final alive、births、original-responder resource gain仍跨source正负混合，所以不能把 mediation 增加等同于适应性，也不能宣称内生RL/归因已形成。source health并非主要近端阻断：16 arm的minimum alive相对clean-v5有13提高/2不变/1降低，而v7 mediation首次出现时通常仍保留66–502条founder lineage，说明不是等到搜索池坍缩后才偶然出现Action差异。由此正式执行原stop rule：停止4×/8× density与机械延长tick，不再通过提高交互密度救结果。当前 architecture 级重点回到 `feedback → graph dynamics → accumulating eligibility → endogenous modulation → acquired delta → Action-output differential`。现有 temporal observer 已显示 response-mark carrier 在下一 contest tick 被广泛重新累计，而ENV-E3 provenance仍排除了 nonzero response-cause supersession；因此问题是“物理cause可以exact，但学习表示未必能把cause对应的历史活动从相邻活动中辨认出来”，而不是再造一个cause selector。F1-v8只增加事后 actual-update decomposition：在真实 delayed interaction reception 的 access activation上，用真实 modulation batch 对将发生的pre-clip plasticity proposal做observer-only线性分解，分别累计response、紧随其后的contest和older residual对node/edge及8个Action-output node的贡献，并统计response/contest coactivity、opposite-sign与response-vs-actual sign disagreement。该分解不进入Subject Graph、不改变eligibility state、modulation、target mask、learned delta或random stream，也不提供event identity/phase label给主体，因此不是response专属credit slot或时间selector。初始64-founder/64-cycle两source bounded机制验证已确认分解会观察到真实reception/routed update，且不同source的response/contest/older占比差异很大：这支持“缺少通用可分辨时间表示/feedback-conditioned credit”的假设，但仍不足以决定具体substrate；下一步先用scale8 bounded panel验证actual-update decomposition，再同时审查modulation是否真正由feedback-conditioned graph state主导，然后才决定是否需要通用、role-neutral的temporal basis，而不是预制某个response时间窗。
F1-v8 的完整 scale8/64-cycle、8-source mechanism panel 已把上轮双source诊断提升为跨source证据：在geometry/cause硬门全部保持干净且8 Action仍完整出现时，真实access pre-clip update中的response成分只占15.9%～36.1%，contest占9.2%～52.8%，older residual占29.0%～63.6%；Action-output target上的response占比更宽至5.9%～40.6%。response与contest在同一target上的coactivity为96.2%～100%，约12.1%～25.2%的response-active target最终actual update符号与response component不一致；8/8 source均没有per-target clipping或global L1 envelope saturation。因此“相邻活动共享同一scalar eligibility并进入真实update”已不是observer伪影，但其成分方向高度source-dependent，不能把根因写成固定的contest-dominance，也不能通过response专属slot、固定时间窗、decay调参或historical selector修正。与此同时response/contest/access三相endogenous modulation强度与正负比例在source内相近，仍需区分credit representation问题与modulation/routing specificity问题。
F1-v9因此只增加一个study-local、observer-only exact shadow，不修改shared runtime或学习规则：在真实access tick中先捕获authoritative activation的精确objective inputs和pre-activation SubjectVM storage snapshot；full shadow以同一graph、同一previous Action/Objective-Fact、同一eligibility/acquired delta和同一当前interaction carrier重放，必须bit-exact复现authoritative Action potentials与feedback-plasticity modulation；paired cut shadow随后只把本tickA6/A9 low-semantic interaction carrier坐标置零。shadow结果永不进入policy、Subject Graph、plasticity、inheritance、world settlement或random stream。上传的scale8×64、8-source v9 panel已通过全部geometry/cause/8-Action与shadow exact硬门；intact arm direct interaction route coverage仅约2.30%～6.87%，但direct route存在时8/8 source均100%改变graph modulation与Action potentials，interaction marginal/full modulation约0.89～1.08。因此“graph-mean modulator看不见interaction feedback”的简单假说被进一步排除，近端问题转为routing coverage + temporal credit representation。

源码复审又发现all-event ingress的slot编号只是同tick reception稳定排序位置，不是事件语义。F1-v10因此先做observer-only exchangeability decomposition；随后上传的scale8×64、8-source结果把该问题从smoke提升为跨source证据：intact direct route仅2.30%～6.87%，但interaction-family structural coverage为20.7%～29.6%、只忽略slot编号的exchangeable-coordinate coverage为15.3%～22.7%；8/8 source的interaction reception均100%只有1个occupied slot，且在已有structural route的行中约51.2%～70.1%仅因遗传path指向另一个等价slot而miss。因此positional fragmentation已满足预定架构门。F1-v11不增加event selector或route先验，而在shared SubjectVM增加默认关闭的 `permutation-invariant-interaction-family-sum-v1`：reception owner与raw feedback vector仍逐事件保留全部slots；只有hereditary interaction feedback port的解释去除slot index，使任一presence/signed-delta port读取当前全部slots同coordinate之和。旧config/checkpoint缺省仍走positional语义。首个5201/5202/5204 scale1×64与5201/5202 scale8×8机制验证均得到actual direct=exchangeable、slot mismatch=0、full shadow bit-exact且direct后modulation/Action仍100%改变，说明实现命中了v10预测而未引入winner/value。下一步不再做bounded observer轮次，直接用同8 seed的512-founder×1024-cycle paired long-run与frozen clean-v7 density2比较shared response Action divergence的onset/count/fraction/blocks及alive/birth/resource方向；若routing coverage提升仍不能形成跨source更稳定适应方向，则停止routing补强并回到v8已确认的single-scalar temporal credit mixing，设计generic、role-neutral temporal basis，而不是response专属时间窗/selector。 上传的F1-v11 scale8×1024、8-source long-run随后关闭了routing作为主要近端阻塞：8/8 source均维持actual direct=exchangeable、slot mismatch=0、direct route后modulation/Action改变=1，long-run direct coverage已扩到约6.4%～66.2%；但aggregate paired Action divergence只有2706/160354=1.688%，未高于clean-v7的3072/167917=1.829%，5204虽从0提升到191 divergence，5201/5203/5206/5208却下降，first-onset多数未提前，intact-minus-cut alive/birth/resource方向继续正负混合。故正式执行预定stop rule：停止继续补routing或提高path概率，转向temporal credit representation。F1-v12据此新增默认关闭的 `dual-exponential-role-neutral-basis-v1`：slow沿用既有decay d，fast只取派生d²；所有node/edge local activity对两基同值写入，carrier结构只新增可遗传、有界变异的signed temporal mix，plasticity读 `slow + mix*fast`，动态slow/fast出生清零，runtime没有response/contest/phase/event identity或固定时间窗，mix=0精确退化为旧slow trace。5201/5202/5204的64-founder×64及5201/5202的512-founder×8 bounded机制门已确认每个source正负mix同时存在、age-1/age-2 basis determinant=0.0791015625>0、routing actual=exchangeable且slot mismatch=0、full shadow exact；这些只资格化generic temporal representational freedom，不资格化更强mediation/归因/选择。下一门直接用同8 seed、512-founder、density2、1024-cycle paired long-run与v11及clean-v7比较；若仍无更source-stable的Action mediation/生态方向，不得调decay/mix/seed救结果，而应重审eligibility target/readout/selection identifiability。 上传的F1-v12 scale8×1024 long-run随后否定了“只要增加通用时间自由度就足以恢复归因”的解释：aggregate paired Action divergence仅2725/160444=1.6984%，相对v11的1.6887%只有极小变化且仍低于clean-v7 1.8295%，生态方向继续混合；因此停止第三时间尺度与decay/mix/seed/horizon/density调参。源码复审进一步定位到真正的policy所有权缺口：旧local eligibility在Subject-VM activation内、ordinary categorical sample之前提交，不能表示哪个随机Action实际跨过policy→world因果边界。F1-v13因此新增默认关闭的sampled-policy causal eligibility：ordinary sample完成后，以真实sampled Action的categorical score residual乘Action-output node局部可微贡献写独立decision slow/fast trace；该commit显式消费已经发生的sampled Action这一物理policy fact，但不消费后果、feedback、response/contest phase、A7/K3或value，也不能回流改变当前sample，只有未来ordinary feedback modulation可读prior decision trace。bounded scale1×64三source与scale8×8双source已通过大量post-sample marks、node-only update与v11 routing exact门；尚不授权RL/正确归因/适应性选择。 上传的F1-v13 scale8×1024、8-source long-run进一步表明post-sample sampled-policy owner不是形式修补：aggregate paired Action divergence由v12的2725/160444=1.6984%升到3849/140642=2.7367%，7/8 source的divergence fraction改善；但alive/birth/resource仍只有5202呈强一致正向，其余跨source混合，因此只资格化policy causal owner带来的行为mediation增益，不资格化适应性选择。源码继续复审发现v13为隔离stochastic sample边界只给Action-output node bias写decision trace，upstream edge policy eligibility被强制为0，无法让近期context/history图参数承担实际sampled Action的causal credit。F1-v14据此增加默认关闭的 `sampled-categorical-causal-ancestry-score-v1`：activation只为当前tick实际执行图建立非持久化causal tape，sample后以同一categorical score residual沿当前tick Jacobian反向累计到eligible node bias/edge forward-gate；delay>0 edge只获自身gate credit、不跨tick回传source state，clip边界fail-closed；tape不序列化且未commit时checkpoint/clone fail-closed。它不读world outcome、feedback、phase/event identity、reward/value、A7/K3或历史selector。5201/5202/5204的64-founder×64中upstream edge marks分别3209/3624/2809、真实edge updates为1828/1909/1398；5201/5202的512-founder×8 smoke也得到2289/2870 edge marks与1406/1663 edge updates，并保持v11 routing/shadow合同。上传的v14同8 seed、512-founder、density2、1024-cycle long-run已把aggregate paired Action divergence推进到4508/144586=3.1179%，同时alive/birth/resource intact-minus-cut分别6/8、6/8、5/8 source为正，median为+7/+35.5/+96.11；机制owner与routing/shadow硬门继续成立。这比原“mediation继续提高但ecology仍混合”的停止情形更强，因此当前credit substrate冻结：不再扩ancestry depth/time basis，也不立即修改环境。下一门改为结果前冻结的独立6201～6208 selection replication（screen seed+1000）；要求每seed非零Action mediation、alive≥6/8正、births≥6/8正且alive/birth/resource median均>0。通过只资格化F1 lifetime-plasticity selection advantage；失败才转selection/world-consequence identifiability。
