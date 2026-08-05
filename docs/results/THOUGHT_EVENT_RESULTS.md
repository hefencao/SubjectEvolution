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
