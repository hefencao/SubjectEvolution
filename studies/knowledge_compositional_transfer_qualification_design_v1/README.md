# Knowledge compositional transfer qualification — design v1

状态：**MAINLINE DESIGN COMPLETE / apparatus preflight next；不是 preregistration，不运行 fresh，不改 shared runtime。**

固定 Git 标题：

`[MAIN-EXP] knowledge: design compositional knowledge transfer qualification`

探索来源：`branch-exp/knowledge-compositional-transfer-qualification-design@229e487c`。本 mainline 单元只晋升经 v0.819 authority 重新审查后选中的职责，不 merge HOLD 分支。

## 1. 这个实验真正要证明什么

用户提出的 A/B/C、E/F/G 结构非常适合作为 Knowledge 的高层能力验收，但原始描述里至少混在一起了四个不同问题：

1. B/C 是否真的通过 lifetime experience 学到了 X/Y；
2. X/Y 是否真的通过个体间通信进入 A，而不是 A 自己在 E/F 再学一次；
3. A 是否能同时保留两个来源的知识，第二次通信不会覆盖第一次；
4. A 是否能在从未训练过的 G 中把 X 与 Y **组合到同一个世界动作**，而不是先用 X 改一点世界，再用 Y 改一点世界。

因此本设计把最终 claim 冻结为：

> **两个独立 donor cohort 各自从物理后果中获得 lifetime knowledge；receiver cohort A 只通过 ordinary horizontal communication 得到这些内容；A 能立即复用、在无 live packet 后继续保留，并在一个没有中间 world settlement 的 decision boundary 内组合两份知识，产生单独任一知识都不能产生的原子 world effect。**

这不是 Knowledge natural prevalence、fitness、Selection 或 V7 实验。

## 2. 不把 X/Y 写进 Subject 架构

X/Y 只是 study label，绝不能变成：

- `knowledge_x_port` / `knowledge_y_port`；
- `solve_G` action；
- X/Y 专用 owner、selector、reward、mutation prior；
- runtime 对 transferred payload 的“正确知识”标签。

实际通信仍必须走已经接受的 production chain：

```text
ordinary Subject Graph
→ current graph-produced 24D ThoughtToken
→ ordinary SIGNAL
→ physical SignalEvent
→ Knowledge packet receipt/storage/provenance
→ immediate epistemic ingress and/or later dedicated readback
→ same receiver Subject Graph
```

实验观察者知道哪一组隐藏 world contingency 被称为 X/Y，但主体不知道。

## 3. 用现有 parameterized SHARE 构造 E / F / G

当前 candidate ABI 已经天然拥有两个彼此独立的结构部分：

1. stable **target entity reference**；
2. 一个 **argument coordinate/value**。

`SHARE` 的 argument coordinate 已有 production 物理语义：0 是 energy，1..4 是 raw-resource channel；负 value 表示 proposer 向 target 提供。第一版不增加新的 Action。

### 3.1 E：只需要 X

E 中 target 不具有歧义：只有一个合法/可见目标。

隐藏 contingency `X` 决定当前问题需要哪个 raw-resource coordinate（以及预先冻结的 amount/sign）。B 只能通过 ordinary physical outcome 逐步学出这个选择；环境不向 SubjectVM 输入“正确 resource”标签。

B 完成固定 training horizon 后，用**不会写回 donor 的 held-out one-shot clone**验证：第一 eligible SHARE 是否选中 X 对应 resource argument。

因此 E 测的是：

```text
cue / experienced consequence → X → resource argument
```

而不是 target selection。

### 3.2 F：只需要 Y

F 固定 resource coordinate/amount，不形成 resource 歧义；同时存在多个当前 target role/entity。

隐藏 contingency `Y` 决定哪个 target role 才是当前正确 receiver。C 只能由 ordinary physical outcome学习这个映射。

held-out one-shot clone 验证 C 的第一 eligible SHARE 是否引用 Y 对应的当前 target。G 中应允许 entity ID/position 与 F 不同，只保留可观察 role cue，避免 Y 退化成记住一个稳定 dense row/entity ID。

