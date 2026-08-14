# ThoughtEvent 冻结结果台账

状态：**冻结结果台账**

本文档只记录已通过协议和发布验证的 ThoughtEvent 结果。设计讨论见 `docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md`，活动问题见 `docs/SCIENTIFIC_ISSUES.md`。

## T1：统一 ThoughtEvent 基础设施（v0.164）

- 默认关闭的不可变 pre-action ThoughtEvent 核心；
- 同一 graph-produced token 与稳定 event identity；
- parent DAG schema、bounded per-subject arena 和硬 age ceiling；
- birth/death/compaction、checkpoint、clone 与 branch identity；
- emission、coordinate、parent-link 与 retention 计数成本；
- runtime parent_count 为 0，未实现前向 recall。

T1 是存储和身份基础设施，不构成思维链或记忆能力证据。

## T2：前向 recall 前退化审计（v0.165）

### 设计

- seeds：12501～12509；
- 每 seed 16 个稳定主体、12 个审计 tick；
- 每 arm/seed 192 个事件；
- `duplicate-coordinate-control`：`port 11 + port 11`；
- `rank-two-candidate`：`port 11 + port 7`；
- 两臂 event、action、sampled probability 与 action potentials 相同，只允许 token coordinate 30 不同。

### 冻结结果

| 指标 | 重复坐标负对照 | rank-two 候选 |
|---|---:|---:|
| centered numerical rank | 所有 seed 为 1 | 所有 seed 为 2 |
| 每 seed 精确唯一事件 | 3～8 | 192/192 |
| 精确重复比例 | 0.958333～0.984375 | 0 |
| stable rank | 1 | 1.132816～1.289768 |
| effective rank | 1 | 1.435334～1.703613 |
| 连续同主体 cosine 中位数 | 0.998263 | 0.999049～0.999097 |
| runtime parent_count | 0 | 0 |
| expiry / overwrite / final stored | 48 / 0 / 144 | 48 / 0 / 144 |

负对照证明退化诊断可以识别 rank-one collapse。rank-two 候选证明第二个独立只读坐标足以消除精确事件重复，但其变化仍限制在两个坐标和 rank-two 子空间，且跨 tick 局部相似度很高。

### 资格边界

授权：

- T1 arena 生命周期与事件身份；
- T2 退化诊断；
- T3 最小前向 recall 机制 smoke。

不授权：

- 已形成思维链；
- 已形成分布式认知表示；
- 语言或对象指称；
- reference count 表示有用性；
- retention 或永久记忆；
- 预设 read-head 角色。

冻结 assessment SHA-256：`fd553555909435de069067ea95c06baefa060e25a66d2de386be2c4e32374f7a`。

## T3：最小前向 ThoughtEvent recall（v0.166）

### 设计

- seeds：12601～12609；
- 每 seed 16 个稳定主体、10 个审计 tick；
- 每 arm/seed 160 个事件；
- selector：最近一个严格早于当前 tick 的 retained ThoughtEvent；
- 单一 graph ingress：node 9、token port 30、gate `0.25`；
- node 9 为 readout-only 节点，不拥有 action output；
- 四臂：`no-recall`、`identity-recall`、`rotate-one-coordinate-control`、`zero-content-equal-cost-control`。

### 冻结结果

| 合同 | 结果 |
|---|---:|
| 每 enabled arm/seed parent links | 144 |
| 每 enabled arm/seed root events | 16 |
| parent age | 全部为 1 tick |
| enabled 三臂计数成本 | 完全一致 |
| zero-content token 与 no-recall | 完全一致 |
| identity/rotate 改变的 token coordinate | 仅 30 |
| 最大 ingress 重建残差 | `5.960464477539063e-08` |
| event/action/probability/action potentials | 四臂完全一致 |
| identity parent-child cosine 中位数范围 | `0.999081～0.999789` |
| rotate parent-child cosine 中位数范围 | `0.999036～0.999309` |

T3 证明：统一 arena 中已提交的历史 ThoughtEvent 可以通过单一、确定性、无固定认知角色的 graph ingress 进入下一 tick activation；该 parent identity 会作为真实 parent DAG edge 记录，且内容效应能够与 selector、parent linkage 和计数成本分离。

### 资格边界

授权：

- 单一 latest-prior selector 与 graph ingress 机制；
- 真实 parent DAG；
- no-recall、内容置换和 zero-content 等成本 control；
- T4 延迟信息效用与 lineage echo 只读审计。

不授权：

- 已形成思维链；
- recall 已携带有用延迟信息；
- 已形成分布式认知或语义记忆；
- multi-head、temperature、固定 retrieval role；
- reference-count retention、永久保留；
- 语言、对象指称或通信接口。

冻结 assessment SHA-256：`30540e9d5d93b8987f042eef414b16eb6b28a435b997f4fecf95b81d7e9447dd`。

## T4：延迟信息恢复与 lineage echo（v0.167）

### 设计

- seeds：12701～12709；
- 每 seed 16 个稳定主体、10 个 audit tick；
- lag 0 注入平衡的 `signal-0 = ±1` cue；lag 1～3 当前 probe 输入归零；lag 4 注入相反 cue；lag 5～9 再次归零；
- 四臂：`no-recall`、`identity-recall`、`rotate-one-coordinate-control`、`zero-content-equal-cost-control`；
- T3 selector、node 9 / token port 30 / gate `0.25`、arena 与成本合同不变。

### 冻结结果

| 指标 | 结果 |
|---|---:|
| identity 隐藏 cue 符号恢复率 | 所有 seed 为 1.0 |
| rotate control 隐藏 cue 符号命中率 | 所有 seed 为 0.5 |
| no-recall / zero-content 隐藏 lag 非零数 | 0 / 0 |
| coordinate 30 递归最大残差 | 0 |
| 每 enabled arm/seed parent links | 144 |
| parent age | 全部 1 tick |
| 每主体 root 数 | 1 |
| 最大 lineage depth | 9 |
| dominant-root descendant fraction | 1.0 |
| 相反 cue 处旧 echo 比例 | 0.00390625 |
| 相反 cue 是否被压制 | 否 |
| 跨 coordinate 加工 | 未观察到 |

T4 证明历史 ThoughtEvent 可以在当前 probe 输入缺失时保留内容特异的 cue；同时也证明 fixed latest-parent selector 形成最大化的主体内 lineage 集中和确定性标量 echo。该结果不构成生态/行为效用、完整思维链、分布式认知、语义记忆、multi-head 或 retention 资格。

冻结 assessment SHA-256：`6fe44dcda523098efefe3c4476c23cf002654c9af32d2988b193b916b1f12e58`。

## T5：图中介 parent-child 变换（v0.168）

### 设计

- seeds：12801～12809；
- 每 seed 16 个稳定主体、10 个 audit tick；
- selector、arena、parent DAG 与 T4 保持不变；
- 六臂：直接 identity 基线、graph no-recall、graph identity、内容坐标置换、routing shuffle、zero-content 等成本 control；
- 固定 graph path：`parent[31] → tanh node 8 → zero-delay edge 1 → tanh node 10 + current cue → child[31]`；
- node 8、node 10 与 edge 1 均为 experiment-only bootstrap，不拥有 action output，也不是 evolved topology。

### 冻结结果

| 指标 | 结果 |
|---|---:|
| 图路径最大精确重建残差 | `2.1920419812637704e-08` |
| 隐藏输入下最佳固定标量递推最大残差 | `0.00039002192223752674` |
| graph identity 隐藏 cue 符号恢复率 | 所有 seed 为 1.0 |
| enabled arms recall 计数成本 | 完全一致 |
| zero-content 与 graph no-recall token | 完全一致 |
| routing shuffle 的 recalled effect | 改道到 coordinate 30 |
| graph identity 相对 no-recall 改变坐标 | 仅 31 |
| graph routing shuffle 相对 no-recall 改变坐标 | 仅 30 |
| 每 enabled arm/seed parent links | 144 |
| parent age | 全部 1 tick |
| 最大 lineage depth | 9 |
| 每主体 root 数 | 1 |
| action/event/probability/action potentials | 全部 arm 一致 |
| cross-coordinate composition | 未观察到 |
| multiple-parent composition | 未观察到 |

T5 证明 recalled ThoughtEvent 可以经过普通 node、edge 和 nonlinear operator 后再形成 child token；该 child 无法被一个固定 scalar parent 系数精确重建。routing 和 content controls 同时证明结果依赖 declared graph path 与 recalled content，而不是 selector、parent link 或计数成本本身。

但 T5 仍是固定 bootstrap 下的单 parent、单 root、同 coordinate 递归。它不构成完整思维链、分布式认知、语义记忆、multi-head、retention 或语言资格。

冻结 assessment SHA-256：`827ae99ce2aa5c054f560c810e6a9dbaf93cfb056f58a2fe34b911caa773ca88`。

## T6：跨 coordinate 历史—当前组合（v0.169）

### 设计

- seeds：12901～12909；
- 每 seed 16 个稳定主体、10 个 audit tick；
- lag 0/4 将历史 cue 写入 parent coordinate 31，同时将独立 distractor 写入 coordinate 30；lag 1/5 从 signal-1 注入当前 cue；
- 六臂：no-composition、history-only、current-only zero-history equal-cost、joint identity、rotated-history、history routing-shuffle；
- 固定图路径：`parent[31] → tanh node 8 → edge 1` 与 `signal-1 → tanh node 10 → edge 2` 汇入 `tanh node 11 → child[29]`；
- node 8～12 与 edge 1～2 均为 experiment-only bootstrap，不拥有 action output，也不是 evolved topology。

### 冻结结果

| 指标 | 结果 |
|---|---:|
| 图路径最大精确重建残差 | `2.1920419812637704e-08` |
| 每 seed 预注册 composition events | 32 |
| 移除历史来源后的最小 child 变化 | `0.9550930857658386` |
| 移除当前来源后的最小 child 变化 | `0.9601118564605713` |
| 同号分层非加性交互 | `0.029615819454193115` |
| recall-enabled arms 计数成本 | 完全一致 |
| rotated-history control | distractor 与 history 不同时改变 joint child |
| routing shuffle 的历史贡献 | 改道到 coordinate 28 |
| routing-shuffle child[29] | 与 current-only 一致 |
| 每 recall-enabled arm/seed parent links | 144 |
| parent age | 全部 1 tick |
| 最大 lineage depth | 9 |
| 每主体 root 数 | 1 |
| action/event/probability/action potentials | 全部 arm 一致 |
| cross-coordinate composition | 已观察到 |
| multiple historical-parent composition | 未观察到 |

T6 证明一个历史 ThoughtEvent coordinate 与一个独立当前 observation 可以经两条普通图路径组合为不同 child coordinate；移除任一来源都会改变全部预注册组合事件，且内容、routing 与等成本 control 均按声明工作。

但 T6 仍是固定 bootstrap 下的单 parent、单 root lineage，只完成一次历史—当前组合。它不构成完整思维链、分布式认知、语义记忆、multi-head、retention 或语言资格。

冻结 assessment SHA-256：`484fd60697f6cc6ab0feeb7a62a3f4ed11ae1a1a419d6a802a3061cbfacbc829`。

## T7：多代 ThoughtEvent 重组合（v0.170）

### 设计

- seeds：13001～13009；
- 每 seed 16 个稳定主体、10 个 audit tick；
- `A × B × D × distractor` 全部 16 种符号组合；
- lag 0/4 写入 A，lag 1/5 执行 `A + B → C[29]`，lag 2/6 执行 `真实 recall C + D → E[27]`；
- 八臂：no-recall、second-parent-only、second-current-only routing、identity、second-parent content、first-history-break、first-current-break、zero-content equal-cost；
- 每 tick 最多一个 recall ingress，selector、arena、retention 和 action 路径不变。

### 冻结结果

| 指标 | 结果 |
|---|---:|
| 第一代最大图重建残差 | `7.2324346511720705e-09` |
| 第二代最大图重建残差 | `2.2886927353304998e-08` |
| composed parent C 最小必要性 | `0.0050179362297058105` |
| 新 observation D 最小必要性 | `0.909209132194519` |
| 祖先 A 最小必要性 | `0.8411649465560913` |
| 祖先 B 最小必要性 | `0.845818042755127` |
| parent content control 最小差异 | `0.8364421129226685` |
| grandchild parent age | 1 tick |
| grandchild grandparent age | 2 ticks |
| 最大 lineage depth | 2 |
| multiple historical parents per child | 未观察到 |
| action/event/probability/action potentials | 全部 arm 一致 |

T7 证明 T6-style composed child 可以成为下一 tick 的真实 parent，并与新的独立 observation 形成不同 coordinate 的 grandchild。grandchild 对第一代两个祖先来源、上一代 composed child 和新 observation 都保持可测必要性，两代 event identity 与图贡献均可精确重建。

但 T7 仍是固定 bootstrap、每代单历史 parent 的两代路径，不构成开放式思维链、branching reasoning、分布式认知、语义记忆、multi-head、retention 或语言资格。

冻结 assessment SHA-256：`08034417f4335a4aacaf17ce8864e5532956c1e16925979fa3d866a0aafdac28`。


