# 当前科学问题

## 1. 职责

本文档只记录当前尚未解决的科学问题。冻结证据由 `docs/results/` 汇总；工程缺陷和发布问题不得写入此处。

## 2. 活动问题注册表

| ID | 类型 | 状态 | 问题 | 当前证据边界 |
|---|---|---|---|---|
| SG-03 | 证据语义 | BLOCKED | 在 treatment-free source 已 3/3 精确后，如何独立获得跨 source 的 matched/post-rollback recurrence 与 source-attributed expression support？ | 单一 read-only admission + exact pre-source split 已消除 role contamination；固定 32-tick window 仅 12401 完整支持，12307/12308 为 `UNRESOLVED`。禁止按本轮 source tick 或 support 结果延长窗口。 |
| SG-04 | Bootstrap 通用性 | NARROWED | 在 one-proposal/one-budget 与已资格物理 debit 下，multi-history 应在 facts 前还是 proposal 后聚合？ | 22 units/reference 已在 4/4 source 短程及 T18 三 source、480-tick turnover 中资格；equal-fact/equal-proposal 仍仅 2/4 稳健，禁止从既有 target outcome 或 demographic结果选型。 |
| SG-05 | 持续性 | BLOCKED | 临时 graph-parameter 效应能否在独立论证的决策规则下持续？ | 需要可复现下游证据和单独 keep/revert 合同。 |
| SG-06 | Topology evolution | SG06A-QUALIFIED-NEXT-FUNCTIONAL-SELECTION | role-neutral generic node/edge 结构能否从 clean graph 形成可遗传 relation-capable standing variation，并进一步在功能压力下被选择？ | SG-06A controlled source-health 3/3 通过：空图可达、八类 mutation family 有 exposure、relation/compositional structure 出现并跨代保留、bounds/cost/clone/checkpoint exact。尚未资格化 fitness selection、useful computation 或 arbitrary topology complexity；下一门需独立功能/selection 协议。 |
| SG-10 | 思维链长程有效性 | QUALIFIED-BOUNDED | ordered self-consistent ThoughtEvent continuity 是否在 delayed task 中产生超出物理成本且可独立复现的1920-tick效应？ | 已在独立新seed `14301～14306`、256-founder、16×16 reservoir面板中复现：support最低12≥8，四个480-tick block全部通过，reactive/delayed validity 30/30，六source task-integrity consequence通过。结论仅限无communication、单cue delayed contingency与五注册controls；不授权人口/资源普遍优势、fitness、自然选择、语言或runtime默认。通信已推进至C8阶段化role-free生态前置；不得用C8 standing variation或短暴露反推思维链普遍生态优势。 |
| SG-11 | 延迟归因→思维链层位→内生反馈学习 | AUTONOMOUS-ATTRIBUTION-OPEN / R13-GROUND-TRUTH-MANIFEST-QUALIFIED | 在不由 evaluator 替主体选择 causal locus、不预设 reward/value/action 好坏的条件下，反馈网络能否从完整 Action/ThoughtEvent 历史中内生形成 credit，并与 objective ground truth 对齐后改变物理行为？ | R9～R13 保留为 objective ground-truth/reachability/physical-manifestation 证据：若正确 locus 已知，链条可到 ordinary Action/custody behavior；不得再称 autonomous attribution。A7 relation/time binder、Stage-3B cosine/latest association、Stage-3C single-winner binding 与旧 SG-11 scorer/null threshold 只可作 evaluator/bootstrap，禁止成为新路线 attribution authority。当前主线已重锁为不可拆分的两路径合同：A=`催化选择→反馈网络→action/state/event反馈→内生 credit/归因`；B=`response knowledge（含传播）→同一反馈网络→自身反馈校正→内生 credit/归因`。真正 ThoughtEvent candidate-space attribution 必须等待 feedback-network 孵化后再回到完整历史竞争。 |
| FB-01 | 反馈学习/演化前置 | SHARED-SUBSTRATE-IMPLEMENTED / SELECTION-UNRESOLVED | 在没有 scalar reward、good/bad label 或预制 action 评估体系时，是否已经具备可由演化筛选的 feedback-learning substrate，以及 response knowledge 能否作为低语义事实进入同一网络而不替主体做价值判断？ | 已实现三块共享能力：A9/A6 delayed interaction carriers 按 reception capacity 全量、无选择接入 FB-I1 graph；`distributed-endogenous-feedback-plasticity-v1` 用 graph-routed endogenous modulation 并行更新所有有效 local eligibility，无 single winner/A7/value；K1/K2 response copies 以 all-copy `context+Action+5D objective outcome` slots 进入同一 graph，K3 outcome preference、Top-k、best-response 不参与。反馈/plasticity 参与结构可遗传有界变异；遗传 base 参数与 checkpointed lifetime delta 已物理分离，动态 eligibility/lifetime delta 出生清零。该状态只说明“演化有东西可筛”，不等于已出现 RL、正确归因或正向选择。 |
| FB-02 | 催化 feedback-network 孵化 | F1-V16-SHARED-WORLD-SELECTION / PREREGISTERED-FORMAL-PENDING | 在完整8 Action、无scalar reward/value/selector条件下，已复现的 sampled-policy causal mediation 能否在共同生态噪声下形成可重复的 lifetime-plasticity 相对选择优势？ | v14 screen 曾得到 `4508/144586=3.1179%` mediation 与 alive/birth/resource `6/8、6/8、5/8` 正向，但 v15 结果前冻结的 6201～6208 独立 replication 明确分离了 mediation 与 selection：8/8 mechanism、8/8 非零 Action mediation 均复现，aggregate=`4044/139963=2.8893%`，selection 却只有 alive/birth/resource 各 `1/8` source 为正，median=`-5.5/-46.5/-49.7363`。因此 `STOP-CREDIT-STRUCTURE-EXPANSION` 生效，不得再扩 ancestry/time basis/score 或调 seed/density/horizon。下一门不是新的 credit 机制，而是 F1-v16 shared-world matched competition：同一 F1-v14 world、同一 material/contest schedule 内放置 exact matched intact/write-cut founder pairs，lineage 继承 treatment；两 cohort 运行同一 causal-ancestry learning 并支付同样成本，write-cut 唯一差异是每 tick 清除 acquired delta。scale1×64 与 scale8×8 开发面板已资格化 exact pairing/真实 clear/两 cohort cost+causal marks/checkpoint-resume mechanics，正式 8-seed target 已结果前冻结且 `0/8` formal seed 在开发阶段执行。 |
| COMM-01 | 通信接口 | C8E-NOT-QUALIFIED | 已独立复现的 transport-mediated demographic response 是否同时支持预注册 communication-capacity standing variation 的一致正向选择？ | C8e `16021～16028` 16/16 complete；8/8 source 两臂健康、exposure 有效且 final/repeated lineage-TV 非零，但 equal-weight capacity shift final positive 仅 4/8、repeated positive 仅 4/8，低于冻结 7/8；assessment `09ff9eb695…`。因此方向性 natural-selection 资格未通过。禁止从本结果挑轴、反转方向、降低门、挑 seed 或延长 horizon；当前 communication selection 链停止，后续只有出现独立新机制理由时才可另立协议。 |
| LANG-01 | 对象指称资格 | OPEN | 如何区分共享行为触发码、跨情境对象指称、组合语言和可复用认知把手？ | 必须使用非对称可观测性、跨情境解纠缠和未见组合；固定路径或极强反馈不能单独证明词义。 |
| LANG-02 | 跨 seed/区域对齐 | OPEN | 同一类型对象在不同 seed、区域或谱系中是否由不同 signal、subgraph 和 region 指称？ | 不按词形、node ID 或 region 硬对齐；需要功能干预、指称分区、关系结构和未见组合上的 observer-side 映射。 |
| LANG-03 | 成本约束编码同态 | OPEN | 相似环境统计与带宽成本下，不同世界的基础认知/语言是否形成保持组合关系与相对成本序的同态结构？ | “类似哈夫曼编码”只作为假设；不预设离散、prefix-free、无损、静态或信息论最优编码。 |
| LANG-04 | 原生语言干预 | BLOCKED | 观察者能否分析原生信号后，通过同一物理频道发布消息并产生可迁移干预？ | 依赖通信接口、语言资格和反事实验证；不得直接向 Subject Graph 注入概念向量或建立绝对可信世界频道。 |
| ENV-01 | 环境构建 | ACTIVE | 如何从正交资源/物理轴扩展为可组合的多轴对象、过程、部分观测、闭包、时空机会与 identity-preserving 物理携带/争用，而不通过主体/谱系/结果反馈保护多元性？ | v5/v6、ENV-A～F、ENV-E2、ENV-E3、SUBJ-OI1/OM1 已形成基础链。ENV-E3 编码 physical custody/containment/exposure 与 detection→agility contested-access；ENV-E3A 已增加 owner-neutral custody transition settlement、统一 attempt energy 与 contested-loss integrity consequence，仍不编码 social ownership；SUBJ-OA1 又补上 canonical Action→transition 的普通 subject owner，但保留 base legacy-Action resolution gate；ENV-E3A 的 contained protection 同时增加 uniform maintenance debit，排除“always-contained 零代价支配”这一显然 shortcut；contest requester 失败的统一 integrity consequence 也已同时覆盖 custody 与 ENV-E2 material access，而非只在某个实验 helper 中生效。因而普通 action→world consequence 因果链已存在，legacy-action shortcut/control、Subject Graph mediation、object-use learning 与生态有效性仍未资格。 |
| ENV-02 | 人口结构 | OPEN | source checkpoint 是否足以支持演化解释，而不仅是短程机制诊断？ | 需要 population、descendant、generation depth、founder replacement 与 checkpoint stability gate。 |
| SOC-01 | 身份 | BLOCKED | 实体死亡后，延迟 partner evidence 如何继续存在而不附着到回收行？ | 需要历史 subject identity 以及 retention、inheritance、eviction 语义。 |