因此 F 测的是：

```text
cue / experienced consequence → Y → current target reference
```

### 3.3 G：必须在一个 ActionEvent 内同时有 X 与 Y

G 同时引入 resource 与 target 歧义。唯一能产生 `G_progress > 0` 的动作是：

```text
SHARE(
    target = Y(current cue),
    resource_argument = X(current cue)
)
```

而且 **target 与 argument 必须来自同一个 world action event**。

G 的物理 fixture必须在 mechanical preflight 中证明：

- target 正确、resource 错误 → `G_progress = 0`；
- resource 正确、target 错误 → `G_progress = 0`；
- target 缺失 → `0`；
- resource argument 缺失/legacy energy SHARE → `0`；
- 两者都正确 → settled raw-resource amount 才可能 `>0`。

最简单的物理构造是：A 对四个 raw channel都有相同可用 stock；只有正确 target 在正确 channel 有 room，正确 target 的其它 channel、其它 target 的所有 G-counted channel 都没有 room，并且这些 hidden room facts不能直接成为“答案输入”。这样 wrong pair 由普通 SHARE capacity settlement自然得到0，而不是额外写一个 `if X and Y: reward`。

## 4. 为什么 G 不会退化成“先 X 后 Y”

这是整个设计最重要的约束。

每个 G readout **只允许一个 world action**。A 可以进行现有 bounded internal cognition/readback；v0.640 已有最多两个 readback transition，允许内部先召回/处理 X、再召回/处理 Y，但：

```text
world activation
→ internal cognition/readback 1
→ internal cognition/readback 2
→ one final world action
```

中间：

- world settlement = 0；
- G progress = 0；
- 不执行第二个 world action；
- 不把失败动作后的状态带入下一次尝试。

多次 G trial 用**同一个 post-transfer A 状态的独立 exact clones**，每个 clone只做一次 first-action readout。因此不存在：

```text
X action → 世界推进一半 → 下一tick Y action → 完成
```

内部多步思考允许，外部连续解题明确禁止。

## 5. A 的 authoritative state 绝不能被 E/F/G readout继续训练

A 主状态只承担两件事：

1. 接收 B/C communication；
2. 在 communication 之间按预注册 washout 自然推进/保存自身状态。

它**不直接进入 E、F、G readout**。

所有“立即能否使用”“是否仍保留”“是否能组合”的检测，都从当时 A 的 exact state clone 分支：

- readout clone关闭 learning write；
- readout consequence不回写 A；
- E/F readout不会帮助 A 学 X/Y；
- G trial之间互不继承失败/成功状态。

否则第二阶段成功可能只是 A 在第一阶段测试时自己又训练了一遍。

## 6. 两次通信的顺序必须 counterbalance

至少同时冻结：

- `X_THEN_Y`：B↔A 后 C↔A；
- `Y_THEN_X`：C↔A 后 B↔A。

最终必须分别报告，不能只看 pooled positive。

如果只有最后收到的知识能用，说明更像 recency/overwrite，而不是 A 同时拥有 X 与 Y。

## 7. communication 的核心因果对照：切 content，不切 packet physics

对每个 transfer order 都构造四个 exact-clone receiver 分支：

| arm | B→A X content | C→A Y content |
|---|---:|---:|
| `XY` | intact | intact |
| `X0Y` | cut | intact |
| `XY0` | intact | cut |
| `X0Y0` | cut | cut |

cut复用此前 natural-horizontal content estimand的原则：只中和指定 donor-origin transfer window 的24D ThoughtToken payload；尽量保持：

- ordinary SIGNAL / ActionEvent；
- packet present；
- payload长度/带宽级别；
- sender debit；
- physical delivery；
- receiver admission cost；
- 合法的 provenance。

不能人为保持 receiver-local payload digest/content ID相同，因为它本来就由content决定；readback winner与后续neural state也允许按因果链自然分叉。

这四臂同时给出：