## T8：有界 ThoughtEvent 链动力学（v0.171）

正式九 seed（13101～13109）在固定图中连续执行八代 latest-parent processing。前四代加入交替的新 observation，后四代关闭新输入；并比较 history gate 0.5、1.0、1.5。

- 最大图重建残差：`2.2623733553217562e-07`；
- 新 observation 必要性下界：`0.6741636735215311`；
- gate 0.5 隐藏尾段 final/start：`0.062285010942120224`；
- gate 1.0 隐藏尾段缓慢衰减；
- gate 1.5 固定点残差由 `0.8776201957551093` 降至 `0.09814707969533654`，最大绝对值 `5.78769588470459 < 8`；
- lineage depth 8、single-root fraction 1.0、每代单 parent。

T8 资格化有界重复 graph processing 与 gate-dependent dynamics，但同时表明更深 lineage 可能只是机械衰减或吸引子，不构成开放式思维链、branching、retention 或语言资格。


## T9：可演化 recall 结构底物（v0.172）

正式九 seed（13201～13209）比较 disabled-neutral、enabled-zero-mutation、bounded-mutation 与非法结构中和。

- disabled 与 zero-mutation 均 exact inheritance；
- 每 seed 16 个 mutated births，port mutation 16，gate/routing mutation 15～16；
- gate 保持在 `[-1.5, 1.5]`，跨 seed 结构指纹不同；
- mutation 后结构可由 activation 表达，clone/checkpoint 精确；
- 非法 recall port、非有限 gate、超额 path 与非法 edge 被确定性中和；
- mutation 不消耗仿真随机流，结构 mutation/maintenance 均有计数成本。

T9 只资格化可演化结构底物，不证明选择、思维链、语义记忆、multi-head、retention 或语言。

冻结 assessment SHA-256：`7995c2df7aa6f1266127fb70c1fe5660a3598bd11ed59f159b605b5e00cb84d3`。


## T10：source-health 与遗传变异审计（v0.173）

正式九 seed（13301～13309）使用 16 条 lineage 连续完成 4 次全量 birth/death 代际替换。

- disabled 与 zero-mutation 每代均 exact inheritance；
- bounded arm 最终 unique structure count 为 `13～16`；
- retained variant exact fraction 为 `0.36363636363636365～0.6538461538461539`；
- final active recall fraction 为 `0.9375～1.0`；
- 人口始终为 16，四代共 64 births/seed；
- clone/checkpoint、gate bounds、neutralization 与 mutation/maintenance cost 均通过；
- selection 未启用，人工保持人口规模不构成适应度证据。

T10 资格化受控 source-health 与多代 hereditary variation，不证明自然选择偏好、思维链、语义记忆、multi-head、retention 或语言。

冻结 assessment SHA-256：`f62f1999af90b9051841221d559b75b0bffd3ca9cd205c42a4a244fdb85bc7db`。

## T11：共享 source 中性漂移与下游条件选择分离（v0.174）

正式九 seed（13401～13409）从各自唯一共享 snapshot 分出 neutral、maintenance-cost、downstream-expression 与 permuted-expression 四臂；分支后关闭 mutation，配对、出生、死亡和完整代际替换预算一致。

冻结运行链：

```text
standing recall-structure variation source
→ exact shared snapshot restore
→ branch mutation disabled
→ matched pair replacement across generations
→ neutral / cost / downstream-expression / permuted controls
→ final expression、origin concentration、cost support assessment
```

结果：downstream-expression 条件响应在 9/9 seed 中相对 neutral 与 permuted control 分离；最终 expression advantage 相对 neutral 为 `0.119638～0.752555`，相对 permuted 为 `0.063719～0.756487`。该 observer score 不具有 value、reward 或 fitness 语义。

成本轴只有 seed 13409 因一个 neutralized inactive path 出现 `0～12`，其余 8 个 source 的有效 one-path/one-edge 结构均为 `12～12`。因此当前 count-only 成本不区分有效 port、gate 或 routing 表型，成本条件响应没有跨 source 资格。

- study SHA-256：`eb84f578a54959af0f3d629366833366e2d3ebc3acc91e232dc32602158645be`
- assessment SHA-256：`04ee722deee0be6a9f684883599f6699b6062d2c1f520146685be0a0a096aa6a`

T11 不证明自然选择、适应度优势、认知价值、思维链、multi-head、retention 或语言。下一边界为 T12 表型敏感结构成本底物。


## T12：表型敏感 recall-structure 成本底物（v0.175）

九 seed（13501～13509）正式机制 panel 精确满足预注册成本：disabled/zero-gate 为 0，low 为 14，medium、alternate-port 与 zero-content 为 21，high cross-region 为 37，invalid structure 中和一次性为 24、后续维护为 0。

active path 每 tick 只在存在非零 gate 时扫描 16 个 arena slot、读取一个存储 token 的 32 个 coordinate 并形成一条 ingress；disabled、zero-gate 和 neutralized path 均为零。相同宽度 port identity 在相同 gate/routing/bandwidth 下等成本，但 token 内容可不同；identity 与 zero-content 结构成本相等。

assessment SHA-256：`3ce6add17637dec9a2039f1a6b15d65b1b1be1239f2770bccb58b83470c4dc16`。

T12 只授权 value-free count-only 成本底物，不授权 energy coupling、自然选择、适应度、认知价值、multi-head、retention 或语言。下一边界为 T13 shared-source 物理成本耦合与分项消融。

## T13：共享 source 物理成本耦合与消融（v0.176）

正式九 seed（13601～13609）从每个 seed 的同一 source checkpoint 分出 accounting-only、all-components、structure-only、operation-only、zero-content 与 study-only no-recall cost-matched 六臂。

- energy conversion：`0.0005 energy / count unit`；
- all-components：`1.2200000000000002 energy/tick`；
- structure-only：`0.372 energy/tick`；
- operation-only：`0.848 energy/tick`；
- 八 tick累计 all-components：`9.760000000000002`；
- 最大重建残差：`2.220446049250313e-16`；
- 最低最终实体能量：`1.9189436435699463`；
- 所有 arm 均 40/40 alive，births=0，deaths=0。

zero-content 与 identity 的物理扣除一致；no-recall cost-matched control 与 all-components 的能量和世界侧 action 一致，但不具有 recalled content。成本不使用 Objective-Fact、value 或 observer score。

assessment SHA-256：`e983c2af233cd5ca951e93e600afedfd8d68303dc20fdb36dcffcf67c19f21f5`。

T13 只授权短期、价值中立的物理成本结算与消融，不授权健康周转、自然选择、生态适应度、认知价值、multi-head、retention 或语言。下一边界为 T14 shared-source 多代周转资格。

## T14：物理 recall 成本下的真实周转资格失败（v0.177）

T14 使用 13701～13703 三个 shared source，每个 source 从同一 full-world checkpoint 分出 accounting-only、physical identity、zero-content 等成本与 study-only no-recall counterfactual cost-match 四臂，真实运行 480 tick birth/death。

底物保留 D1-N 的世界、资源、繁殖/死亡、information、social、control、resource-metabolism functional modules 与 physiology，但因 Subject VM 所有权合同不导入 latent policy、working memory、sparse-selection router 和 differentiation。因此该 `D1-N-derived` 底物独立重新资格化。

Accounting-only 在 3/3 source 中通过 120/240/360/480 周转门槛。T13 冻结换算率 `0.0005 energy/count unit` 下，physical identity、zero-content 和 no-recall cost-matched 三臂在 3/3 source 中均从 tick 120 起低于 alive 与 birth 门槛。tick 480 时 physical identity alive 为 38～74，births/initial 为 0.3125～0.5；accounting-only alive 为 156～192，births/initial 为 1.2734～1.5469。

三个 physical-cost 臂的物理成本与世界/实体状态精确一致；identity 产生真实 recall parent links，no-recall control 不产生 parent links。因此失格归因于物理扣除尺度，而不是 recalled content。T14 冻结为 qualification failure，不授权自然选择、生态适应度、认知价值或 lineage-frequency 解释。下一边界为 T15 预注册 turnover-safe physical cost scale panel。


## T15：真实周转物理成本尺度资格未通过（v0.178）

T15 严格复用 T14 的三个 shared source、480 tick、健康门槛和等成本控制，预注册尺度 `0`、`0.00003125`、`0.0000625`、`0.000125`、`0.00025`、`0.0005`。

- accounting-only：3/3 source 合格；
- `0.00003125`：2/3 source 合格，seed 13703 在 tick 361/481 低于 alive count/fraction 门槛；
- `0.0000625` 及以上：0/3 source 合格；
- 所有尺度的 identity、zero-content 和 no-recall cost-matched controls 成本与世界状态精确一致。

因此本面板最高安全点仍为 `0`，首个正失败点为 `0.00003125`。没有找到正的周转安全尺度，也没有事后追加更小比例。T15 不授权自然选择、生态适应度、认知价值或 lineage-frequency 解释。

冻结 assessment SHA-256：`95545614edab8e02d08b218805e8f4e6b9be6ccf1077ebcb47fb238110454833`。


## T16：更低物理 recall 成本尺度资格（v0.179）

T16 严格复用 T14/T15 的三个 shared source、480 tick、健康门槛与等成本控制，在 T15 失败上界以下预注册 `0.000001953125`、`0.00000390625`、`0.0000078125`、`0.000015625`，并复测 `0.00003125`。

- 前四个正尺度均为 3/3 source 合格；
- 最高已测试安全尺度：`0.000015625`；
- 首个更高失败尺度：`0.00003125`；
- 安全尺度期末 alive：104～137；births/initial：1.03125～1.2109375；
- 所有 identity、zero-content 与 no-recall cost-matched controls 精确成立。

冻结 assessment SHA-256：`374720b1e4f5a7dbae977877ce62311e14fc66489de25741004de8240f922abd`。T16 不授权自然选择、生态适应度、认知价值或通用安全性；下一边界为新独立 source 复现。


## T17：独立 source 成本边界复现

T17 使用新 seed 13801～13803，保持 T14/T16 的 128 初始实体、480 tick、健康门槛、shared checkpoint 与三类等成本物理控制，只复测 `0.000015625` 和 `0.00003125`。

正式结果：

- accounting-only：3/3 source 合格；
- `0.000015625`：2/3 source 合格，identity final alive 为 94～167；
- `0.00003125`：2/3 source 合格，identity final alive 为 94～136；
- seed 13802 在两个尺度下期末 alive 均为 94，低于冻结的 96 门槛；
- zero-content 与 no-recall 等成本 controls 在全部 source/尺度中精确成立。

冻结状态为 `t17-independent-source-safe-scale-replication-failed-higher-failure-replicated`。T16 安全点未跨 source 复现；高尺度不具 3/3 安全性的结果继续成立。T17 不授权 lineage-frequency、自然选择、适应度或认知价值解释。


## T18：独立 source 更低物理成本尺度资格（v0.181）

T18 复用 13801～13803、480 tick、T14 健康门槛和三类等成本控制，预注册 `0.0000009765625`、`0.000001953125`、`0.00000390625`、`0.0000078125` 与 `0.000015625`。

- 前四个正尺度均为 3/3 source 合格；
- 最高已测试安全尺度：`0.0000078125`；
- 首个更高失败尺度：`0.000015625`；
- 安全尺度期末 alive：101～191；births/initial：1.046875～1.5546875；
- 失败上界为 2/3 source，13802 期末 alive 为 94；
- 所有 identity、zero-content 与 no-recall cost-matched controls 精确成立。

结合 T16 旧 source 面板，`0.0000078125` 获得跨面板支持。该结论只资格化物理成本尺度，不授权自然选择、生态适应度、认知价值、multi-head、retention 或语言。

- study SHA-256：`17afb989f01c90863514fcf83b23baf2d564f139b913ee207cee3175ce4b5d17`
- assessment SHA-256：`6f10a54600df334dfaa894993054f52b0337733b55e4c170f365005867b90b9b`


## T19：共享 source 物理成本介导谱系频率审计（v0.182）

T19 在 T18 跨面板复现的安全尺度 `0.0000078125` 下，使用 source 13801～13803、128 个 phenotype 平衡 founder、480 tick 真实 birth/death 和五臂 shared-checkpoint 设计。disabled、low、medium、high-cross-region 各有 32 条 founder lineage，分支后关闭 mutation。

五臂为 accounting-only、physical heterogeneous、zero-content equal-cost、no-recall cost-matched，以及 study-only physical equal-total-cost control。equal-total arm 逐 tick 复用 heterogeneous arm 的精确总 cost units，再用稳定 entity ID hash 近似均匀分配；个体间整数余数差不超过 1 unit。

冻结结果：

- 五臂在 3/3 source 中全部通过 T14 健康门；
- identity、zero-content、no-recall 的物理成本、action 和最终世界/实体状态精确一致；
- equal-total arm 的累计 units/energy 与 heterogeneous arm 精确一致；
- 期末 3/3 source 均出现 living mean structure cost 下降、disabled+low frequency 上升和负 cost-response slope；
- physical minus accounting 的期末 mean-cost 差中位数为 `-0.4172616214501037`，low-cost frequency 差中位数为 `0.03616919009853403`；
- physical minus equalized 的期末 mean-cost 差中位数为 `-1.5466915135918615`，low-cost frequency 差中位数为 `0.024994823557251356`；
- 但 source 13801 只有 tick 481 同时满足相对 equalized 的 mean-cost 下降与 low-cost frequency 上升，未达到每 source 至少两个预注册检查点的时间重复门。