## 3. SG-03：value-free retention 证据合同

SG-03 使用三态合同：`KEEP_ELIGIBLE / REVERT_REQUIRED / UNRESOLVED`。合同只评价 provenance、boundedness、rollback、component-attributed expression、registered recurrence 与 context isolation；不对 Objective-Fact 坐标赋正负价值，也不进行标量加权。

对 SG-09 与 Stage 3C-42 冻结证据的离线审计中，4/4 source 的 proposal 与 bounded-write integrity 通过，但缺少注册重遇。后续自然轨迹面板仍为 0/3 recurrence，因此关闭结果自适应延长 horizon 的路径。

独立的可逆移动 input schedule 已成功生成 recurrence：seed `12307/12308` 分别得到 9/14 次 matched 与 8/10 次 post-rollback re-encounter，且 disjoint action control 保持同一物理位置/方向序列。然而 seed `12401` 的预注册 source 只达到 transaction-prepared；同 target 上较早 temporary write 仍 active，因此没有新 ledger-backed source write，live/control proposal 也已分叉。该 source 为 `REVERT_REQUIRED`，整个 panel 被拒绝。

因此问题先从“如何产生重遇”收窄为 commit availability。后续固定 target-drain panel 已在 3/3 source 中选到实际 ledger-backed source，并避免复用上一轮 event ID；但 12307/12308 在 source 前已经历 earlier temporary-write treatment，导致相同 event/context 的 guarded-live/control bounded delta 不再精确。只有 12401 的 source 保持同源并形成后续 matched/post-rollback evidence。