- `XY`：两份信息都有；
- `XY0`：只有 X content；
- `X0Y`：只有 Y content；
- `X0Y0`：只有 packet physics，没有两份有效 content。

## 8. donor 必须先证明“学到了”，但不能 run-until-positive

B/C training horizon固定，不能看到结果后继续训练直到通过。

每个 world replicate均保留 source-absent 结果：

- B 没形成 X competence → `D0`；
- C 没形成 Y competence → `D0`；
- donor学会了但没有 nonzero token/SIGNAL → `D1`；
- packet没到 → `T0`。

不能丢掉这些world再补seed。

“donor learned”至少需要 donor-only held-out first-action clone，并有 pretraining 或 learning-write-cut control。这样 B/C 的正确行为不能只是初始 genotype 本来就会。

第一版建议 A/B/C 从 matched genotype/SubjectGraph capability基线出发，实验期不 reproduction，以隔离 lifetime discovery reuse。以后再另做 heterogeneous donor/generalization；不能在第一版同时把 cross-genotype representation compatibility也混进来。

## 9. 三层 receiver qualification

### T-X / T-Y：即时传播

X transfer 后立刻从 A exact clone进入 E；Y transfer 后立刻进入 F。

“立即”定义为：**看到 readout context 后的第一 eligible world decision，在任何 E/F outcome feedback 或 learning write 之前。**

比较：

- X-intact vs X-content-cut；
- Y-intact vs Y-content-cut。

packet presence本身不能算知识传播成功。

### R-XY：双知识保留

两次 transfer都结束后：

1. donor离开；
2. 等到没有 live packet ingress；
3. 从同一个 authoritative A state分别 clone 到 E 和 F；
4. 两个 readout都必须仍显示对应知识的 first-action作用。

这一步把“不会组合”和“第一份知识已被第二次通信覆盖/遗忘”分开。

### C-XY：严格组合

只有通过 donor source、T-X/T-Y、R-XY 后，G positive才解释为组合证据。

G primary不是“最终几tick solved”，而是：

> **post-transfer/post-washout A 的 first world action，在同一个 ActionEvent 中产生正确 target reference + 正确 raw-resource argument，并由普通 SHARE settlement产生正的 G raw-resource progress。**

## 10. G 还要有 candidate-level atomic cut

即使 `XY` arm自然产生一个正确 G action，也要从**同一个 pre-settlement state/candidate**做只读/clone counterfactual：

- intact；
- 只切 X argument，保留 Y target；
- 只切 Y target，保留 X argument；
- 两者都切。

机械前置要求后三者 `G_progress == 0`。

这证明 G 的 world physics确实是AND，而不是 assessor事后把两个独立效果相加。

注意：这个 candidate cut只证明 **G物理组合性**。X/Y知识内容的因果性仍由前面的 transfer-content四臂负责，两类cut不能互相替代。

## 11. 最终结果不要压成一个“PASS/FAIL”

建议保留分层分类：

1. `D0_DONOR_X_OR_Y_NOT_LEARNED`；
2. `D1_DONOR_LEARNED_BUT_NO_TRANSFERABLE_CONTENT_OR_SIGNAL`；
3. `T0_PACKET_OR_RECEIPT_ABSENT`；
4. `T1_CONTENT_RECEIVED_BUT_NO_IMMEDIATE_REUSE`；
5. `R0_IMMEDIATE_REUSE_BUT_DUAL_RETENTION_FAILS`；
6. `C0_DUAL_RETENTION_PRESENT_BUT_G_COMPOSITION_FAILS`；
7. `C1_G_ASSAY_INVALID_IF_PARTIAL_OR_MULTI_WORLD_ACTION_PROGRESS_EXISTS`；
8. `QUALIFIED_END_TO_END_COMPOSITIONAL_TRANSFER`。

这样 G negative不会把“donor根本没教出去”“A忘了X”“A不会组合”混成同一种失败。

## 12. 统计与独立单位