因此 T19 状态为 `t19-lineage-frequency-response-not-qualified`。它支持“期末方向在三个 source 中一致”这一受限观察，但不资格化稳定谱系频率响应，更不授权自然选择、生态适应度、认知价值、multi-head、retention 或语言。

- study SHA-256：`48d48a548841dcfcd3db8acce89a0048b25eedb3a2f2a9d3ebc46d19dc7b50aa`；
- assessment SHA-256：`543f1f7a908894b253002d6fba7639ec1c3d10ec41614c5f55eb6d12624d3aab`。

## T20：成本介导谱系频率时序稳定性审计（v0.183）

### 设计

- source：13801～13803；
- 安全尺度：`0.0000078125`；
- 五臂：accounting-only、physical heterogeneous、zero-content、no-recall cost-matched、physical equal-total-cost；
- 480 tick 真实周转，mutation 关闭；
- 只读观察点：branch tick 40～480，每 40 tick 一次；
- 健康门仍只使用 branch tick 120/240/360/480；
- 稳定资格：期末连续四个观察点同时相对 accounting 与 equal-total 满足 mean cost 下降、low-cost frequency 上升和负 cost-response slope。

### 冻结结果

| 指标 | 结果 |
|---|---:|
| 五臂周转健康 source | 3/3 |
| content/no-recall controls | 精确 |
| equal-total 每 tick 总扣除 | 精确 |
| 期末完整方向 source | 3/3 |
| 期末连续 120 tick 稳定窗口 source | 1/3 |
| 首次完整方向 branch tick | 120～160 |
| 13801 terminal support points | 3 |
| 13802 terminal support points | 5 |
| 13803 terminal support points | 1 |
| 13801/13802/13803 支持→不支持反转次数 | 2 / 2 / 2 |

`13803` 在早期 branch tick 120～240 形成连续四点支持，随后反转；`13801` 在期末形成连续三点；只有 `13802` 形成期末连续五点。该结果说明 T19 期末方向不是三个 source 中都只出现于孤立单点，但仍不存在跨 source 统一的期末稳定窗口。

正式状态：`t20-temporal-stability-not-qualified`。

T20 不授权自然选择、生态适应度、认知价值、multi-head、retention 或语言。下一项只允许在相同 source、尺度、horizon、控制和观察点下分解 phenotype-specific birth/death/survival 与 lineage expansion/extinction。

冻结 assessment SHA-256：`d02bbabd461a8d5fe95eb0326718053ec166ee094f6fefceaf0dc86952298e6f`。


## T21：phenotype-specific 人口流分解审计（v0.184）

### 设计

- source：13801～13803；
- safe scale：`0.0000078125`；
- 五臂、480 tick、健康门、mutation-off 与每 40 tick 观察点保持 T20 不变；
- 每 tick 直接读取 committed `BirthAllocationPlan` 和 `DeathEventPlan`；
- 按 founder lineage 标注 phenotype，区分 founder/descendant death，并记录 lineage extinction/expansion；
- 对每个 arm、phenotype、observation 校验累计和区间人口恒等式。

### 冻结结果

| 指标 | 结果 |
|---|---:|
| 五臂周转健康 source | 3/3 |
| content/no-recall controls | 精确 |
| equal-total 每 tick 总扣除 | 精确 |
| population reconstruction | 全 arm/phenotype/observation 精确 |
| 每 source 完整方向切换次数 | 5 |
| 切换具有实测人口流差异 | 3/3 source 全部 |
| 单一跨 source 主导机制 | 否 |

期末相对 equal-total 的主导人口流为：13801 `low_birth_advantage`，13802/13803 `low_survival_advantage`。相对 accounting，13801/13803 主要为 `high_birth_suppression`，13802 为 `high_mortality_excess`。lineage expansion/extinction 也没有形成统一方向。

正式状态：`qualified-phenotype-specific-demographic-flow-decomposition-with-source-dependent-reversal-mechanisms`。

该结果资格化 birth/death/survival 与 lineage flow 的精确分解，不授权自然选择、生态适应度、认知价值、multi-head、retention 或语言。下一项仅允许 T22 新独立 source 复现。

- study SHA-256：`c275d84bf4559cb64510738b92d03c5da3903547c201e444b78001ccb1022ed5`；
- assessment SHA-256：`cefecd73836c50044cf7fcc052dad214e79f52d8843cdaef382f56f4c012e675`。


## T22：独立 source 人口机制类别复现（v0.185）

T22 在新 source `13901～13903` 上复用 T21 的安全尺度 `0.0000078125`、五臂 shared-checkpoint controls、480 tick horizon、密集观察与 committed lifecycle-plan 人口流分解。

冻结结果：

- 五臂周转健康、内容/no-recall 与 equal-total controls、人口恒等式全部通过；
- 三个 source 的完整方向切换次数为 `7 / 3 / 4`，且全部有实测人口流差异；
- birth-driven 类别复现；
- survival-driven 类别未复现；
- 相对 equal-total 的期末主导项在 3/3 source 中均为 `high_birth_suppression`；
- 相对 accounting 的主导项为 `high_birth_suppression / low_birth_advantage / high_birth_suppression`；
- low-cost lineage expansion 与 high-cost lineage extinction 仅部分复现。

正式状态为 `t22-independent-demographic-mechanism-replication-not-qualified`。study checksum 为 `7fdc1cc47ba9a0c6cf960dc2032f00f7d68e65e15559687387e55404ad32a53d`，assessment checksum 为 `140cc893e99f977666a1eeaad9c27b90d9de6a229a09e37950e7310233debf69`。

该结果不授权自然选择、生态适应度或认知价值。下一项仅允许 T23 exposure-normalized birth/death hazard 分解。


## T23：暴露归一化人口 hazard 分解（v0.186）

T23 在 T21 reference panel `13801～13803` 与 T22 independent panel `13901～13903` 上重新运行安全尺度 `0.0000078125`、五臂 shared-checkpoint controls、480 tick 周转与 mutation-off 合同。每 tick 精确记录 entity-ticks、lineage-ticks、eligible reproduction entity-ticks、REPRODUCE intents、resource-qualified intents、committed births、founder/descendant at-risk ticks 与 deaths。

正式结果：

- 六个 source 的全部五臂通过健康门，content/no-recall 与 equal-total controls 精确；
- T21 的 survival-driven raw class 为 2 个，归一化后仍由 survival hazard 主导为 `0/2`；
- T22 的 birth-driven raw class 为 3 个，归一化后仍有 birth-hazard component 为 `3/3`；
- raw/hazard class 相对 equal-total 一致 `4/6`，class 与方向同时一致 `2/6`；
- 同类方向反转 `2/6`；
- resource qualification、capacity 与 committed-birth conversion 在 physical/equal-total 间精确一致；
- 差异精确定位到 `reproduction intent / eligible entity-tick`，而不是 intent 后的资源资格或 birth commit。

因此 T21 的 survival-driven 原始计数分类被冻结为 exposure-confounded，不再作为稳定 survival mechanism。正式状态为 `qualified-exposure-normalized-hazard-decomposition-survival-class-exposure-confounded`。study checksum 为 `7daf00385eadecad3fa3b8cfb35730c1216e2e9df85e71d1c38e4914e882dfcb`，assessment checksum 为 `2d2f70e7175f50d7b7be300f0171b12c5ef36a6e16cdbd0dbad883246f0335e6`。

该结果只授权 T24 eligible-state 与 reproduction-intent propensity mediation 审计，不授权自然选择、生态适应度、认知价值、multi-head、retention 或语言。


## T24：eligible-state 与 reproduction-intent propensity 中介（v0.187）

T24 在 T21 reference panel `13801～13803` 与 T22 independent panel `13901～13903` 上重新运行安全尺度 `0.0000078125`、五臂 shared-checkpoint controls、480 tick 周转与 mutation-off 合同。每 tick 在 authoritative policy mask 上重建完整 `P(REPRODUCE)`，并分离 sampled body action、final intent、beginning/policy-time eligibility、lineage exposure 与注册 coarse state cells。

正式结果：

- 6/6 source 的全部五臂健康，content/no-recall、equal-total 与 observer controls 精确；
- Subject VM 与 knowledge action-logit 非零计数均为 0；
- minimum lineage-state common support 为 physical `0.4078869923484403`、equalized `0.4676775738228252`，通过冻结门槛 `0.25`；
- 最大分解重建残差 `2.42861286636753e-17`；
- 12 个 source×phenotype 组中，共同状态/谱系组成主导 6 组，非共同支持主导 3 组，分类采样残差主导 3 组，同注册 lineage-state propensity 主导 0 组；
- 完整概率与 sampled intent 方向一致 11/12。

正式状态为 `qualified-eligible-state-and-reproduction-propensity-mediation-audit`。study checksum 为 `276efb82103b70abfdf2134e29f271d7cb550f4705cd987e2fbbd909fd8c0df1`，assessment checksum 为 `0cce881b777c7821acab85241ba313d01758894e28319fd69a469b4c3f5f2539`。

该结果资格化完整概率观测、共同支持与分解恒等式，不资格化因果中介、自然选择、适应度或认知意图。下一项只允许 T25 exact registered-state intervention 或 matched-state replay。


## T25：精确注册状态 matched replay（v0.188）

T25 在 T21/T22 六 source panel 上重跑相同安全尺度、五臂 shared-checkpoint controls 与 480 tick 周转。Study-only observer 注册完整精确 policy state，并以确定性 gzip sidecar 保存 physical/equal-total exact cells。共同随机数 replay 只允许实际共有的 exact lineage-state。

正式结果：五臂周转与全部 controls 通过；observer logit/probability 重建、cell 内概率和 CDF 均满足精确门槛；12/12 source×phenotype 组的 exact policy-state common cell 与 exact lineage-state matched exposure 均为零，matched support 下界为 `0.0`，dominant component 全部为 `exclusive_exact_support`。最大分解重建残差为 `2.7755575615628914e-17`。

正式状态为 `t25-exact-registered-state-overlap-failed`。该结果否定的是 matched replay 的共同支持前置条件，不是否定 T24 observer 或物理成本路径。T24 粗分箱 common support 不得提升为精确因果支持。下一项只允许 T26 exclusive-support policy-time state intervention。


## T26：exclusive-support 固定策略函数干预（v0.189）

T26 复用 T25 冻结的六 source full-horizon controls，并从 T25 allowed exact-state sidecars 预注册 12 个 source×phenotype groups、每组 8 对 same-lineage state targets 与一个 cross-lineage strategy donor。正式 replay 只运行到 target payload 全部捕获，intervention 仅重算固定 policy function，不修改 action/world。

正式结果：96/96 pairs 全部可达；最大 capture tick 为 physical/equal-total `266/266`；payload probability 最大误差 `2.7459424234432817e-08`；12/12 组的 same-lineage trajectory-state response 与 cross-lineage strategy response 均非零，dominant family 全部为 `cross_lineage_strategy`。action-row 平均绝对响应前三位为 `reproduce`、`harvest`、`move_resource`；state feature 前两位为 `energy`、`mean_partner_need`。strategy response 符号跨 source 混合。

正式状态为 `qualified-exclusive-state-policy-function-intervention-strategy-dominant`。study checksum 为 `adec1c73d785ff18be36f6ed837c633adf4f9da1dd6afb7f4c51d2c20fc8d365`，assessment checksum 为 `251f5ac8eb1b28d0ab457d3d6982ac89644e0f5e656530fd8560ac423b1389fd`。该结果仅资格化固定策略函数敏感性；T27 只允许单 strategy component 的有限剂量 world-trajectory bridge。

## T27：有界 REPRODUCE-row 世界轨迹桥接（v0.190）

T27 在 T26 冻结的六个 source 上，从每个 source 的 low/high 组中选择 REPRODUCE-row 平均绝对响应较大的目标组，并固定 anchor lineage 与同 phenotype donor lineage。四臂共享 source checkpoint：no-intervention、sham-zero-dose、donor-direction 和 equal-L2 orthogonal control。

干预只在前 120 branch tick 临时作用于目标 lineage 及其后代的 REPRODUCE strategy row，L2 剂量为 `0.08`；row 在 policy call 后恢复，不写回 genotype、不遗传。后 120 tick 只用于观察 washout/follow-up。

冻结结果：

- 四臂健康、no-intervention/sham 精确性、equal-L2、row restore 和非目标 policy exactness 在 6/6 source 中通过；
- target lineage 在 6/6 source 中可达，reproduction-eligible exposure 为 1～53；
- donor-direction 平均绝对 `P(REPRODUCE)` 位移范围为 `0.0006926232132613778～0.006347471591010498`；
- donor-direction 概率响应大于 equal-dose orthogonal control：3/6 source；
- 同状态 categorical action change：0/6 source；
- world trajectory divergence：0/6 source。