当前问题进一步收窄为 treatment-free pre-source admission：target 空闲与实际 commit 都不足以保证 source provenance。不得事后改选 tick/source，也不得根据本轮 late-source 结果调 admission window。`KEEP_ELIGIBLE` 即使未来通过，也只允许另立 bounded persistence qualification。永久 retention、继承、learned value 与自然选择仍受阻塞。

## 4. SG-10：思维链与记忆连续性

T1～T7 已建立统一 arena、latest-prior recall、延迟恢复、图中介变换、跨 coordinate 组合和两代重组合。T8 在不增加读取机制的前提下连续执行八代 fixed-graph processing：前四代持续加入新 observation，后四代关闭新输入，并比较 history gate 0.5、1.0、1.5。

正式九 seed panel 证明：

- 所有 generation 的图执行可精确重建，最大残差 `2.2623733553217562e-07`；
- 前四代的新 observation 均保持局部必要性，下界 `0.6741636735215311`；
- contractive gate 快速衰减，unit gate 缓慢衰减，amplifying gate 趋近非零有界吸引子；
- lineage depth 达 8，但每主体仍由单一 root、单一 latest parent 和单一 coordinate 支配；
- 内容、routing、zero-content 与 no-recall controls 按声明工作，action 语义不变。

因此 T8 证明有界重复 graph processing 可运行。T9 已进一步把 recall port、gate 与 routing 暴露为有界出生 mutation，并建立继承、clone、checkpoint、中和与成本合同。T10 已确认结构变异可在受控健康 source、真实 birth/death lifecycle 和多代 lineage 中持续。当前问题收窄为：在共享 source/checkpoint 下，如何区分中性漂移、结构成本、结构退化与任何可能的下游选择效应。