第一候选形状可以是32个独立 cohort-world replicate，每个world内 A/B/C各8个主体；但**独立科学单位始终是完整world replicate，不是8个A成员，也不是8个transfer branch**。具体panel size与support gate必须在未来 nonfresh apparatus/prevalence信息出来后 preregister，不能因为想看到 positive 再调。

32-world候选采用完整平衡：四种 raw-resource X × 四种 target-role Y × 两个独立 replicate block = 32。**两种 transfer order 不再当成额外独立world因子**；每个world都从同一个 post-training checkpoint 内部 exact-clone出 `X_THEN_Y` 与 `Y_THEN_X`，再各自做四种content cut，因此order是paired control。这样不会把同一world的counterfactual branch伪装成独立n。

G用此前从未共同出现过的 X×Y 接受组合；任何主体在G前都没有见过joint-X/Y问题。G 新的是 **X×Y binding**，而不是要求 A 同时学一个第三套 G rule。

## 13. 当前架构与这个实验的关系

这个设计刻意最大化复用：

- sender：现有 graph-produced ThoughtToken；
- transport：现有 SIGNAL / physical SignalEvent / Knowledge packet；
- immediate receiver：现有25D epistemic ingress；
- persistence：现有 receiver-local learned Subject Graph state 与 KnowledgeArena + ThoughtTokenPayloadStore 都可成为合法carrier；
- later retrieval：v0.640 已FULL接受但default-off的 dedicated epistemic readback可以参与，但**不是 qualification 必须经过的唯一机制**；
- composition output：现有 parameterized SHARE 的 target reference + one argument；
- internal multi-step：现有 bounded cognition scheduler。

因此如果以后为了让本实验通过而提出 `X/Y binder`、`G operator`、特殊知识action或固定semantic packet，那基本就是路线漂移。

v0.819 已正式关闭 generic cognition 作为当前 Knowledge 前置 blocker，因此本设计不再等待新的 generic cohistory/drive panel。**但它仍不能直接进入 fresh execution**：v0.820 只关闭能力协议与现有-owner world conjunction，clone/readout isolation、packet-content cut、同A双持久化、retrieval opportunity 与 pre-action hidden-pair aliasing仍必须先由下一 nonfresh apparatus preflight关闭。

## 14. mainline design完成后，下一步仍不是fresh panel

首先做：

`PREFLIGHT_UNIFIED_SUBJECT_GRAPH_COMPOSITIONAL_KNOWLEDGE_TRANSFER_APPARATUS`

只需 zero-Simulation/source-first + nonfresh mechanical preflight，至少关闭：

1. A/B/C phase handoff与exact clone是否不丢 learned delta / Knowledge copy / provenance；
2. transfer content cut是否保持packet physics并只切指定donor-origin window；
3. authoritative A是否绝不被readout写回；
4. G ordinary SHARE fixture是否对 target-only/resource-only/missing-component **exact zero progress**；
5. max2 internal cognition期间是否确实0 world settlement；
6. first-action readout能否在不引入新subject semantics的情况下记录target+argument+settlement；
7. 固定training/communication horizon与source-absent typed outcome；
8. 然后才冻结fresh identities、panel规模和解释门。

## 15. Source audit：G 不需要新增 resolver

对当前 `src/se/runtime/share_settlement.py` 的 production parameterized `SHARE` 重新审查后，G 的 AND 物理合同可以完全复用现有 settlement：

- parameterized raw-resource coordinate 已固定为 `1..4`；
- stable target 必须有效且 source/receiver 都存活；
- 实际 raw transfer 同时受 source available 与 receiver room 限制；
- 缺失/非法 argument 不产生 parameterized raw-resource progress；
- capacity 为0时 settlement success为false、actual raw transfer为0。

所以 G fixture 不需要 `solve_G`、额外 reward 或新的 task resolver。最干净的构造是：A 在四个raw channel上持有**完全相同的正stock**，四个候选target在动作前保持可见事实对称；环境内部只有一个4×4 receiver-room矩阵，唯一 `(Y target, X resource)` 单元有正room，其余15个单元exact zero。最终 `G_progress`只读取普通 `SHARE` commit 的 raw-resource settlement。不能用“A恰好只有X资源”来编码答案，因为A自己的resource store是可见输入，会直接泄露X。