正式状态为 `t27-bounded-strategy-probability-response-did-not-bridge-world-trajectory`。该失败说明冻结剂量不足以跨越实际 categorical draw；延长 follow-up 或只看期末人口不能替代 action-crossing 资格。

- study SHA-256：`4d77f6d07574a009d6c8c79268baf98975fcbdb14f727f524805a3ab0afe1a1e`；
- assessment SHA-256：`73f0ba5b827534abbf15b4ec66703552dd28c5adddb64faa4fa5626e271ca740`。


## T28：有界 REPRODUCE-row 剂量/暴露资格面板（v0.191）

T28 保持 T27 六个 source、目标 lineage、donor direction、equal-L2 orthogonal control 与 120-tick intervention window，预注册 L2 `0.08/0.16/0.24/0.32/0.40`。共同可行 L2 下界为 `0.43695935280443726`，全部剂量均无截断。

五个剂量的 donor-direction action/world crossing source 数依次为 `0/6、1/6、1/6、1/6、2/6`；equal-dose orthogonal 为 `0/6、0/6、0/6、0/6、2/6`。全部剂量的健康、baseline/sham、equal-L2、row restore、non-target policy 与 target reachability 合同通过，但没有剂量达到冻结的 `4/6` bridge 门。

正式状态为 `t28-no-bounded-dose-qualified-categorical-world-bridge`。study checksum 为 `5192b7be5632712ba4d418d23decd02f6289e3d69834543853f29bafb3ae6f4f`，assessment checksum 为 `cfefd3ac4cc4f43105c27cad00ff80b27651dfb3a9d3273fbe6dd3bf4d53d0bd`。T29 只允许审计 exact categorical draw margin 与 bounded crossing feasibility，不得向冻结面板追加剂量。

## T29：exact categorical draw-margin 与 bounded crossing feasibility（post-v0.193 evidence promotion）

T29 保持 T28 六个 source、target lineage、donor/orthogonal direction 与 120-tick window，不执行新的 world intervention。每个 source 配对运行 plain physical baseline 与 observation-only traced baseline；trace 读取 exact uniform draw、masked logits、CDF、sampled action 和 policy-time features。由于只沿冻结的 REPRODUCE row direction 变化，研究用 one-changing-logit softmax boundary 闭式求解首次 action crossing 的 L2 下确界，并与 source-specific gene bound 比较。

正式结果：

- plain/traced world state、action counts、physical debit 与 health 在 `6/6` source 中精确一致；
- T29 从 baseline draw margin 只读预测出的 T28 `0.08/0.16/0.24/0.32/0.40` source-level crossing 在 `6/6` source 中全部匹配；
- donor direction 在 gene bound 内存在 crossing：`5/6` source；
- orthogonal direction 存在 crossing：`2/6` source；
- donor 最小 crossing L2 优于 orthogonal：`3/6` source，低于预注册方向特异门 `4/6`；
- donor 最小 crossing L2 范围：`0.09980653238110743～1.0979294928585581`；
- `13802` 只有一次 reproduction-eligible exposure，donor/orthogonal 均超出 gene bound；
- `13901/13903` 的 orthogonal minimum 分别为 `0.3578924282614839 / 0.39569551276997206`，均低于对应 donor minimum。

正式状态为 `t29-bounded-crossing-feasible-but-not-donor-direction-specific`。study checksum 为 `2c9be041c1447ad1f6abb70f97b5186ee1cf1b5ad152d495fc9298698e876194`，assessment checksum 为 `e63fbb0c8bb225fe32bef9542baec905d6f83fb5e4c64ad50e43ba9c8472cb1c`。

该结果说明当前 donor direction 在多数 source 中并非绝对不可达，但不能形成跨 source 方向特异性；因此关闭当前 donor-direction dose-escalation route。任何后续 target/direction/pulse 必须有新的预注册科学依据，不能通过向 T28 追加剂量、延长 horizon 或结果反馈选择 exposure 来继续。

## SG-03：bounded temporary retention 自然重遇资格（post-v0.193 evidence promotion）

SG-03 在 3 个独立 source 上预注册 24-tick 连续轨迹、6-tick temporary write、aligned/cyclic-donor 与 guarded-live/read-only-control。注册 context 只包含 subject、当前与历史 action/success/delay 以及 edge target identity；matched recurrence 必须由 live/control 的同一后续 event identity 交集支持。

正式结果：12 个 observed branch 与 12 个 plain replay 的 final state 全部精确；3/3 source 的 source context、control/live source proposal、rollback integrity 与 disjoint-history control 通过；matched-context re-encounter 和 post-rollback re-encounter 均为 `0/3`。正式状态为 `sg03-bounded-temporary-retention-evidence-unresolved`。

该结果不是 runtime 或 rollback 失败，而是连续自然轨迹没有产生注册重遇。当前 24-tick route 关闭；不得在同一协议中延长 horizon、放宽 context 或根据结果复制事件。永久 retention、自动 keep/revert、learned value 与适应度结论仍未授权。

## SG-03：controlled scheduled bounded re-encounter（post-v0.193 evidence promotion）

在自然 24-tick 路径无重遇后，本轮独立预注册 32-tick 可逆移动输入。`MOVE_RESOURCE` 为 matched schedule，`MOVE_SOCIAL` 为相同位置/方向序列下的 disjoint action control；schedule 不读取 prior event、context、delta 或 outcome。

12 个 observed branch 与 12 个 plain replay 的 final state 和输入日程全部精确。seed `12307/12308` 分别得到 `9/14` 次 exact matched-context、`8/10` 次 post-rollback re-encounter，并满足当前 controlled-input source support/integrity，单 source 结果为 `KEEP_ELIGIBLE`。

seed `12401` 的冻结 source event `55834574863` 在 tick 13 transaction-prepared，但 tick 10 的同 target temporary write 尚未 rollback；该 event 没有新 ledger entry，且 live/control source delta 分叉。禁止事后改选 tick 10 event。因此第三 source 为 `REVERT_REQUIRED`，整个 panel 正式状态为 `sg03-scheduled-reencounter-panel-rejected-source-overlap-integrity-failure`，panel outcome 为 `REVERT_REQUIRED`。

该结论只拒绝当前 retention 证据候选，不授权或要求永久 graph revert；下一阶段必须独立注册 ledger-backed source commit availability / target isolation，或返回 SG-04 addressing。

## SG-11G0：统一 Subject Graph 原生延迟学习前置（post-v0.193）

主体图统一能力实验重新对齐后，SG-11G0 首先隔离“**价值方向已经给定以后，现有 Subject Graph 能否自己完成 delayed learning**”这一后半链。实验不改 shared runtime，不使用 A7/select/binder、R14～R16 candidate/current-field、target binding 或 guarded live-write；ordinary `signal-0` 经同一 graph 生成 ThoughtEvent，当前 cue 随后移除并逐 tick 清 node state，hidden `4/8` 只能依靠当前 single-latest/single-coordinate recall 保留信息。terminal 决策保持普通 8-Action mask 全开放，sampled Action 先提交已有 policy-decision eligibility，再由 ordinary FB-I1 于下一 tick 进入现有 `mean(expressed graph state)` modulation / feedback-plasticity owner。

固定 `resolution_resource_delta[0]=+1/-1` 只作为 post-value component fixture：correct/incorrect 的价值方向由 study 显式给定，因此该实验**不能**资格化 evolved value 或自主归因。四臂为 intact、先正常更新/计费再清 learned delta 的 write-cut、保留 ThoughtEvent 机制但 recall content 归零、以及只按 source identity+episode 做严格 content-independent derangement 的 feedback-holder-shuffle。

正式 target 在任何 formal source 执行前冻结 8 个独立 seed；每 source 必须同时通过 hidden4/8，预注册门为 7/8 source。正式结果为 **8/8 source 全部资格**：

- intact post correct probability 范围 `0.6477381660993966～0.9125748404327331`，learning gain `+0.5227381660993966～+0.7875748404327331`；
- holder-shuffle gain 为 `+0.030838753075692726～+0.23425112032848583`，intact-minus-shuffle gap 在所有 source/horizon 均通过，范围 `+0.4033870509722309～+0.7489176722356591`；
- write-cut 与 zero-recall 的 learning gain 在 16/16 source×horizon 中均精确为 `0.0`；
- 四臂每 source/horizon 都精确有 `288` feedback-routed rows、`576` updated targets、`864` counted plasticity cost units、`0.00675` accounted energy，以及 `288` terminal recall rows；
- subject-path oracle/select/candidate-field 均未启用，8 Action availability 硬门全程成立。

正式状态冻结为 `QUALIFIED-CONTROLLED-POST-VALUE-GRAPH-NATIVE-DELAYED-LEARNING-PREREQUISITE`。raw result SHA-256 为 `8b0f15aea13e7a0a829dc123b86ed9f87f5b25d87485e867e23ac2e277e301d4`，assessment SHA-256 为 `18ba67da3f05f46192c51f9d2531d6d27b40b89cbef98e53d8f06ec1cbd3e320`，target SHA-256 为 `7ba1b54ed109a395edae1fa52b3678729d929c63b33e0c79af83f9f409967123`。

该结果只说明：在固定 post-value 方向已给定时，**现有统一 Subject Graph 已经能在不借助 attribution sidecar 的情况下完成 observation→Thought recall→Action→ordinary feedback→existing eligibility/plasticity→persistent future behavior 的 delayed-learning 闭环**。它不证明 graph 已自主判断 delayed feedback 应归到哪个历史 ThoughtEvent，不证明 single recall 的一般充分性，也不证明价值体系已经演化。下一科学门必须把价值形成重新接回催化 evolution，而不是把 G0 的固定 sign 当作最终 reward。

## SG-11G1：可遗传双向 value-interpretation substrate

结果前冻结的 8-source formal panel 已完成，状态为 `QUALIFIED-HERITABLE-BIDIRECTIONAL-VALUE-INTERPRETATION-SUBSTRATE`。父代六个等价 feedback-only node 的 gate 全为 0；普通 `inherit_births()` / FB-I2 只允许 result-independent gate mutation，port/topology/eligibility 不变。8/8 source 都产生足够正负后代，正 gate 的 G0 hidden8 delayed-learning gain 为 `+0.3617～+0.6795`，负 gate 为 `-0.0676～-0.1052`，zero-gate control gain 全部为 `0`；父子除 `node_feedback_gate` 外 structural arrays exact。该结果只资格“存在可遗传、双向有符号且行为可区分的 value locus”，不资格化 evolved value、catalytic selection、autonomous attribution 或 general RL。


## SG-11G2 controlled catalytic value→lifecycle bridge

正式状态：`QUALIFIED-CONTROLLED-CATALYTIC-VALUE-LIFECYCLE-SELECTION-BRIDGE`，qualified source=`8/8`，study SHA=`4008b10a9e1435709c19a580b777b00115e7ddcb4355d98dacf3e9d65ed1af17`。8 个 source 的 positive-intact final alive=`21～25`、births=`9～17`、HARVEST=`3228～3730`；positive-write-cut final alive=`0～2`、HARVEST=`189～266`；negative-intact final alive=`0`、HARVEST=`42～66`。8 个 action-trajectory fingerprint 唯一；固定 global ephemeral material opportunity 与 initial structure/value-sign contract 全部通过。

该结果只资格 controlled inherited value sign → existing lifetime Subject Graph plasticity → objective resource/survival/reproduction lifecycle bridge。它不是 de-novo value evolution；static HARVEST opportunity 也不资格 context-generalized value。

## SG-11G3 de-novo static value selection

正式状态：`QUALIFIED-DE-NOVO-STATIC-VALUE-SELECTION`，qualified source=`8/8`，study SHA=`d4006acd0688e9877456c8d6555e8896c41559732eb7185a6a2beff282caecf3`。48 个 founder 的 feedback-value gate 全为 0；ordinary FB-I2 birth mutation 是唯一非零 sign 来源。8 个 source 的 neutral-parent mutation supply positive fraction 为 `0.3846～0.6400`，而 mutation-intact 最终 nonzero survivors 均为 `100% positive / 0 negative`，相对 supply enrichment=`+0.3600～+0.6154`；paired write-cut enrichment=`-0.0667～+0.1356`，learning-specific enrichment gap=`+0.3422～+0.6385`。action-trajectory fingerprint 8/8 唯一。

该结果资格化 neutral founder → ordinary birth mutation → existing Subject Graph lifetime learning → lifecycle sign enrichment 的 **de-novo static value selection**。它仍不资格 context-generalized value：当前机会固定为 HARVEST，下一门必须以 context reversal / Action recoding 排除固定 action shortcut，也不授权 autonomous attribution 或重新开启 F1 参数树。


## SG-11G4：static Action recoding 资格 / reversal adaptation 未资格