T23 已在旧 panel `13801～13803` 与新 panel `13901～13903` 上重新运行同一安全尺度、五臂 shared-checkpoint controls 和 480 tick 周转，并逐 tick 记录 entity-ticks、lineage-ticks、eligible reproduction opportunities、REPRODUCE intents、resource-qualified intents 与 founder/descendant death risk。T21 的两个 survival-driven raw class 在精确暴露归一化后均转为 birth-hazard component；T22 的三个 birth-driven raw class 全部保持 birth-hazard component。六个 source 中 raw/hazard 类别只一致 4 个，类别与方向同时一致只有 2 个，另有 2 个同类方向反转。resource qualification、capacity 与 committed-birth conversion 在 physical/equal-total 间精确一致，差异定位到 eligible entity 上的 reproduction-intent propensity。因此 survival-driven 原始计数分类冻结为暴露量混杂；仍不授权自然选择、适应度、multi-head、temperature、固定 retrieval role、reference-count retention、永久记忆、多历史 parent selector、语言或世界频道。T24 只允许分解 eligible-state composition 与 intent propensity mediation，不允许改变 source、scale、horizon、controls 或 action semantics。

T24 已进一步区分 beginning-of-tick eligibility 与 pre-step resource metabolism 后的 authoritative policy-time mask，并重建完整 masked `P(REPRODUCE)`、sampled action 和 final intent。12 个 source×phenotype 组中，共同注册状态/谱系组成差异主导 6 组，非共同支持主导 3 组，分类采样残差主导 3 组；没有一组由同注册 lineage-state 内 propensity 变化主导。Subject VM 与 knowledge action-logit 注入均为零，因此该结果描述的是物理成本经身体/环境状态和谱系组成产生的间接差异，不是 recalled content 直接控制繁殖。T25 只能做 exact registered-state intervention 或 matched-state replay；粗分箱结果不得提升为因果中介、自然选择或认知意图。

T25 已注册决定策略概率的全部精确 policy-time 输入，并仅在 actual exact lineage-state overlap 上尝试共同随机数 replay。六个 source 的 12 个 phenotype 组均无 exact policy-state 或 lineage-state overlap，matched exposure 下界为 `0`。因此 T24 的 coarse common support 被明确限制为描述性分层；不得通过量化、近邻或插补制造 exact overlap。T26 只允许对 exclusive-support state 做预注册 intervention，继续不授权自然选择、适应度、认知意图、multi-head、retention 或语言。

## 5. LANG-01～04：语言、指称与跨世界结构

语言研究必须从共享 signal convention、对象指称、组合结构和内部认知复用四层逐级资格化。一个沿“花盆—高价值路径”形成的 signal 可能只表示路线、安全、跟随发送者或固定动作，不能直接命名为“花盆”。对象、关系、状态、位置、发送者和结果必须独立变化，并在未见组合中验证。

不同 seed、区域或文化谱系可能形成不同词形、token 方向、node/edge topology 与 region 分布。跨世界比较优先检验：

1. 是否对世界形成相似的指称分区；
2. 对象、关系和状态的组合变换是否可映射；
3. 候选 subgraph 或 signal mapping 的干预后果是否相似；
4. 常见或高复用区分的相对表达、读取和路径成本是否收敛。

“基础认知编码类似哈夫曼编码”被收敛为成本约束编码同态假设：有限带宽可能使常见区分更便宜、稀有组合更长或更组合化，但不预设 prefix code、无损离散符号树或全局最优。不同世界可以表面编码完全不同，只在功能、组合关系或成本序上存在局部同态。