这项 source feasibility 只说明实验**可以**用现有 world semantics 构造；仍必须在未来 nonfresh mechanical preflight 中同时证明：四个 candidate component cut 的 exact-zero 性质，以及**改变隐藏 `(Y,X)` 单元时 A 的完整 pre-action observation / SubjectVM input / candidate residual保持不可辨识**。否则G可以现场读答案，不具备知识组合解释。

## 16. E / F / G 的统一数学结构：一行、一列、一个外积

为了避免 G 偷偷变成第三套任务，三种环境使用同一个二维动作空间：

```text
rows    = 4 个 target roles
columns = 4 个 raw-resource arguments
```

E 只训练列知识：

```text
e_X[j] = 1 iff j == X
```

只有一个固定target，因此B学习“哪一列可产生普通SHARE物理后果”。

F 只训练行知识：

```text
e_Y[i] = 1 iff i == Y
```

resource argument固定，因此C学习“哪一行/role可产生普通SHARE物理后果”。F与G之间必须更换具体entity ID/位置，只保留role cue，避免Y退化成记一个stable entity。

G 则严格定义为：

```text
M_G[i,j] = e_Y[i] * e_X[j]
          = e_Y ⊗ e_X
```

所以16个pair里只有 `(Y,X)` 一个正单元。没有额外的G规则，也没有“先X推进一半、再Y推进一半”的状态。

这里要区分两个概念：

- **物理单组件cut**：从同一个正确candidate去掉target或argument，G progress必须exact zero；
- **knowledge content X-only/Y-only arm**：A仍可能凭原有策略随机猜中缺失分量，因此不能要求每个world exact zero。它们是paired causal controls，应该看跨平衡hidden-pair的效应，而不是伪造一个“绝不随机猜中”的世界。

这既满足“单独使用X或Y没有部分进度”，又不把随机策略可能偶然发出完整pair篡改成实验失败。

## 17. 三个必须额外防住的伪阳性

### 17.1 A 本来就会

在任何transfer前，从naive A exact state分别做 E/F/G first-action clone readout。它们不写回。若A0已经稳定会解对应问题，后续positive不能自动叫知识传播。

### 17.2 G 现场把答案暴露出来

G必须做hidden-pair permutation audit：只改变内部哪个target×resource room单元为正，A在第一动作前的可见world state、SubjectVM input、candidate fact/residual等必须保持同构/不可辨识。hidden acceptance只能通过**动作后的ordinary settlement**体现。

### 17.3 八个arm各自重新训练donor

禁止。每个独立world只训练B/C一次，得到一个共同 post-training checkpoint；八个 `2 order × 4 content-cut` arm全部从这个checkpoint exact clone。否则donor学习差异会污染“通信内容”的因果比较。每个arm内部又拥有自己的authoritative A，E/F/G readout只clone本arm A，不能跨arm借状态。

## 18. Retention 的能力定义不绑定 readback 实现

R-XY真正要求的是：两次communication结束、donor离开、live packet消失以后，同一个A状态仍能分别在E/F first-action readout中复用X和Y。

它**不要求**一定观察到 dedicated reservoir readback。收到的信息可能已经通过普通lifetime learning进入Subject Graph，也可能保留在payload store后被readback，也可能由两者共同承担。readback-cut、receiver-learning-write-cut可以作为以后机制归因，但不能反过来把“知识保留”定义成某一个预选实现。

## 19. Unconditional denominator

正式结果必须保留所有前瞻冻结world：donor没学会、没发nonzero token、packet没到、A没复用、第一份知识被第二份覆盖、G没组合，都只是不同failure stage，不能从最终分母删掉。

可以另外报告：

```text
D0 -> D1 -> T -> R -> C
```

各stage conditional transition rate来定位瓶颈，但**end-to-end claim的分母始终是全部prospective cohort-world**。hidden X/Y、seed、training/communication horizon都不能因source-negative而替换。