正式状态：`QUALIFIED-STATIC-ACTION-RECODING-GENERALIZATION-REVERSAL-ADAPTATION-NOT-QUALIFIED`。8 个冻结 source 中 forward claim=`7/8`、reversal claim=`0/8`，study SHA=`04b20f0e0def353c1ec31e0ab3372fad998c4e31873827f4f28bb6ce8e89260c`。同一 G3 positive resource-delta value 在 `MOVE_RESOURCE↔MOVE_SOCIAL` 与 `REST↔SIGNAL` 两套完全不相交 recoding 上均可形成强 forward learning；write-cut 为零，因此 G3 不能再仅解释为 HARVEST-specific reinforcement shortcut。

同一 learned graph 在 mapping reversal 后却未形成预注册 adaptation：0/8 source 同时通过两个 recoding。G4 当时的 observer-only eligibility-history probe 报告 history dominance `0.792～1.000`、mean-abs ratio `1.10～4.66`；该 probe 从未进入 subject path/gate，因此不影响 G4 static/reversal 正式资格。**后续 G5 已证明该 probe 的 `terminal increment` 分解边界混入了 terminal activation 前后的旧 eligibility decay；因此这些 ratio 只保留为历史原始观测，不再作为当前根因证据。** G4 本身仍不授权 latest/terminal select、decay/horizon/threshold rescue。

## SG-11G5：G4 eligibility 因果边界校正 / existing dual temporal basis 审计

G5 不修改 shared runtime，也不重跑 reversal 形成新能力 claim。它使用冻结 G4 formal `8` seed panel 与完全相同的 intact RNG namespace 重放 forward trajectory，并把既有 `dual-exponential-role-neutral-basis-v1` 打开但将所有 subject-side `node/edge_eligibility_temporal_mix` 固定为 `0`。因此 slow eligibility、Action、learning 与 G4 forward trajectory 完全一致，fast trace 只作为 observer-side 既有 substrate；固定 `+1` unit mix 仅作描述性几何诊断，不写回主体、不是候选正式规则。

G5 首先修正 G4 probe 的边界：`SubjectVMRuntime.activate()` 会在 terminal categorical sample 之前推进/衰减旧 eligibility，所以真正的 terminal contribution 必须用 `post-commit - post-activation/pre-commit`，不能用 `post-commit - pre-activation`。正式 replay 中 G4 与 G5 的 pre/post/forward-gain 最大绝对差为 `0.0`，G5 的未校正 legacy ratio 也与 G4 逐项最大差 `0.0`，从而确认改变只在 observer decomposition。

预注册 formal 结果：forward source health=`7/8`；corrected cumulative-history-dominance source=`4/8`；existing dual-basis recency-separation source=`7/8`。正式状态为 `G4-HISTORY-DOMINANCE-LOCALIZATION-NOT-QUALIFIED-AFTER-CAUSAL-BOUNDARY-CORRECTION`。16 个 scheme 的 corrected mean-abs history/terminal ratio 范围 `0.8143122910812925～2.6887758088517986`，其中 `11/16 > 1`；coordinate-level dominance fraction 则为 `0.75～1.00`（`16/16 >= 0.75`）。fast/slow 的 terminal-vs-history recency-ratio gap 范围 `0.08520399279193513～0.5656349285730826`；按预注册每 source 两 recoding 同时通过 `>=0.10` 门计为 `7/8`。

- canonical study SHA-256：`fe33360bdfff024c72a7bcaff32a9daf73c3ac57d0dd43d9a8512ae313094407`；
- study file SHA-256：`8a567194eaac9f563a96b2788456ca15c8459eb71c4af2575f151d75af8d7e68`；
- assessment SHA-256：`417075942dfeead4cf69671ea91b28931df1d1c65e789c9dd6aea48ccc4c9ec2`；
- target SHA-256：`e0ae4c4937e03f2f915967bd5e5d3ebc1fedffdfc3c00b4e3b63fb85515870bc`；
- trajectory-matched root-cause comparison SHA-256：`b0682a643916e63a9f4906b7dff1a646c5803cbfcf658ec28b987e80f70c816d`。

附加 root-cause comparison 只作 observer triage，不是 qualification gate：在 `16` 个 trajectory-matched scheme pair 中，reversal-phase correct-action fraction 与 G4 reversal gain 的描述性 Pearson 关联为 `+0.8289641686990732`，pre-reversal reversed-action probability 为 `+0.653717791896876`；corrected history ratio 为 `-0.43994189716536186`、coordinate dominance fraction 为 `-0.5626196963232198`。pair 并非独立样本，相关性不能建立因果。当前合法结论是：**不能把 cumulative history dominance 晋升为 G4 reversal negative 的单一根因；下一门应优先把有效 reversed-Action 暴露 / policy confidence 与 thought-period ordinary Action accumulation 分开检验。** G5 不授权 fixed temporal mix、latest/terminal selector、decay/horizon/learning-rate rescue，也不推翻 G4 reversal `0/8`。

## SG-11G6：reversal Action exposure / realized-credit mixed root-cause qualification

G6 不改变 shared runtime 或主体路径，使用冻结 G4 formal `8` seed panel、相同 intact RNG namespace 和完全相同的 `12 subjects × 24 episodes/phase × hidden8` contract 重放 forward→reversal。由于当前远程执行器的长进程 `spawn` 会被外层超时截断，本轮加入 **target-bound source shard + strict assembler**：每个 shard 必须绑定同一 target digest / formal panel，assembler 要求 8 个 seed 恰好齐全、无重复后才产生 canonical study report。该执行切片不进入 scientific identity。正式 assembled report 与 G4 的 forward gain、reversal gain、post-reversal probability、phase-2 correct fraction 逐项最大绝对差为 `0.0`。

预注册 formal 状态为 `QUALIFIED-MIXED-REVERSAL-EXPOSURE-CONFIDENCE-AND-HIDDEN-HISTORY-INTERFERENCE`：

- exposure/confidence source=`7/8`；
- hidden-history interference source=`8/8`；
- downstream realization clean source=`8/8`。

16 个 recoding scheme 的 pre-reversal reversed-correct probability 范围 `0.0001475～0.222342`，均值约 `0.048782`；phase-2 terminal correct exposure 为 `0～0.361111`，均值约 `0.091580`；old-mapping probability 为 `0.492370～0.872337`，均值约 `0.743154`。唯一没有通过 exposure source gate 的 formal source 是 `279780215`，其 `MOVE_RESOURCE↔MOVE_SOCIAL` recoding 已有 `0.2223` pre-reversal correct probability / `0.3611` terminal correct exposure，因此 exposure scarcity 不是 8/8 绝对规律。

在真实 ordinary feedback modulation 下，若只看 terminal 新增 sampled-policy eligibility，朝 reversed mapping 正方向的 row fraction 为 `0.819444～0.906250`；加入 hidden Thought ticks 累积的 ordinary Action eligibility 后，combined 正向比例降到 `0.666667～0.777778`，interference gap=`0.114583～0.177083`。positive terminal signal 被 history 翻为 non-positive 的比例=`0.145833～0.187500`。因此 history accumulation 是跨 `8/8` source、两套不相交 recoding 都成立的稳定干扰，但 G6 不证明它单独足以解释 reversal `0/8`。

combined signal 形成后的 realized update 基本忠实：actual-vs-combined sign agreement=`0.993056～1.0`，parameter-bound row fraction 在全部 scheme 为 `0`，nonzero combined signal 却得到 zero actual update 的 fraction 最高仅 `0.003472`。因此当前不支持 parameter bound / downstream write realization 作为主要根因。

G6 的合法结论是 **mixed bottleneck**：高置信旧 policy 造成 reversed-Action 暴露稀疏，同时 hidden thought-period Action eligibility 稳定削弱/翻转一部分本来正确的 terminal credit；写入之后的 bound/clipping 不是当前主要故障点。下一候选必须一次只处理一个 root-cause class。优先 exposure/confidence，但不得把固定 temperature 调高当作能力机制，也不得读 reversal phase/correct Action；fixed/evolved temporal mix 必须留作独立候选，不能与 exposure 机制同轮混合。G4 reversal `0/8` 保持不变。

- canonical study SHA-256：`cba9b9d7e386199c0051026fcfd4f99093cf353b126502e1cba371daee0834e4`；
- assembled study file SHA-256：`f5623cc1a2d3cce4098a0e21830a85cb66f14f3eba7e1c687f75213beaec4944`；
- assessment SHA-256：`e00a843675261dae79d5c1fdcf022a9be21bfa68c7924eb086b6cdb00f164640`；
- target SHA-256：`ec3569daabb2dcde099ea4dc0d15bb862084d983db53c7c28135739e4b96724e`。

## SG-11G8：oracle alternative-Action exposure 因果充分性 component bridge

G7 的前置 development 只作为路线筛除：独立 exploration 中的 graph-owned slow policy-gain candidate 在标准化 readout 尺度后，`2 seeds × 2 recoding` 的 post-reversal probability 仅约 `0.047～0.127`、reversal gain `0.035～0.115`，4/4 未过冻结 G4 reversal 门，因此状态为 development HOLD；没有 formal target、没有 FULL promotion，shared ninth policy-control port 不属于当前 main 能力。

G8 从未污染的 G6 main 重新开始，预注册冻结 G4 formal 8-source panel。forward 与 natural reversal 使用相同 intact RNG namespace；oracle arm 仅在 terminal policy logits 已经存在后，把 actual world Action 干预为已知 reversed-correct Action，并以该 Action 在同一 categorical logits 下的 score 提交既有 sampled-policy eligibility。hidden Thought-period Action、eligibility geometry/decay、feedback modulation、temperature、learning rate 与 `24 episodes/phase × hidden8` 均不改变；post-reversal evaluation 完全不使用 oracle。该设计是治理允许的 downstream component test，oracle 明确进入 intervention arm 的 subject path，因此不能用于证明 autonomous exposure。

formal assembled study 与冻结 G4 的 post-forward、forward gain、pre-reversed、natural post-reversal、natural reversal gain、phase-2 correct fraction 逐项最大绝对差为 `0.0`。预注册完整 source qualification=`7/8`；oracle scheme gate=`16/16`。oracle post-reversal probability 范围 `0.8242077688024949～0.9241297606982952`，reversal gain=`0.6929515967461812～0.9154112576337126`；oracle phase 中 intervention 前的 ordinary terminal correct fraction=`0.4097222222222222～0.6284722222222222`。natural post-reversal 仍仅为 `0.0028903897029702997～0.4169141948654342`。唯一未通过完整 source gate 的 seed `279780215` 是其 `MOVE_RESOURCE↔MOVE_SOCIAL` forward source health 低于冻结门；该 scheme 的 oracle post-reversal=`0.91529312799` / gain=`0.69295159675` 本身仍通过。

正式状态冻结为 `QUALIFIED-ORACLE-EXPOSURE-SUFFICIENCY-COMPONENT-BRIDGE-NOT-AUTONOMOUS-EXPOSURE`。合法结论是：**在 unchanged hidden-history interference 与 unchanged downstream learning loop 下，提供有效 alternative-Action exposure 足以在冻结 G4 horizon 内使 learned natural policy 适应 reversal；因此 exposure 是 causal gating bottleneck 的 component 级证据，而不只是 G6 的描述性相关。** G8 不证明主体能自主发现/强制 reversed-correct Action，不授权 oracle、correct-Action selector、fixed epsilon、固定提高 temperature 或 forced exploration；也不说明 hidden-history interference 已解决。下一门应寻找 task-agnostic endogenous alternative-Action exposure substrate，并与 temporal-credit 候选继续分开。

- canonical study SHA-256：`5bc859588d3c28a10fe9a3ab12a8c939aa4b4c73939d4c52602dc7634499a312`；
- assembled study file SHA-256：`1f7165903c7dbda46bc96a4a3ac4838e6836c1414970db77d0c3fd36d765fbe9`；
- assessment SHA-256：`3d07f39c65effc058416e93d68a52147464fa690e35a835aff1239e1c7206441`；
- target SHA-256：`a1fdd3c1f26f8bc6d498c8e5e8bcdbd360563e05f17f700c2a01b2d47bdc1fb0`。


## SG-12：global mean modulation ownership coupling minimal diagnostic

在 G8 之后的 development triage 中，G9 dense consequential exposure、G10 Action-conditioned transition learning 与 G11 adverse self-inhibition component 都没有形成可晋升 autonomous exposure；其中 G11 的 capacity-matched control 进一步暴露：仅增加不接 Action output 的计算节点也会改变现有 feedback learning。SG-12 因此不再测试新的 exposure mechanism，而是独立验证当前 fixed global modulation baseline 的 ownership。

minimal diagnostic 两臂使用相同 runtime/config capacity、相同 G4 graph Action path、相同 ordinary categorical policy draw 与相同 prior sampled-policy eligibility。objective event 的所有 outcome fact delta **精确为 0**。augmented arm 唯一增加 8 个 own-Action one-hot reader（一 Action 一 node）；这些 node 没有 output port、没有 local plasticity、没有 edge 接入 Action logits。decision tick 尚无 prior feedback，因此两臂 initial logits 与 sampled Actions exact-match。

下一 feedback tick：