外部反向干预只能通过与原生主体相同的 SignalEvent channel 完成，并需要来源替换、token 替换、顺序打乱、对象/状态拆分和新位置等反事实。完整设计约束见 `docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md`。

## 6. Objective-Fact 不是价值

post-commit Objective-Fact 没有内置正负含义。分析不得使用未声明权重求和，不得挑选看起来有利的坐标，也不得根据方向混合的组件授权 keep/revert。

## 7. 不属于本文档的内容

GPU 可用性、测试发现、source fingerprint、console-entry metadata、打包、patch replay、archive pruning、文件权限和 Git 命令格式属于工程或交付问题。

## 8. 更新规则

暂定观察保留在分析产物或当前迭代记录中。验证后的结果只进入 `docs/results/` 一次；只有未解决问题被新增、实质收窄、阻塞或暂停时才更新本注册表。


T11 进一步表明：共享 source 下可用 observer-side downstream expression 排序产生稳定 lineage response，但这只是实验性条件替换；当前 count-only maintenance cost 对有效单路径表型缺少分辨率。不能将下游表达幅度解释为价值，也不能用单个 inactive path 的 0/12 差异支持跨 source 成本选择。


T12 建立表型敏感的 value-free 计数成本，T13 将其精确扣入实体能量；T14 的真实多代周转显示冻结换算率过强，3/3 source 失格。等成本 zero-content/no-recall controls 排除了内容归因。该失败阻塞 T11 的自然选择重解释，下一步只能校准物理尺度。

T26 证明固定 policy function 对 inherited strategy replacement 敏感，T27 的 L2=0.08 transient row 干预未跨越 categorical draw；T28 的 L2=0.08～0.40 面板最多只有 donor 2/6 crossing，且最高剂量的 orthogonal control 同为 2/6。

T29 进一步配对 plain/traced baseline，直接读取 exact uniform draw、masked logits 与 CDF，并用 one-changing-logit softmax boundary 闭式求解 source-specific gene-bound 内的首次 action crossing。T28 五点 crossing 在 6/6 source 中被精确重建；donor direction 可跨 5/6，orthogonal 可跨 2/6，但 donor 的最小 crossing L2 只在 3/6 source 中优于 orthogonal，未达到冻结的 4/6 方向特异门。`13901/13903` 的 orthogonal boundary 更近，`13802` 只有一次 eligible exposure 且两方向都不可达。

因此当前 donor-direction dose-escalation route 关闭。任何后续 target、direction 或 pulse 必须提出独立的预注册科学依据，不能从 T28/T29 结果反馈设计；也不得继续机械增加剂量、整 genotype 替换、reward/value 或自然选择表述。

## F1-v12～v14：sampled-policy causal owner 与上游 ancestry

上传的 F1-v12 scale8×1024、8-source long-run 保持 v11 routing 合同，但 aggregate paired Action divergence 仅从 v11 的 `2706/160354=1.6887%` 变为 `2725/160444=1.6984%`，仍低于 clean-v7 的 `3072/167917=1.8295%`，生态方向继续混合；因此停止第三时间尺度、decay/mix/seed/horizon/density rescue。源码 ownership 复审确认 local eligibility 在 categorical sample 前提交，无法知道哪一个随机 Action 真正跨过 policy→world 因果边界。

F1-v13 于是新增 post-sample sampled-policy decision owner，只消费已经发生的 sampled Action fact，不读 outcome/feedback/phase/value。上传的 v13 scale8×1024 long-run 将 aggregate paired Action divergence 提升到 `3849/140642=2.7367%`，7/8 source 的 divergence fraction 高于 v12，故 sampled-policy owner 是真实 capability gain；但仅 5202 呈现强而一致的正生态收益，其余 alive/birth/resource 仍混合，不能资格化适应性选择。