## 20. 当前 mainline 重新采用并要求复验的 G 物理机械可行性

此前探索分支做过一次 **0 Simulation**；本 mainline design 要在当前 parent 上重新执行同一 mechanical feasibility 的 production-resolver mechanical check；它不是实验结果，只验证 G 不需要新增 world mechanism。

固定示例：

- `X = raw-resource coordinate 2`；
- `Y = target role 3`；
- A 四个 raw channel source stock完全相同且都为正；
- 4×4 target-room matrix只有 `(role3, resource2)` 一个正单元；
- parameterized `SHARE` 使用现有 signed contract，负 amount 表示 `A -> target`。

直接调用 `DeterministicActionConflictResolver` 的 production parameterized SHARE path 后：

- 16/16 pair全部机械求值；
- 唯一正pair：`target3_resource2`；
- intact raw progress：`0.5`；
- 保留X argument、删除Y target：`0`；
- 保留Y target、删除X argument：`0`；
- 两者都删除：`0`。

同时 source audit确认当前 `_stage_pre_mask_candidate_residuals()` 不读取 target receiver room，也不调用 `resource_store_capacity_and_room()`；因此至少 candidate residual 不会直接把隐藏接受单元作为答案事实送回 graph。

边界仍保持：这**不等于完整 observational aliasing 已证明**。未来 apparatus preflight仍必须对改变 hidden `(Y,X)` 后的完整 A pre-action observation / SubjectVM inputs / working-set facts / candidate residual做 exact 或 permutation-equivalent审计。

mechanical artifact：`mechanical_feasibility.json`，canonical：`331ea1513cf4615818f7d2a4872c209d20a671bedd6972af430e8c2203c1f0f5`。


## 21. v0.820 mainline refinement：不再使用 study-only portal hook

v0.819 只冻结“两个正交责任必须在一个原子 world transition 中共同满足”的抽象核。source/code audit 比较后，mainline 选择 existing parameterized `SHARE` 的 **target reference × raw-resource argument** 作为第一 realization，而不是新增 `MOVE×target` portal/task hook。原因是前者已经由 production candidate/resolver/world settlement完整拥有：隐藏 room matrix 只改变动作后的物理可结算性，不增加 `solve_G`、reward 或 task-specific resolver。

因此 X/Y 的 study label 在 v0.820 中具体化为：

- X：哪一个 role-neutral raw-resource argument 在当前任务 contingency 下可产生后果；
- Y：哪一个可观察 target role/entity relation 在当前任务 contingency 下可产生后果；
- G：同一个 `SHARE(target=Y, argument=X)` event；任何缺一个 component 的 candidate 在物理层 exact zero progress。

这只是把 v0.819 的 orthogonal composition kernel 映射到债务更低的现有 ABI，不改变“不得给主体答案”的语义边界。

## 22. persistence / retrieval / composition 必须分开

同一个 A 连续接收两份 packet 时，immediate ingress 每 tick 最多暴露一个 just-accepted token；另一份仍可进入 persistent Knowledge content owner。dedicated epistemic readback 虽已作为 default-off shared substrate FULL 接受，但其 natural request opportunity并未普遍资格化，因此 v0.820 **不把 readback 本身定义为通过条件，也不为了实验打开 task-specific query scaffold**。

正式 funnel 分成：`D → T → P → R → C`。

- `P` 先问同一个 A 是否真实持有两条 donor-origin persistent provenance；
- `R` 再问 washout 后是否存在通用 retention/retrieval opportunity，并能分别 first-action 复用 X/Y；
- 只有 `R` 成立后，G negative 才能进入 `C0 ... COMPOSITION_FAILS`。

因此“packet都到了但没有可用 retrieval opportunity”只能记为 retention/retrieval 层，不能写成“网络不会组合知识”。

下一唯一 P0：`PREFLIGHT_UNIFIED_SUBJECT_GRAPH_COMPOSITIONAL_KNOWLEDGE_TRANSFER_APPARATUS`。它仍不选 fresh、不定正式 panel support gate。