- value-feedback-only control：`feedback_routed_rows=0/8`，modulation abs mean=`0.0`，updated edges=`0`，learned-edge delta L1=`0.0`；
- 8-Action-reader augmented：`feedback_routed_rows=8/8`，modulation abs mean=`0.1666666716337204`，updated edges=`16`，learned-edge delta L1=`0.10000000149011612`；
- augmented 第一行共有 `12` expressed nodes，state sum=`2.0`：一个 own-Action one-hot reader state=`1`，另一个既有普通 graph carrier state=`1`。一旦 Action reader 使 feedback route 成立，当前 owner 会把**所有 expressed state** 一起取 mean，因此非价值 carrier/computation state 也进入 modulation。

正式诊断状态冻结为 `QUALIFIED-GLOBAL-MEAN-MODULATION-OWNERSHIP-COUPLING`。它不推翻 G0～G8 在 fixed-mean baseline 下已经冻结的能力证据；它资格化的是新的 architecture issue：`feedback routing`、一般 graph computation 与 `value modulation readout` 当前没有 owner 隔离。下一合法动作是单独比较 fixed mean compatibility schema 与 graph-owned objective-fact causal/value readout；不得借此同时改 policy exposure、temporal eligibility、learning rate 或历史 selector。

- result file SHA-256：`fe3598dc8ed7d159eb1fe1ebd66869284d4c2ac9fcd6d2a836df1d77ac22ab36`。


## SG-12A：fact-causal modulation readout architecture control

SG-12A 只改变 feedback plasticity 的 modulation readout owner，不改变 categorical policy、Action exposure、sampled-policy eligibility、temporal basis、learning rate 或历史 selector。历史 `mean-expressed-v1` 保持默认并从 canonical config identity 中按旧默认剥离；新 `non-action-feedback-causal-subgraph-mean-v1` 为显式 opt-in shared schema。新 schema 只允许当前 tick 实际非零的基础 Objective-Fact feedback path 建立 causal root，并沿 zero-delay、nonzero-gate graph path扩展 readout mask；own-Action one-hot 不能单独建 root，interaction-event 扩展 carrier 当前也不自动取得该权限。

component control 使用相同 graph capacity、相同 Action readers、相同 prior sampled-policy eligibility 和 exact-match initial policy decision。五个 arm 的关键结果：

- legacy mean + zero Objective-Fact：`8/8 routed`，modulation mean=`+0.1666666716337204`，16 edge updates，learned-edge delta L1=`0.1375000006519258`；
- fact-causal + zero Objective-Fact：`0/8 routed`，modulation=`0`，update=`0`；
- fact-causal + positive Objective-Fact / graph feedback gate `+8`：`8/8 routed`，modulation mean=`+4.0`，learned-edge delta L1=`2.4500000923871994`；
- fact-causal + negative Objective-Fact / graph feedback gate `+8`：`8/8 routed`，modulation mean=`-4.0`，learned-edge delta L1=`2.4500000923871994`；
- fact-causal + **同一 positive Objective-Fact** / graph feedback gate 从 `+8` 反转为 `-8`：modulation mean=`-4.0`。

正式 component 状态为 `QUALIFIED-FACT-CAUSAL-MODULATION-READOUT-CONTROL`。合法结论是：**modulation routing 可以与 Action-only graph state 隔离，同时 Objective-Fact 仍只作为 causal root；其 value sign 由普通 Subject Graph routing/gate/operator 解释，而不是由 Objective-Fact 自身直接充当 reward sign。** 该结论不资格 autonomous evolved value readout，也不说明 SG-11 exposure 已解决；shared runtime/config semantics 随后已完成 bounded FULL：core suite `15/15` batch 全部通过，`complete=true && passed=true`；独立 promotion tree 与 exploration tree 一致，并以 `--ff-only` 晋升 main。因此该 readout 现为当前可用的显式 opt-in architecture control，同时 legacy `mean-expressed-v1` 继续保持默认兼容。

- result file SHA-256：`ecbeab52fa88dc392212177b7d69bb9c1ce0f2afcb96fe035f61d41c685d502e`。


## SG-12B：fact-causal descendant ownership minimal diagnostic

SG-12A 晋升后，G13 从 clean main 重新实现 controlled value-conditioned lose-shift component；它没有复用 G11 HOLD 源码。capacity-matched response control 在 treatment 尚未启用前 post-forward 已降到 `0.009307159885961258`，因此按 development stop rule 直接 HOLD，没有运行 treatment，也没有调整 circuit geometry。这个结果提示：SG-12A 虽然阻断了 zero-fact Action-only state，但 fact-driven downstream computation 仍可能改变 modulation mean。

SG-12B 因此只做最小 ownership diagnostic：两臂使用完全相同的 `+1` Objective-Fact、G4 `+8` value-interpretation gate、初始 logits、sampled Actions、policy eligibility 与 Action output path。实验臂唯一增加一个 output-disconnected、non-plastic、zero-delay `mirror=-fact_interpretation` node。

结果：

- initial logits / sampled Actions：exact match；
- fact-root-only control：`8/8 routed`，modulation mean=`+4.0`，updated edges=`16`，learned-edge delta L1=`2.500000089406967`；
- output-disconnected mirror：`8/8 routed`，modulation mean=`0.0`，updated edges=`0`，learned-edge delta L1=`0.0`。

正式状态冻结为 `QUALIFIED-FACT-CAUSAL-DESCENDANT-OWNERSHIP-COUPLING`。合法结论是：**SG-12A 的 causal-root gate 是必要但不充分的 ownership separation；只要 readout 仍对全部 zero-delay fact descendants 求 mean，普通 downstream graph computation 即使不接 Action output、不可塑，也能改变 lifetime value modulation/write。** 该结果不授权 root-only/latest selector；下一 architecture candidate 必须让 modulation readout 本身成为 Subject Graph 可拥有的明确 substrate，同时保留 Objective-Fact 只是客观 causal input 的边界。

- result file SHA-256：`169bc5db1c58e0b286826cf44803111410a1881930468382a9c3f3870c09312e`。


## SG-12C：graph-owned modulation readout substrate control

SG-12C 只改变 modulation readout ownership，不改变 categorical policy、Action exposure、sampled-policy eligibility、temporal basis、learning rate、Objective-Fact 定义或历史 selector。新增 `node_modulation_gate` 作为普通 Subject Graph 节点结构字段：默认 `0`、随 structural inheritance 复制，并可由 generic topology birth mutation 产生/改变。SG-12A 的基础 Objective-Fact causal-root / zero-delay causal mask 保持不变；新 readout 只对 causal mask 内非零 owner gate 做 `Σ(gate·state)/Σ|gate|`。

component control 的 initial logits / sampled Actions 全部 exact-match。关键结果：legacy zero-fact Action readers 仍产生 modulation mean=`0.1666666716337204` 与 lifetime write；SG-12A 与 SG-12C 的 zero-fact arm 均严格 modulation/update=`0`。同一 +fact 下，graph-owned root-only arm modulation=`+4.0`、updated edges=`16`、learned-edge delta L1=`2.550000086426735`；增加 SG-12B 的 `mirror=-fact` descendant 且 mirror readout gate=`0` 时三项数值与 root-only **完全相同**；仅把 mirror readout gate 改为 `1` 后 modulation=`0`、update=`0`。negative fact、同一 positive fact + 反向 graph feedback gate、同一 positive fact + 反向 readout gate 三种 arm 的 modulation 均为 `-4.0`。

shared storage/config/lifecycle/runtime 变更随后通过 bounded FULL：`16/16` core batches，`complete=true && passed=true`，source fingerprint=`64eced384e84c491079b4d288f2de74dd5a9472ca8cafa2163b03547ed8327c1`。因此 `fact-causal-node-gated-readout-v1` 可作为显式 opt-in architecture control；这仍不证明 evolved value interpretation 或 autonomous exposure。

component 状态冻结为 `QUALIFIED-GRAPH-OWNED-MODULATION-READOUT-SUBSTRATE-CONTROL`。合法结论是：**Subject Graph 可以用可遗传/可变的节点结构 gate 显式拥有 modulation readout，而不让每个 fact-causal downstream computation 自动成为 co-owner；Objective-Fact 仍只是 causal input，value sign 仍由 graph structure 决定。** 该结论不证明 evolution 已选择有效 readout，不资格 autonomous value/exposure；shared runtime/config/storage/lifecycle change 仍需 bounded FULL 后才可成为当前可用 architecture control。

- result file SHA-256：`e240955d14bf90ce32e2dd181c715b733103bc20e43394d5db9648c4eac21d18`。

## SG-13：retained-state 可演化参数 owner component

SG-11G14～G20 对 post-SG-12C reversal 的多条局部路线继续给出 negative/partial：output-gate lifetime plasticity、binary affordance、effect-bearing eligibility ownership 未恢复 reversal；SG-12C lose-shift 与 existing fast temporal basis 各自只有部分改善，2×2 joint component 反而出现非加性/拮抗。因此不再继续调 exposure scale、temporal mix、decay 或 terminal ownership。重新审查统一 Subject Graph capability inventory 后发现一个更上游的真实 substrate 缺口：runtime/storage 已支持 retained operator 与 `node_retention`，但 generic topology birth evolution 过去没有 `node_retention` mutation owner，零 retention 谱系无法自然产生非零 retained-state coefficient。

SG-13 只补该 role-neutral owner。确定性 component 中，zero-mutation control child retention=`0.0`，tick1 输入后 node state=`1.0`，下一 zero-input tick state=`0.0`；相同 parent/child identity 的 opt-in retention mutation 得到 child retention=`0.25`，下一 zero-input tick state=`0.25`。`node_retention` 本来就是 structural field，零 mutation 时非零 retention 精确遗传；mutation accounting=`1`，不读取 Action、feedback、value、outcome 或 node role。旧配置在新字段默认关闭时 canonical identity 不变。

正式机制状态为 `QUALIFIED-RETENTION-EVOLVABILITY-SUBSTRATE-COMPONENT`。shared config/lifecycle 变更已完成 bounded FULL `16/16`（`complete=true && passed=true`），因此该 role-neutral evolvability owner 现在可作为当前通用 substrate；该结果只资格化“统一 Subject Graph 的 retained-state 参数现在能由 generic birth evolution 产生 standing variation”，不证明 retained memory 已解决 G4 reversal，也不授权手工 retention、episode reset 变更或 task-specific memory circuit。下一门先做 G4 episode boundary / retained-state continuity 的 task-identifiability control。

## SG-13A：G4 retained-state cut task-identifiability diagnostic

SG-13A 不改变生产 runtime，只审计历史 G4 fixture 是否实际允许 retained-state temporal computation。冻结 G4 graph 的 expressed node=`4`，其中 retained operator=`0`、nonzero retention=`0`；G4 继承的 G0 `_run_tick()` 又在每个 ordinary activation 前显式清零 `storage.node_state`，terminal decision 前同样清零。

确定性 probe 使用 output-disconnected、non-feedback、non-modulation-owner 的 `OP_RETAINED_LINEAR` node，retention=`0.5`。历史 helper 下 tick1 input=`1` 得 state=`1.0`，tick2 zero input 得 `0.0`；完全相同 policy/eligibility/objective-event transaction、只省略 per-tick state clear 时，tick2 state=`0.5`。另一个 audit 表明 `_reset_episode_transients()` 前后 latest settled Action ID 与 Objective-Fact exact-match，因此不能把 G4 描述成擦除所有跨 episode feedback。

正式状态为 `QUALIFIED-G4-RETAINED-STATE-CUT-IDENTIFIABILITY-BOUNDARY`。合法结论仅为：G4 reversal negative 没有测试 graph-retained state，不能外推为 retained-state reversal failure。它不证明 retained state 能解决 reversal，也不授权手填 retention、correct Action、phase 或 terminal/latest selector。下一门做 retained-state continuity behavioral control。

## SG-14：multi-fact graph-owned value-readout selection

SG-14 回到 value-system formation 主线，并显式把“反馈 learner 是否健康”与“value interpretation 是否已被 selection 塑造”分开。四臂使用相同 static material/lifecycle fixture 与 SG-12C `fact-causal-node-gated-readout-v1`：`controlled-value-intact` / `controlled-value-write-cut` 预设 resource0/resource3 的正 readout gate，只作诊断中间件；`de-novo-intact` / `de-novo-write-cut` 的三个 `node_modulation_gate` founder 全为 `0`，唯一非零 readout source 是 ordinary generic topology birth mutation。固定 `node_feedback_gate=+8` 仅作 Objective-Fact 信号尺度，不承担 value sign；Objective-Fact、observer、correct Action、scalar reward 均不写入 value authority。

8-source formal target 在两个 development seed 之后冻结且不复用 development seed。controlled-value health=`8/8`：intact 相对 write-cut 的 HARVEST attempt ratio=`5.5346～6.3709`，intact final HARVEST learned bias=`1.7589～1.8685`，write-cut learned bias 全为 `0`。因此 richer multi-fact graph 上 existing feedback ingress / eligibility / modulation / lifetime write 链本身健康。