继续复审发现 v13 为隔离 stochastic boundary 只写 Action-output node-bias eligibility，并强制 edge decision eligibility 为零；因此它只能学习全局 output bias，不能把 sampled policy event 的 causal credit 传回形成该 logit 的上游 context/history graph 参数。F1-v14 新增 `sampled-categorical-causal-ancestry-score-v1`：sample 后用相同 categorical score residual 沿实际 same-tick SubjectVM Jacobian回传到 eligible node bias 与 edge forward-gate；delay>0 edge 仅获自身 gate credit而不跨 tick 追 previous-state source，clip/饱和边界 fail-closed，causal tape 不持久化且 partial phase 禁 checkpoint/clone。不读取 outcome、feedback、phase/event identity、reward/value、A7/K3 或历史 selector。3-source scale1×64 中 upstream edge marks 为 `3209/3624/2809`、实际 edge updates `1828/1909/1398`；2-source scale8×8 也有 `2289/2870` edge marks 与 `1406/1663` edge updates，routing/shadow 合同不回归。v14 的同8 seed 512-founder×1024 screen 随后得到 `4508/144586=3.1179%` aggregate paired Action divergence；alive、births、original-responder resource gain 分别有 `6/8、6/8、5/8` source 为正，median 为 `+7、+35.5、+96.11`，因此 credit substrate 先冻结并进入结果前独立 replication。

F1-v15 正式独立 replication 使用预注册 `6201～6208`，结果把“行为 mediation”与“自然选择方向”清楚分开：8/8 source mechanism hard gates 全过、8/8 有非零 Action mediation，aggregate paired divergence=`4044/139963=2.8893%`，仍高于 clean-v7；但 intact-minus-cut final alive、births、original-responder resource 各只有 `1/8` source 为正，median 为 `-5.5/-46.5/-49.7363`。因此预注册 selection gate 失败，`STOP-CREDIT-STRUCTURE-EXPANSION` 正式生效：不再增加 ancestry depth、时间基、score variant，也不通过 seed/density/horizon 救援。

对 v14/v15 实验 ownership 的复审指出，两臂原本运行在两个独立 ecology world 中；早期人口差异会改变后续 responder/requester opportunity、material throughput 与 births，再被人口—机会—资源闭环放大，故跨 world intact-minus-cut 对 selection direction 的方差可能远大于行为 mediation 本身。F1-v16 因此只改善 selection identifiability，而不改 credit 或 world physics：同一 F1-v14 world 内构造 exact matched founder pairs，一半 lineage 为 intact、一半为 write-cut；两 cohort 共享同一 material/contest schedule、执行相同 sampled-policy causal-ancestry learning并支付相同 plasticity cost，write-cut 仅在每个 ordinary world step 后清除 acquired node/edge delta。pair-level lineage wins 与 cohort totals 同时记录，避免单一极端 lineage 支配解释。scale1×64 三开发seed与scale8×8 两开发seed均通过 exact pairing、authoritative write-cut clear、两 cohort cost/causal marks、8 Action、staging/material hard gate；128-cycle full-world checkpoint 已验证 resume exact。正式 512-founder×1024×8-seed target 与 pair-level selection gate 已结果前冻结，开发阶段没有运行任何 formal seed。若 v16 mechanism 有效但 selection 仍失败，下一步才是新的 world-consequence/context-requirement substrate，而不是回到 credit 参数。

## F1-v16～v17：selection identifiability 与 latent context requirement
F1-v16 在同一 world 内消除了 intact/write-cut 跨世界资源与人口机会差异，但正式结果仍只有 final alive `5/8`、births `5/8`、birth-pair wins `4/8` source 为正，pair-win median=`0`。因此既有 sampled-policy causal ancestry 可以产生 lifetime mediation，但“在当前 world schedule 下形成跨 source 可重复自然选择优势”尚未资格化。该结果冻结为 selection/world identifiability 问题，而不是继续增加 credit 表达力的理由。

直接暴露 high/low context 也不是合格修复：CAT-W1A 已证明同 tick observable cue 可被遗传 memoryless classifier 直接利用。F1-v17 因而注册隐藏且平衡的 paired context reversal：context 不进入 subject-visible input，只通过 ordinary physical consequence 可推断；每个 pair 强制 high/low 各一次，使总体 Action frequency 不能识别当前 context。正式判定必须同时满足 shared-world selection gate 与 regime-conditioned Action adaptation gate。development panel 的正负方向不用于修改 epoch 长度、contest probability/cost、credit、density、horizon 或 formal seeds；若 formal mechanism 正常但 selection/adaptation 仍失败，下一步应重新审查 world/context ownership，而不是结果后再调 v17。