de-novo selection 也为 `8/8`：resource0/resource3 useful-readout neutral-parent mutation supply 的 positive fraction=`0.3333～0.5500`，final surviving nonzero useful-score positive fraction=`0.8889～1.0000`，positive enrichment=`+0.4343～+0.5952`；相对 matched write-cut 的 learning-specific enrichment gap=`+0.4167～+0.6227`。positive-useful survivors 的 HARVEST learned bias=`1.7103～2.3194`。一个独立 observer-only audit 对 `18,398` 个 feedback carrier observation 检查 information-store distractor fact，nonzero count=`0`、max abs=`0.0`；formal 中 distractor readout 的 survivor sign 不作为资格门，也没有跨 source 的一致正向定向。

正式状态冻结为 `QUALIFIED-DE-NOVO-MULTIFACT-GRAPH-OWNED-VALUE-READOUT-SELECTION`。该结果资格化的不是“完整价值体系已经完成”，而是：相对 G3 的单一 feedback-gate sign，Subject Graph 已能让多个候选 Objective-Fact readout ownership 的有用方向从 neutral founder 经 ordinary birth mutation → graph-native lifetime learning → lifecycle selection 成形。当前两个有用 fact 仍来自同一 static HARVEST opportunity，因此不资格 context-generalized value、autonomous attribution、general RL 或 learning-rule evolution。下一门应把 selection pressure 扩到可区分 context / opportunity consequence，同时继续保留 controlled-value middleware 作为后半 feedback-learning 的诊断夹具，而不得把它当最终 value authority。

- study report SHA-256：`a2c72f44b775d673162467cc04ac88761b22fbbc51f7fa242c2df7bb40d205c0`；
- assessment SHA-256：`af2c9c74d459c4e66ac2bc3ea9aebcd0fe48a771a3118cad2fea997539513c05`；
- distractor audit SHA-256：`1637596e4a7c1911019aeea5a8a521add6664c59a22aef93c38daf8c7093a3e9`；
- target SHA-256：`917d45db28dc7b615fbee1ff83e8165d1f7bec03ecab640c575c783c1f5af97e`。

## SG-15：multi-opportunity acquisition + reproduction value formation development HOLD

SG-15 从 SG-14 static HARVEST multi-fact readout 向两个 ordinary world owner 推进一步：`HARVEST` acquisition 使用 `resolution_resource_delta[0]`，被 ordinary birth allocator 接受的 `REPRODUCE` 使用其 `resolution_energy_cost` 客观事实并随后发生普通 birth commit。controlled-value middleware 只在诊断臂把 acquisition/reproduction readout gate 暂置为正；de-novo founder 三个 readout gate 全为 `0`，非零 owner/sign 仍只来自 ordinary generic topology birth mutation。information-store distractor 在四臂 observer audit 中 exact zero。

development seed `26001` 已足够触发 HOLD，不再运行第二 seed、也没有冻结 formal target。controlled intact 中 HARVEST learned bias=`+1.9428385806452368`、REPRODUCE learned bias=`+0.12796463512184103`，matched write-cut 两者均为 `0`，所以两条 feedback-learning write 均可工作；HARVEST attempts=`23701 vs 3568`（`6.6427×`），但 accepted REPRODUCE=`86 vs 83`（仅 `1.0361×`）。这说明当前随机 Action 已几乎耗尽可用 reproduction opportunity，增强 REPRODUCE preference 没有形成足够 lifecycle selection leverage。

de-novo intact 的 acquisition zero-locus mutation supply positive fraction=`0.25`、final nonzero positive fraction=`0.60`；reproduction 为 `0.6667→0.7273`。但最终 `64` 个 survivor 仅 `1` 个同时拥有 acquisition/reproduction 两个非零 readout，且 joint-positive=`0`。因此正式开发状态冻结为 `DEVELOPMENT-HOLD-REPRODUCTION-OPPORTUNITY-SELECTION-LEVERAGE-INSUFFICIENT`。该结果**不得解释为 feedback network failure 或 value formation capability failure**；下一步应先构造 ordinary reproduction opportunity，使 Action preference 对 accepted offspring / lifecycle outcome 具有实质因果杠杆，再重测 joint value-system formation。禁止通过提高 learning rate、调 readout/feedback gate、降低门槛或单纯延长 horizon 来救援。


## SG-16：seasonal reproduction opportunity leverage prerequisite

SG-16 只关闭 SG-15 的 opportunity/selection-pressure identifiability，不测试 de-novo value。study fixture 把 reproduction eligibility 设为 deterministic tick-only short season：`period=4`、`duration=1`，season fertility=`0.5`、off-season=`0`；resource0 固定 budget=`5.6/tick`，其余 resource channel 为 0。普通 policy mask、REPRODUCE resolver、birth allocator/commit、learning rate、reproduction threshold/cost 和 SG-12C readout runtime 都不变。controlled middleware 为避免 HARVEST categorical competition，只预设 reproduction readout positive；acquisition/distractor readout 在该诊断中为 0，且 middleware 永远不是 final value authority。

第一版 joint-positive middleware（seed 27001）因 HARVEST learned bias≈`+1.97` 抢占 probability mass，REPRODUCE learned bias≈`-0.019`、births=`26 vs 73`，因此标记为 rejected diagnostic design，不计科学 evidence，也没有据此调整 season period/threshold。冻结 reproduction-only diagnostic 后，development seeds 27011/27012 的 birth leverage=`1.7895× / 1.5075×`。

8-source formal target 随后冻结：required=`7/8`，每 source 要求 resource budget exact、off-season REPRODUCE attempt=0、intact reproduction learned bias `>0`、write-cut=`0`，且 accepted births 与 season-REPRODUCE attempts intact/cut 均 `>=1.25×`。正式结果 `8/8` source 全通过；birth/season-attempt leverage=`1.3472222222～2.3285714286×`，intact reproduction learned bias=`0.1196221315～0.1665345615`，write-cut 全为 `0`。

正式状态：`QUALIFIED-SEASONAL-REPRODUCTION-OPPORTUNITY-SELECTION-LEVERAGE`。该结果资格化“time-limited ordinary fertility opportunity 可让 REPRODUCE preference 实质改变 accepted offspring”，并把 SG-15 的 `1.0361×` 定位为长期开放资格窗口的 identifiability 问题；不资格 de-novo/joint/context-general value。

- target SHA-256：`9db42a84e144535d55a4a3b05940752240982f3707b706b7180a38328007dd98`；
- formal report SHA-256：`6939938f37e6c067fb678efbca15a94ca561cdccb5bf055835e37103af0df5de`；
- formal assessment SHA-256：`c5e74df189e33d064156b5edf569bf3e8abfba80e34239cfa8e7b63ef3823271`。

## SG-17：staggered joint opportunity controlled-health development HOLD

SG-17 试图在 SG-16 已资格化的短 reproduction season 上，把 acquisition 也改成 outcome-blind、非重叠的短 resource0 opportunity，再恢复 joint controlled middleware。第一版 seed `28001` 虽把 4-tick resource supply 聚合成 1-tick pulse，却遗漏 per-Action `harvest_rate` 的时间压缩，write-cut final alive=`0`；该 attempt 明确作为 fixture-throughput confound 拒绝，不用于 value-system 结论。

随后只做一次物理等价校正：resource pulse=`22.4=5.6×4`，窗口 `harvest_rate=1.2=0.3×4`，保持 4-tick cycle 的资源供给和单个成功 HARVEST throughput 同量纲；learning rate、readout gate、reproduction season/threshold/cost 与 horizon 均不改。seed `28011` 的 joint controlled intact 中 HARVEST learned bias=`+2.0000701451`、REPRODUCE learned bias=`+0.0110412414`，write-cut 两者为 `0`，因此 feedback write 本身仍健康；acquisition-window HARVEST success=`4135 vs 728`，但 accepted births=`43 vs 134`。强 acquisition lifetime bias 在 reproduction season 仍占据 categorical probability mass，导致两个不同机会不能由 context-global Action bias 同时健康表达。

因此冻结 `DEVELOPMENT-HOLD-JOINT-CONTROLLED-CONTEXT-COUPLING-UNIDENTIFIABLE`；de-novo arms **未运行**、formal target **未冻结**。合法下一步不是再调 opportunity/value/learning 参数，而是先验证仓库已有 `local-resource-ratio-0`、`body-fertility` objective input port + ordinary graph edge plasticity 能否形成 context-conditioned HARVEST/REPRODUCE coupling。只有 controlled context-specific learner 过门后，才恢复 neutral-founder joint value selection。

## SG-18：context-conditioned joint opportunity learning prerequisite

SG-17 已把多机会 controlled failure 收窄到 context-global Action bias：两条 value write 均工作，但强 acquisition bias 在 reproduction season 继续抢占 categorical probability mass。SG-18 不新增 runtime，而复用现有 Subject Graph objective input 与 edge plasticity：`local-resource-ratio-0 → learnable edge → HARVEST`，`body-fertility → learnable edge → REPRODUCE`。两条 edge 使用普通 sampled-policy eligibility / lifetime learned forward-gate delta；context 为 0 时对应 edge 没有当前行为贡献。acquisition/reproduction fixed-positive graph-owned readout 仍只作 controlled middleware。

生态 fixture 沿用 SG-17 corrected staggered opportunity：reproduction=`period 4 / offset 0 / duration 1`，acquisition=`period 4 / offset 2 / duration 1`；resource0 pulse=`22.4=5.6×4`，acquisition-window `harvest_rate=1.2=0.3×4`，保持 4-tick cycle 的供给与 per-Action throughput 同量纲。development seeds `28111/28112` 均通过事前门，随后冻结 8 个全新 formal seeds 与 required=`7/8`、两类 objective leverage 均 `>=1.25×` 的资格，不再调参数。

formal `8/8` 通过：acquisition-window HARVEST success intact/cut=`7.6555～9.3745×`，accepted births=`2.2541～3.3587×`；intact acquisition context-edge delta=`1.9246～2.0381`，reproduction context-edge delta=`0.3622～0.4865`，write-cut 两条 edge delta 全部 `0`。因此正式状态冻结为 `QUALIFIED-CONTEXT-CONDITIONED-JOINT-OPPORTUNITY-LEARNING-PREREQUISITE`。

合法结论仅为：**当前 Subject Graph 已有的客观 context input + ordinary edge eligibility/plasticity 足以在两个非重叠 ecological opportunity 中同时表达 lifetime preference；SG-17 的 joint failure 是 context-global parameterization 的 task-identifiability 问题，不需要新增 feedback/value runtime。** fixed-positive middleware 仍不是 final value authority；该结果不资格 neutral-founder joint value formation。下一门才恢复 graph-owned readout mutation + lifecycle selection。


## SG-19：de-novo context-conditioned joint value-system formation formal

SG-19 严格复用 SG-18 已资格化的错峰 acquisition/reproduction opportunity 与 ordinary context→Action edge learning，不改 opportunity schedule、HARVEST throughput、learning rate、feedback/readout gate。controlled-value middleware 继续只作 health diagnostic；de-novo founders 的 acquisition/reproduction/distractor `node_modulation_gate` 全为 0，非零 ownership/sign 只能由 generic role-neutral topology birth mutation产生。context edges 的 base gate=0，只有 lifetime learned forward-gate delta。

development seeds `29001/29002` 的两次 observer 增强均与原行为指标 bit-equivalent。development 显示 acquisition-positive first-locus selection 强，但 clean second-locus mutation仅 5～7 次/source，故 formal 在运行前冻结为 pooled exposure-first 资格：若 joint mutation supply不足只能判 `INCONCLUSIVE-JOINT-MUTATION-EXPOSURE`；只有 exposure 足够才判断 joint selection。formal target/source/config SHA 均在运行前冻结，8 个 formal seed 与 development 分离，32/32 arm 以显式 `--max-workers 4` resumable execution 完成。

formal 结果：controlled health=`8/8`；pooled acquisition useful-neutral mutation supply=`106`（正/负=`46/60`，positive fraction=`0.43396`），final nonzero acquisition readout=`159/167` 正，positive fraction=`0.95210`，positive enrichment=`+0.51813`；matched write-cut enrichment=`-0.15147`，learning-specific gap=`+0.66960`，因此 acquisition selection 通过。joint clean second-locus mutation supply=`34`（正/负=`16/18`，positive fraction=`0.47059`），final both-nonzero survivor=`29`、joint-positive=`11`，positive fraction=`0.37931`；write-cut final both-nonzero=`5`、joint-positive=`0`。joint exposure prereg gate通过，但 final joint-positive 相对 supply enrichment=`-0.09128`，且 joint-positive lineage sum=`7`，未过 prereg selection gate。正式状态：`NOT-QUALIFIED-JOINT-VALUE-SELECTION`。

observer-only genealogy audit 不改主体状态：positive joint-origin persistence=`9/16=0.5625`，nonpositive=`9/18=0.5`；只看 tick≤240 的 origin 为 `4/9=0.4444` vs `2/10=0.2`。这提示 positive joint mutation 可能有轻微 branch advantage，但 origin 出生时间不同且该指标未预注册，因此只能作为 root-cause supporting evidence，不能覆盖正式 negative。下一步先诊断 SG-14/19 为制造 mutation supply 使用的 every-birth `node_modulation_gate` mutation 是否形成 multi-locus mutation load；不得直接调低 mutation rate 救结果。


## SG-20：joint-value mutation-load stability formal

SG-20 直接检验 SG-19 的 every-birth modulation-gate mutation supply 是否足以持续打散已经成形的双正 value。所有 founder 固定 acquisition/reproduction readout positive、distractor zero；SG-18 context/opportunity 与 learner 不变；formal 只比较 mutation OFF、SG-19 原样 mutation ON、mutation ON + write-cut，不搜索 mutation rate/std。

8-source formal 中 mutation OFF pooled joint-positive=`1.000`；mutation ON 实际发生 652 次 useful-locus mutation，其中 300 次直接把 joint-positive parent 的 child 打成非 joint-positive，但期末 pooled joint 仍=`0.950617`，相对 OFF 仅下降 `0.049383`；write-cut pooled joint=`0.874644`。预注册 sufficient-cause gate 要求下降至少 `0.20` 且 mutation arm 期末 joint≤`0.80`，因此正式状态 `NOT-QUALIFIED-MUTATION-LOAD-AS-SUFFICIENT-CAUSE`。这排除“当前 mutation load 单独足以解释 SG-19 joint selection failure”，但不声称 mutation 完全无成本。下一步转向 reproduction 第二 locus 在 acquisition-positive 背景上的 conditional lifecycle/lineage fitness。


## SG-21：reproduction conditional lineage fitness formal

SG-21 在 mutation-off 的同一个 SG-18 world 中混合 24 个 acquisition-positive/reproduction-neutral founder 与 24 个 acquisition+reproduction joint-positive founder；observer A/B 标签仅沿真实 parent→child 传播，不进入主体。sham arm 两组都为 acquisition-positive/reproduction-neutral，并使用同 seed 的 balanced random label layout。

8-source formal 中 reproduction-positive 的 proximate birth leverage 通过：7/8 source 的 sham-corrected log birth effect 为正，mean=`+0.220998`。但 net lineage fitness 未资格：final-descendant expansion 只有 4/8 source 为正，mean corrected log expansion=`+0.095177`，未过 prereg 6/8 与 0.10 门，因此正式 `NOT-QUALIFIED-REPRODUCTION-MARGINAL-LINEAGE-FITNESS-DESPITE-BIRTH-LEVERAGE`。

冻结计数的 observer-only survival accounting 显示 mixed arm joint-positive B 相对 acquisition-only A 的 pooled birth ratio=`1.3113`、final ratio=`1.1570`、death ratio=`1.3293`；sham 对应=`1.0559/1.0507/1.0439`，sham-corrected log death effect=`+0.2417`。这支持“额外 births 被额外死亡/周转显著抵消”的定位，但不改变 formal qualification。源码审查同时确认当前 legacy reproduction parent debit=1.4、newborn endowment=0.63，且 lifetime learned context-edge delta 出生归零；下一步优先做 debit-conserved offspring-provisioning cold-start component。


## SG-22：debit-conserved newborn provisioning cold-start formal

SG-22 针对 SG-21 “更多 births 未稳定转成更多 final descendants”做受控 cold-start component，而不改 feedback/value/opportunity。legacy reproduction 的 parent debit=`1.4`、eligibility requirement=`2.8`、newborn endowment=`0.63`。`conservative-0.63` 使用 fixed conservative offspring-investment，把 investment=`0.63`、overhead=`0.77`、reserve=`1.4` 配成与 legacy 完全相同的 parent debit / eligibility / newborn endowment；`conservative-0.90` 保持 parent debit=`1.4`、eligibility=`2.8`，仅将 investment=`0.90`、overhead=`0.50`，即把原本耗散的 `0.27` 能量转给 newborn，不凭空增加世界能量、不降低亲本繁殖代价。每个 schema 都使用 SG-21 的 mixed/sham lineage competition。

两个 development seed 中 `conservative-0.63` 与 legacy 的 sham-corrected birth/final effects 逐值 exact；`conservative-0.90` 的 final-lineage log effect 相对 compatibility 增量为 `+0.06284 / +0.16840`，因此在 formal 前预注册 8 个新 seed：compatibility 必须 8/8 exact，provisioned-minus-compatibility final effect 至少6/8 source为正且均值增量≥`+0.05`。

48-arm formal 完成后 compatibility=`8/8` exact；provisioned final-lineage log effect 的 pooled mean increment=`+0.08160061066747085`，但只有 `4/8` source 为正；mean incremental birth effect=`+0.014101386154063242`。逐 source final increment=`+0.2096,+0.6552,+0.1920,+0.1421,-0.2062,-0.0130,-0.0535,-0.2734`。因此正式状态为 `NOT-QUALIFIED-PROVISIONING-SUFFICIENCY`。合法结论是：将既有耗散能量转为 newborn provisioning 在部分生态轨迹可显著改善 birth→lineage 转换，但**不是跨 source 稳定的充分原因**，不能用 development 两个正 seed 覆盖 formal negative，也不授权继续把 endowment 调高追门。下一步只允许 observer-side 比较正/负 source 的 newborn cold-start、首次 acquisition exposure、turnover/density 等既有 lifecycle owner，再决定是否存在新的可识别 substrate 缺口。

## SG-23：SG-22 cross-source newborn cold-start / survival observer attribution

SG-23 不修改任何主体/runtime/lifecycle 参数，只以 observer-only bookkeeping 重放 SG-22 已冻结 formal 中 `conservative-0.63/0.90 × mixed/sham` 的 32 个 arm。每个 audit arm 都先重建 SG-22 baseline projection；`32/32` 与 frozen arm bit-equivalent，故附加 observer 不改变主体路径。正/负 source 标签直接沿用 SG-22 formal 的四个 positive provisioning source 与四个 nonpositive source，不重新定义 outcome。

冻结 early-life 结果：所有 newborn 都出生在 `tick mod 4 = 0`，第一次 acquisition opportunity 固定在出生后 `2` tick；全部 audit arm/group 中 first-acquisition 前死亡率=`0`，出生后 8 tick 内 energy-death fraction=`0`；第一次 acquisition 前 `resource-context→HARVEST` lifetime edge delta 仍严格 `0`。但 newborn 只要在 first/second acquisition window 选择 HARVEST，physical resolution success-given-attempt=`1.0`，第二窗口 attempt fraction 与 success fraction也逐组 exact，因此早期 acquisition failure 不是 resolver/resource rejection。

跨 source 的 provisioning heterogeneity 主要在较晚阶段出现。SG-22 四个 positive source 的 sham-corrected provisioning effect 在 final newborn survival 上均值=`+0.09247`，四个 nonpositive source均值=`-0.04698`；second-acquisition success effect 均值约=`+0.02358` vs `-0.06137`。但 second-success 的逐 source 正号仅 `2/4` vs `1/4`，birth/first-acquisition population crowding 也没有稳定 `4/4 vs 0/4` 分离，因此 current observer evidence 不支持把其中任一指标晋升为单一 sufficient owner。

正式 observer 状态冻结为 `OBSERVER-ATTRIBUTION-NO-SINGLE-STABLE-EARLY-COLD-START-CAUSE`。合法结论是：**SG-22 source heterogeneity 不是由 newborn 在第一次资源窗前立即饿死、出生时相差异或 HARVEST resolver 拒绝稳定造成；non-Lamarckian edge cold-start 确实存在，但其影响主要要从第二次 acquisition 以后、较晚 cohort turnover 与 density-mediated parent/offspring competition 中继续定位。** 这不授权提高 newborn endowment、降低 maintenance、修改 learning/value/feedback 或 opportunity schedule。下一步只做 observer-first 的 age-banded cohort survival / density-competition attribution，只有出现明确 owner 缺口后才设计 component。


## SG-24：frozen SG-19 reproduction-sign origin observer audit

SG-24 不重跑世界、不修改 runtime，而是路线恢复式复用 SG-19 已冻结 `de-novo-intact` genealogy。SG-19 formal 的 pooled clean second-locus supply=`34`（`16+/18-`）确实通过原 exposure gate，但真正 `acquisition-positive-first → reproduction second-locus` origin=`33`，只分布在 `5/8` source，且同一 source 同时有 positive/negative reproduction sign 的只有 `3/8`。因此原 pooled exposure 足以回答 SG-19 的预注册 joint-positive gate，却不足以支持稳定 source-paired sign attribution。

sign-resolved pooled observer：positive origin=`15`、negative=`18`；有 final alive descendants 的 origin=`8 vs 9`，persistence=`0.5333 vs 0.5`；total final alive descendants=`10 vs 10`。positive/negative mean origin tick=`220.53 vs 216.44`、mean abs gate=`6.40 vs 6.05`，source composition 也不同，因此 pooled 微差不能解释为任一 sign advantage。observer 状态冻结为 `OBSERVER-ATTRIBUTION-INSUFFICIENT-REPRODUCTION-SIGN-RESOLUTION`。

这修正了 SG-21～23 的实验前提：在继续解释“positive reproduction value 为什么没有 stable lineage fitness”之前，必须先证明 positive 相对 neutral/negative 本身是可识别的选择方向。下一 component 使用 controlled-value middleware 的 mutation-like rare focal sign vs neutral resident；不得用等频 sign population，也不得用会同时切断 acquisition learning 的 whole-graph write-cut。

- audit SHA-256：`6b45785497af6addb09579fd540778330faab3d2f16f395f366257c53f54316e`。

## SG-30：controlled-value graph-native temporal attribution formal

SG-30 按主体图统一能力重新对齐的诊断边界，暂时用 controlled-value middleware 固定 Objective-Fact 的 value interpretation，只隔离验证归因后半链；它不把 fixed value sign 当最终 value authority。每个 episode 先后产生两个互相独立的 ThoughtEvent-mediated temporal stage（A/B），两个 cue 为 exact 2×2 balanced cross-product、普通 8-Action categorical policy 全开放。两个 stage 均已提交 sampled-policy causal eligibility 后才产生 delayed Objective-Fact；`causal_stage` 只决定哪一个已提交 stage 的 `cue × sampled-Action polarity` 产生 consequence，不进入 observation、ThoughtEvent、graph、eligibility 或 feedback carrier。A/B causal world 在**第一次 feedback 前**的 cue/Action/eligibility history 必须 exact；第一次 feedback 后允许因合法 lifetime learning 分叉。

实验没有使用 A7、ThoughtEvent causal resolver、historical selector、candidate/current-field、target binder 或 correct-Action write。两套不相交 Action recoding（`MOVE_RESOURCE/MOVE_SOCIAL`、`REST/SIGNAL`）同时资格；controls 为 identity-based strict holder derangement、zero-recall-content 与 perform-update-then-rollback retained write-cut。现有 single-latest/single-ingress recall 合同保持不变；两个 temporal locus 通过固定 episode phase 一次只开放一个普通 recall ingress，routing 在 A/B causal world 完全相同。

两个 development source 后冻结 formal 8 source 与门：每 source 的两套 recoding × A/B causal world 必须同时 causal gain≥`0.20`、attribution margin≥`0.15`、causal edge alignment≥`0.25`、`|noncausal gain|≤0.20`、holder/zero-recall `|causal gain|≤0.15`，write-cut retained gain/alignment exact zero；最终要求 `7/8` source。

formal 128/128 records 完成：16/16 source×recoding first-feedback prehistory exact；32 个 intact causal world 中 causal gain=`0.480721～0.490864`（mean=`0.485937`），noncausal gain=`-0.137991～+0.099285`（mean=`-0.013431`），attribution margin=`0.382828～0.621829`（mean=`0.499368`），causal edge alignment=`1.029177～1.314482`（mean=`1.145316`）。intact pair-Action exposure=`0.992188～0.998372`，terminal Thought recall 全部 exact expected；zero-recall 与 write-cut causal gain 32/32 exact zero。holder-shuffle overall mean causal gain=`-0.004874`，但 seed `1095288289` 的 `state-pair/stage-b`=`+0.209282`，超过冻结 ceiling，因此该 source 按预注册合同失败；其余7 source完整通过。

正式状态冻结为 `QUALIFIED-CONTROLLED-VALUE-GRAPH-NATIVE-TEMPORAL-ATTRIBUTION`。合法结论是：**在 value interpretation 已由 controlled middleware 隔离、两个 temporal graph loci 已预分离的条件下，现有 sampled-policy causal eligibility + delayed graph-owned feedback plasticity 能在没有 observer causal selector 回流的情况下，把 retained learning 稳定集中到真正决定 delayed consequence 的 early 或 late Thought-mediated stage；它不是固定 recency-only 更新。**

该结果仍不资格 arbitrary historical ThoughtEvent event-id 的自主检索/选择、未预分离 multi-history credit assignment、multi-head recall、de-novo/evolved value 或 general reinforcement learning。其项目级意义是：bounded attribution 后半链已不应继续作为 VAL-01 value-system formation negative 的默认根因；下一主线可以回到 endogenous context-value formation，只有独立新失败指向 recall/attribution capacity 时才扩展该能力。

- formal assessment SHA-256：`50de6356f0c68d940871e6c04e80be340fe955094266e0a5bf237f4e41045791`。
- formal report file SHA-256：`a9f8ffcd6e4a1143f27ff4e30b52257a21e9a4b6dc8786705e7cae5b8fe4b3db`。
