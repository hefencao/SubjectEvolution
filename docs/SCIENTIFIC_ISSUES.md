# 当前科学问题

## 1. 职责

本文档只登记**当前仍未解决、会改变下一科学决策的问题**。已冻结结果、已关闭问题和历史负结果不保留正文；它们只存在于 `docs/results/`。当前任务进度见 `PROJECT_STATUS.md`。

## 2. 活动问题注册表

| ID | 问题 | 当前证据边界 | 下一合法动作 |
|---|---|---|---|
| PRED-PC0 / GOAL-R0 | complex cognition 的 teacher/credit 是否能逐 request、prediction、intermediate ThoughtEvent 评价，而不是依赖 LS0 直接 request 奖惩或 terminal-only 长回溯 | source audit：ThoughtEvent/IT0 已给 stable cognition identity；prediction settlement 已给 predicted-vs-realized self-supervision；KnowledgeVerificationCreditAudit 已给 other-entity source + signed quality + evidence + delay，并可校准 social trust。缺口是当前 local eligibility 为跨 activation/microstep 共用单槽，不能把不同 assessor score 精确绑定到赚取它的 step。 | **PRED-PC0 COMPLETE_DEVELOPMENT_SUPPORTED 8/8；independent raw-only 8/8；Goal qualification 仍不自动成立。** PC0 已资格化 bounded step-local process-credit binding：correct-process vs terminal-only vs shuffled-process vs process-cut。下一合法动作是 source-first Goal/process composition review：把真实 request/prediction/Goal-like re-entry 的评价接到 task/objective/social/self assessor provenance，而不是继续使用 request-contingent ±1。Teacher 是多来源 assessor role；人工 teacher 仅 training middleware；self/social/knowledge teacher 保留 provenance/confidence，不能自动成为 authoritative scalar reward。Desire parked-only。 |
| GEN-01 | SG-51 后的 reusable prediction/generalization/action-binding 链如何真正进入 ordinary graph 行为学习，同时保持 owner 分离 | P1、PRED-G0、BIND-G0、PRED-ERR-I0、PRED-CF0 已分别关闭 neutral prediction、feature reuse、sampled-Action binding、settled error consumption 与 pre-sample multi-candidate consequence surface。重新盘点 SG-14/SG-31 后，graph-owned value/context interpretation substrate 已存在；尚缺的是 hypothetical candidate facts 到该 substrate 的合法 read-only route。 | **PRED-CI0 DEVELOPMENT-SUPPORTED 8/8。** candidate Objective-Fact → isolated existing graph activation → per-candidate graph-owned modulation 已由 independent raw-state assessor 支持；没有新增 learned/config/storage owner。`PRED-CR0` replacement 已 DEVELOPMENT-SUPPORTED 8/8：ordinary graph 多输入 + signed-edge dynamics 可表达 bounded read-only ordered-pair relative relation，且 same-input edge-sign flip 独立隔离 graph-owned polarity；首个 confounded target 永久 NOT-QUALIFIED。PRED-AR0 replacement 已 DEVELOPMENT-SUPPORTED 8/8：existing CR0 relation 可经 generic `node_output_port/gate → SubjectVM residual → policy logits/sampler` 既有 owner 因果进入普通 Action distribution；first target 因 independent assessor serialization 永久 AUDIT-INVALID。该结果仍不赋予 relation polarity preference/value/correctness 语义，winner/Q/utility/planning/topology均未准入，`next=[]`，`TOPO-T0`继续 hard-blocked。 **PRED-SV0 DEVELOPMENT-SUPPORTED 8/8**：只使用 SG-57 frozen whole-population resource0 selection-derived carriers，逐候选解释值直接回到候选自己的 canonical Action port，并用 reciprocal recoding + zero/sign-flip/all-carrier controls 排除固定 sign→Action mapping；不准入新 comparator/winner/Q/policy/topology owner。 **PRED-SV1 DEVELOPMENT-SUPPORTED 8/8**：ordinary sampled-Action prediction已在formal probe中替代SV0 hand-supplied candidate facts；held-out zero-context无direct outcome sample，learned candidate surface经SG-57 frozen whole-population resource0 value + candidate-own route产生reciprocal selection-consistent preference，prediction-binding cut同时抹掉surface与preference。只资格bounded learned Action-effect composition，不资格一般context-general behavior/value、winner/Q/planning。 **PRED-SV2 DESIGN-ADMITTED**：下一步仅测试 fixed-topology Action-specific feature generalization 在 nonzero held-out corner 与 frozen SG-57 value + candidate-own route 的组合；target/691xx 尚未授权。 **PRED-SV2 DEVELOPMENT-SUPPORTED 8/8**：existing Action-conditioned feature edges 在四个 zero-sample nonzero held-out folds 上学习/泛化 reciprocal A0/A1 linear consequence，并经 frozen SG-57 whole-pop value + candidate-own route 形成随 context sign 改变的偏好；仍不外推 nonlinear/general context correctness/value/Q/planning/topology。 |
| ATTR-01 | 原始抢夺链中的 ThoughtEvent 分布式归因能力与 evolved-value 整合是否都已闭合 | SG-44 controlled-value component `7/8`；SG-57 whole-population evolved-resource0 integration formal `7/8`，且8/8 source的population selection与whole-pop signed physical aggregate成立。 | **CLOSED-BOUNDED。** 只资格 resource0 sign-carrier compositional integration；不外推为graded value、一般价值体系或完整evolved graph迁移。 |
| KNOW-CTRL-01 | 知识传播作为对照时，是否能在 recipient 无直接 feedback 的情况下形成独立、可审计的 Action 因果贡献 | **已阶段性关闭。** KNOW-CONTROL-01 development 8/8：recipient direct sample_count=0；transfer-intact 产生正向 residual / paired Action gain，negative-transfer 产生反向变化，transfer-cut 与 context-mismatch exact-null；owner audit同时确认复用现有 legacy `KnowledgeSystem`，无需新增 middleware。 | **CLOSED-DEVELOPMENT-SUPPORTED。** 保留为 exact-context、mutually-exclusive comparison baseline；不外推为 knowledge acquisition/generalization/selection，也禁止为该对照新增第二 SubjectVM knowledge route。 |
| GEN-CTRL-01 | 泛化学习作为后续对照是否提供跨情境可复用能力 | **已阶段性关闭。** GEN-CONTROL-01 frozen development 64/64：target 0 direct-outcome sample；experiment-only factorized learner在 held-out visible-feature combination 上64/64 target direction正确且paired correct-Action gain为正；existing exact-context K3与feature-cut 64/64 exact-null，context-independent source mean 64/64方向错误。 | **CLOSED-DEVELOPMENT-SUPPORTED。** 只资格低维线性 visible-feature factorization comparison；不外推为SubjectVM production generalization、prediction、topology、非线性/开放式语义泛化或general value。KNOW+GEN controls完成后，P1/T0是否恢复须另立state-first decision。 |
| EVO-ATTR-01 | 已资格 ThoughtEvent/feedback learning structure 是否已形成可被 ordinary ecology 稳定选择的智能性状 | SG-47～50 selection旁支保留：candidate supply 已关闭，但 conditional sorting不稳定；SG-57 已另行关闭 bounded evolved-value integration，因此这些旧 selection 旁支不再承担 VAL-01。 | **PARKED。** 不扩大panel/筛variant/调生态；当前按用户序列先做知识传播对照，再做泛化学习对照，除非未来独立问题重新要求 attribution-learning-structure selection。 |
| INH-01 | SG-44 已资格的分布式 ThoughtEvent attribution，其**学习能力结构**能否普通遗传，而具体 lifetime causal content保持 non-Lamarckian reset，并由子代在相反 causal world 自行重学 | SG-45 formal 64/64：历史正式状态 `NOT-QUALIFIED...`，5/8 source。32/32 learned/eligibility/Thought history reset与physical causal ground truth健康；child causal behavior 32/32、edge 30/32过0.25。seed902 write-cut edge exact0但physical gain受 information_store/physiology→sensor_quality→ENV-D contact availability 的非目标 phenotype maturation影响。 | **不追7/8、不调floor/horizon。** 固定scaffold已显示广泛但非完全稳定的relearning；进入selection前先做 generic heritable feedback-plasticity variation source-health，确认普通birth mutation能产生真实、可遗传、与attribution-learning capacity相关的结构差异。 |
| LEARN-01 | SG-44 已归因的 causal learned state 如何与 lifetime learning、birth inheritance 与后续多代 selection衔接，而不把具体 learned content 直接写入基因 | SG-45 formal历史5/8不资格但birth/reset owner健康；SG-46确认outcome-free ordinary birth mutation产生可遗传local attribution-learning-capacity variation；SG-47 v2又把SG-44 ThoughtEvent attribution接入F1-v16 shared-world half-bridge，2/2 development source在identity/zero两种content下全部mechanism gates健康。development selection方向混合且不资格。 | **下一步只做selection-identifiability formal，不再改mechanism。** 复用F1-v16冻结的512-founder/256 matched-pair/1024-cycle/experience-density-2与6/8 selection gate，在全新8 source上比较identity Thought content与cost-matched zero-content；selection仍只来自ordinary shared-world生存/繁殖结果，禁止probe fitness、Lamarckian copy、seed/density/horizon/threshold rescue。 |
| VAL-01 | 长期 lifecycle selection 能否在无 designer reward 下塑造**稳定跨代渗透**、可用于原始抢夺 ThoughtEvent 归因的 endogenous value interpretation | SG-55 5/8 negative与SG-56 penetrance development保留；SG-57取消固定donor Monte-Carlo门后，以fresh source为唯一重复，8/8 population-selection与whole-pop aggregate为正，最终formal `7/8`达到预注册门。 | **CLOSED-BOUNDED。** resource0 hereditary sign composition → SG-44 physical ThoughtEvent interface 已资格；更一般value system若未来需要必须另立问题，不能扩大本claim。 |
| SG-10 | single-latest/single-coordinate Thought recall 的一般容量是否足够 | 已能支持受控 delayed chain，但未资格 multi-history、branch merge、旧 thought 重调用 | 只有在独立能力失败表明确认 recall capacity 是瓶颈后，才设计 bounded multi-history/multi-head ingress；禁止 oracle 选“正确 thought” |
| SG-11 | high-confidence policy 下 dynamic reversal 如何内生产生替代 Action exposure，并与 delayed credit geometry / retained temporal state 协同 | G6：exposure/confidence `7/8`、history interference `8/8`、downstream clean `8/8`；G8 oracle exposure 证明 downstream component sufficiency；SG-12C 后 G14～G20 local-route controls 均不足或拮抗；SG-13A 又证明历史 G4 未测试 retained-state computation | **次级冻结边界**：在 VAL-01 的 value-system formation 尚未进入多 context 之前，不继续叠加 exposure/temporal/retention rescue；以后恢复时仍不得读 phase/correct Action、oracle/fixed epsilon/latest/terminal selector |
| SG-13 | retained-state substrate 是否具有自然可演化 owner，以及 G4 negative 是否覆盖该 substrate | SG-13 evolvability owner 已 FULL `16/16`；SG-13A 进一步证明历史 G0/G4 helper 每 tick 切断 node state、冻结 G4 graph 无 retained node，因此 G4 negative 不覆盖 retained-state computation；但 latest settled Action/Objective-Fact carrier 跨 episode transient reset 保留 | 下一步做 retained-state continuity behavioral control，只打开普通 graph-retained path；不得编码 correct Action/phase/terminal，也不得把 latest feedback carrier误称为被 reset 清除 |
| SG-12 | fact-causal value modulation 如何获得明确 graph-owned readout owner，而不是由所有 causal descendants 自动共同拥有 | SG-12A 已隔离 zero-fact Action-only leakage并通过 FULL；SG-12B 证明普通 fact descendant 仍会隐式 co-own；SG-12C 已用可遗传/可变 `node_modulation_gate` 解除 zero-gated descendant ownership，并保留 graph-controlled sign；shared config/storage/lifecycle bounded FULL `16/16` 已通过 | 在该 opt-in architecture control 下重新审查 SG-11 endogenous exposure；不得把 readout control 冒充 evolved value 或 autonomous exposure |
| ENV-01 | 环境多元性是否足以支撑更一般主体能力 | 已有 multi-axis object/process/niche/custody substrate，但正式多元资格仍 parked | 先继续主体能力与 opportunity network；不得根据 alive/谱系结果闭环调单资源 |
| LANG-01 | signal/communication 何时资格为语言或认知 token | transport 与部分 communication substrate 已有，language selection/general language 未资格 | 必须先有跨情境组合、指称、未见组合与因果使用证据；禁止把路标码直接叫词义 |
| LANG-02 | 不同 seed/区域的对象指称如何比较 | node ID/token 不能直接对齐 | 使用功能/因果/结构/成本层级映射；observer mapping 不反馈给主体 |
| LANG-03 | 基础认知/语言是否出现结构同态 | 目前仅为研究假设 | 需要多世界独立样本、符号置换、未见组合与成本控制 |

## 3. SG-11：当前核心问题

当前统一 Subject Graph 已经具备：

```text
observation/state + retained graph state + Thought recall + ordinary feedback
→ same graph
→ Thought / Action
→ sampled-policy eligibility
→ feedback plasticity
→ learned deltas
→ future behavior
```

G0～G3 已分别关闭 post-value delayed learning、heritable value locus、lifecycle leverage 和 de-novo static single-locus value selection 前置；SG-12C 又提供了 graph-owned modulation readout substrate。G4 static recoding 已资格，其 reversal negative 与后续 G5～G20 诊断继续冻结。**SG-14 现在进一步资格化 multi-fact graph-owned value-readout selection**：controlled-value middleware 在 8/8 source 证明 feedback/plasticity 后半链健康，而 neutral-founder de-novo arm 8/8 显示有用 readout 方向从 mutation supply 中被 lifecycle selection 富集。因而当前主问题不再是“feedback network 为何在未成形价值下更新混沌”，而是**如何让 value interpretation 从 static HARVEST 的多事实 readout 继续扩展到多 context / 多 opportunity 的稳定价值体系**。SG-15 已把第一轮 multi-opportunity failure 定位到 reproduction leverage；SG-16 随后用不读取 outcome/population 的 `period=4 / duration=1` fertility season 将该机会前置单独资格，8/8 formal source 的 accepted-birth leverage=`1.3472～2.3286×`。因此现在不再需要继续改 reproduction opportunity 或 feedback learner，下一步应直接在该冻结机会结构上恢复 neutral-founder readout selection，检验 joint acquisition+reproduction value formation。G4～G20 的 reversal/exposure/eligibility 证据继续冻结，在该 value-system formation 门之前不继续局部 rescue。

任何下一实现都必须满足：

- 不读 outcome identity 来挑历史 Action；
- 不读 evaluator causal event/ThoughtEvent ID；
- 不使用 terminal flag/fixed response window；
- 不把 experiment task 的 reversal 边界写进 runtime；
- 默认旧机制保持兼容，若改变 shared semantics 必须 FULL；
- observer 可以分解 policy probability、eligibility、modulation、learned delta，但只读。


当前 root-cause 资格与优先级：

1. **effective alternative-Action exposure（已由 component oracle 建立因果充分性）**：G8 natural arm 与冻结 G4 max diff=`0.0`；oracle exposure 在 `16/16` recoding scheme 中达到 post-reversal `0.824～0.924` / gain `0.693～0.915`，完整 source qualification=`7/8`。oracle phase 中干预前的 ordinary policy sample correct fraction 已回升到 `0.410～0.628`，随后无 oracle post evaluation 仍维持强 reversed policy。因此 exposure 不再只是 G6 相关性定位，而是在 unchanged downstream loop / hidden-history geometry 下的 causal-sufficiency component condition。**非资格边界**：主体尚不会自主生成该 exposure；oracle/correct Action/phase label/forced exploration 均不是合法机制。
2. **slow lifetime confidence-control 作为 exposure mechanism（development HOLD）**：G7 给 Subject Graph 一个通用、zero-preserving 的 policy-gain control，并让它通过同一 lifetime feedback loop 学习；标准化接口尺度后 `2 seeds × 2 recoding` 仍只有 post-reversal `0.047～0.127`、gain `0.035～0.115`，4/4 未过冻结门。该 shared-runtime candidate 未晋升 main，当前不要继续调 gain curve、learning rate、horizon 或 fixed temperature 救援。
3. **thought-period ordinary Action accumulation（已资格干扰，8/8）**：G6 terminal-only credit 正向 row 比例 `0.819～0.906`，加入 hidden history 后降到 `0.667～0.778`，约 `0.146～0.188` 的 positive terminal signal 被翻为 non-positive。G8 没有修改这条 geometry 却仍在 oracle exposure 下学回去，所以 history interference 是真实次级干扰，但**不是 effective exposure 充分时的绝对阻断条件**。
4. **downstream realization / parameter bound（当前排除，8/8 clean）**：actual update 与 combined linear signal 符号一致率 `0.993～1.0`，parameter-bound fraction 全为 `0`。G8 强学习进一步支持当前不要在 write/bound 上打补丁。
5. **post-SG12C local-route evidence（development HOLD）**：G14 lifetime output-coupling plasticity 实际发生但 reversal 更差；G15 adverse lose-shift 有局部改善但不足；G16 二元 affordance 仍锁死旧 mapping；G17 `slow+fast` 与 G18 fast-only temporal basis 都是部分有效而不足；G19 两轴 factorial 出现拮抗；G20 effect-bearing eligibility ownership 只强化 forward。现阶段不得继续通过加大 self-inhibition、temporal mix、改 decay、缩 Action surface 或 effect selector 调到通过。
6. **retained temporal state / task identifiability（当前优先）**：SG-13 已补 retained evolvability owner；SG-13A 又证明 G4 更强地在每个 ordinary `_run_tick()` 前清零 node state，且 frozen graph 没有 retained node，所以 G4 negative 不能覆盖 retained-state computation。与此同时 latest settled Action + Objective-Fact carrier 跨 episode reset 保留。下一步必须在保持该 carrier 语义不变的前提下，只对 per-tick retained-state cut 做 behavioral control。
7. **modulation ownership 已有 architecture control**：SG-12C graph-owned `node_modulation_gate` 已通过 bounded FULL `16/16`，zero-gated fact descendant 不再自动 co-own readout；后续 SG-11/SG-13 实验应使用/对照这一显式 opt-in control，但不得把它冒充 evolved value。
8. **Thought recall**：仍无独立证据指认为瓶颈，SG-10 保持 blocked 条件；retained-state continuity 与 multi-history recall 必须分开验证。

## 4. SG-10：Thought recall 容量问题

当前 recall 是有界 bootstrap，而非 multi-head：最近 strict-prior ThoughtEvent 的有限 coordinate 进入 graph；graph 自身还有 retained node state。是否“容易断链”不能只凭结构直觉下结论，应以链长度、分支、旧信息重调用、两历史组合和干扰任务的能力边界为证据。

若未来引入 multi-history，应优先采用通用 bounded read heads / weighted aggregation；权重/addressing 属于主体结构，实验不得指定正确历史项。

## 5. Objective-Fact 不是价值

Objective-Fact 只描述客观发生了什么。价值解释必须来自 Subject Graph 的遗传/发育结构并接受生命周期选择；固定 value sign 只能作为 downstream component fixture。

## 6. 不属于本文档的内容

- 冻结面板数字/SHA：`docs/results/`；
- 当前任务状态：`PROJECT_STATUS.md`；
- 机制实现：`PARTITIONED_SUBJECT_GRAPH_VM.md`；
- Thought/语言长期研究设计：`THOUGHT_EVENT_LANGUAGE_COGNITION.md`；
- workflow/test/replay 命令：`WORKFLOW_PROFILES.md`、`TESTING.md`。

## PRED-SV3：完整 learned-context/value 链的 sampled-Action manifestation

PRED-SV2 已支持 context-dependent policy probability preference，但完整链尚未在同一冻结 panel 中资格化 ordinary categorical sample。PRED-AR0 已独立证明 sampler owner 存在，因此当前不准入新 policy/comparator/value 机制。PRED-SV3 只允许从 frozen SV2 potentials 用 fresh paired counter-based draws 做 manifestation；physical outcome correctness、一般行为正确性与 topology 继续独立。

## PRED-SV4：完整 learned-context/value sampled Action 的 physical closure

PRED-SV4 已在 frozen target `fc1fc5f…` / fresh seeds `69401..69408` 上 bounded development-supported：existing SUBJ-OA1 `subject_object_custody_action_map` + `ObjectCustodySystem` + ordinary contested `TRANSFER` 直接消费 PRED-SV3 whole-eight-Action sampled arrays；8/8 source、32/32 aligned-vs仅交换A0/A1 contained/exposed的physical map cells均产生正 full-material-retention gain（最小+2）与contained gain（最小+18），independent physical rerun exact。其余6个Actions未筛除，因此该结果关闭的是 sampled Action→objective physical retention 的 bounded causal closure，不是 absolute/whole-policy optimality、一般行为正确性或新 value/environment owner；`TOPO-T0`继续 blocked。

## PRED-OW0：whole-policy dilution 的 owner/exposure 分解

PRED-SV4 已关闭 sampled Action→ordinary physical retention 的 bounded causal closure，但没有关闭 whole-policy dilution。post-SV4 state-first audit 发现 ordinary `ParametricPolicy` 已拥有物理 feasibility mask，ObjectiveEvent 也已经覆盖能量/完整度/生育度、运动、信息、resource/internal-resource 与 energy-cost；真正缺口是 production world loop 没有在 final Action 后建立 existing prediction commitment。PRED-OW0 因此只补 existing-owner wiring，不新增 selector/value/Q/feasibility owner。

Diagnostic 512-entity ordinary-tick smoke 在保持 ordinary sampler 的情况下自然出现 8/8 Actions，所有 Action 都有某种 Objective-Fact，且 binding-write cut 不改变 Action/fact/world state；同时 immediate resource0 只在 HARVEST 出现。若 fresh panel 复现，这将把“六个 Action 完全没有 prediction/binding 暴露”关闭到 production route 层，但 **effective horizon/exposure、SG-57 resource0-only value semantics、selection pressure** 仍保持开放，不能把多坐标或延迟 consequences 自动解释成 general value。`TOPO-T0`继续 blocked。

### PRED-OW0 development 结论

frozen target `27969185…` 的 fresh `69801..69804` 为 4/4，raw-only independent assessor 同样 4/4。由此，**B_owner_missing 可在“production commitment wiring”这一有界层级关闭**：existing owner 足以让 final ordinary Action 与 ordinary one-step Objective-Fact 进入 Action-conditioned binding 学习；paired write-cut 对 same-tick Action/fact/world 无影响。A_signal_exposure 只能部分关闭——所有 Actions 都有一跳 fact 暴露，但 movement 等 Action 的有效资源后果可能是 delayed。C_value 与 D_selection 继续开放：本 panel immediate resource0 仅 HARVEST 非零，因此不能把冻结 SG-57 resource0 sign 自动外推为其他坐标/延迟 consequences 的 general value，也没有测试增加有效经验或 selection pressure。下一步必须 state-first 比较“延长有效经验/复用既有 prediction-value-policy loops”与“真正缺失 substrate”，不得因 dilution 直接新建 selector/Q/threshold/network。

## PRED-OE0：existing predictor 是否只是“接通但未被普通经验真正训练”

state-first cross-evidence audit 表明 delayed credit substrate、bounded multi-fact readout、controlled context-conditioned ordinary learning 均已有历史资格；继续新增这些 owner 会重复实验。真正未闭合的是 PRED-SV1 的 synthetic ObjectiveEvent prediction learning 与 PRED-OW0 production commitment/settlement wiring 之间的连续 ordinary-world integration。PRED-OE0 因此保持 prediction 对 policy 只读，使用 paired binding-write cut 隔离学习本身；若 fresh seeds 的 target consequence exposure 不足则判 `INCONCLUSIVE_EFFECTIVE_EXPOSURE`，不能通过新增 mask/selector 或调门槛补救。阳性也不资格 general value、delayed multi-step value 或 whole-policy optimization。

PRED-OE0 fresh `70101..70104` 已 4/4 DEVELOPMENT-SUPPORTED：现有 predictor 在 ordinary continuous Simulation 中对 HARVEST `+resource0`、SHARE `-resource0`、REPRODUCE `+energy-cost` 三个预注册坐标均出现严格 intact<cut late-MSE 与正确 signed candidate surface，且 paired Action/fact/world exact。由此 existing-loop-unexercised 解释在该 bounded route 上关闭；但结果同时说明 immediate actor-local fact 不能自动等同于 long-horizon value——例如 SHARE 的本地 resource debit 与 REPRODUCE 的本地 energy cost 可能和社会/后代 lifecycle value 不同号或不同 owner。下一审查必须先区分 delayed/external consequence representation、existing eligibility/value composition 和 selection pressure，不能直接新增 general value/Q/planner。


## Post-PRED-OE0：prediction context 的状态充分性审查

PRED-OE0 已证明三个 direct actor-local consequence coordinates 可由 production prediction loop 在重复 ordinary experience 中学习；当前不再把主要未知量粗略写成“预测只能一步”。更精确的假设是 **prediction context 的时空可见范围可能不足**：长期信息需要 current fact 在同 tick 触发 strict-prior ThoughtEvent recall，广度需要 value-neutral actor-external / entity-addressed Objective-Fact 与关系局部状态，而不是把更多 raw tick facts 堆入固定窗口。

当前优先 root-cause 顺序：

1. **A / state exposure**：current fact 是否能在本 tick 生成 recall query，并让 recall + current fact 一起参与 prediction；如果仅有 latest-prior 无 query bootstrap，长 tick 可能因 state aliasing 收敛到平均后果。
2. **B / relation & adapter ownership**：actor-external interaction facts、entity address、fact normalization 是否已有普通 owner/adapter 但未接 prediction；先复用后新增。
3. **C / value boundary**：加入 source/target Objective-Fact 不等于加入 friend/enemy/trust 或 value；关系语义继续由 Subject Graph / lifecycle learning 形成。
4. **D / selection pressure**：即使 context 足够，长 tick 是否能把局部 consequence learning 筛选成长期有效行为仍需独立证据。
5. **E / identifiability**：下一实验必须能区分 current-fact-addressed recall、actor-external fact ingress、relation-local state 与 selection pressure，不得一次把四项揉在一起。

关系表示的长期候选是 shared relational computation + addressable edge-local state，而不是每条关系一套独立网络；但在现有 relationship source audit 前保持 `HYPOTHESIS_ONLY`。不同 fact coordinate 的数值尺度问题优先归属 neutral Fact Adapter：raw physical facts 保留审计单位，adapter 只做 coordinate-local 单调/有界归一化，不做跨坐标 utility mixing。详见 `docs/迭代/v0.193_预测上下文广度长度与关系事实对齐.md`。

PRED-CTX0 后的深度预测边界再次收窄：goal/desire 不再假定需要独立 owner；若其已经作为 graph-produced latent thought dimensions 存在，可随 ThoughtEvent token 保存与 recall。当前 source audit 指向两个更具体的问题：① forward recall 仍是 single-ingress，完整 token 的多维 latent state 读取带宽不足；② predictor/solver 需要通过同一 ThoughtEvent owner 发 branch-conditioned token query，而不是各自维护 recall network。先资格化 bounded multi-coordinate ingress，再复用现有 token-similarity query primitive；不得因此外推为 long-horizon planning 或 general value。详见 `docs/迭代/v0.193_深度预测共享召回与latent思维状态对齐.md`。

## PRED-FEI0 后：failure evidence 到 next query 的时序边界

FEI0 关闭 historical prediction-error 无法进入当前 graph 的 bounded wiring 缺口。进一步 source audit 发现，当前 LRQ0 request 是 `activate()` 的前置输入，而新的 graph-produced ThoughtEvent token 在 activation 末尾才形成；ordinary production 没有 token -> next Shared Recall Request 的 adapter。因此“当前 tick 没有递归 recall”暂不能作为 cognitive depth 不足证据。先资格化 default-off、ephemeral query-emission route；只有在 graph 已能合法生成 next request 后，才评估是否必须在同 world tick 内增加 bounded internal consume/activation cycle。不得以此引入 semantic failure label、Goal owner、planner/Q/rollout 或 `TOPO-T0`。

### PRED-QC0 next-tick carry vs frozen-world cognition

QE0 后的 source audit 确认 emitted Shared Recall Request 没有 production next-tick consumer；ordinary `Simulation.step()` 又在相邻 SubjectVM activations 之间推进 metabolism/environment、Action sampling/commit 和 world mutation，历史治理也未采用 `NO_ACTION`/confidence gate。因此 next-tick continuation 与 frozen-world internal reasoning 不等价。PRED-QC0 只准入 default-off owner-matched age-1 request carry + just-committed source-event exclusion，先资格化真实 next-tick alternative；microstep 仍须由后续具体 pre-action multi-hop timing requirement 单独准入。


## ATTR-LQ1：分层归因的最终 Action mapping 可识别性

ATTR-LQ0 frozen 5/8 不支持结果保持不变。BM0 对全部三个 LQ0 failed recodings 的 source-first direct policy decomposition 已排除 `B_owner_missing`：learned combined reweight 与 learned contribution to final sampled-policy Action margin均为正，both-cut 恢复零 SubjectVM pair margin；因此当前 identifiability 问题不是“credit 到不了 Action”，而是 LQ0 将有限24-draw Bernoulli learned-path ablation effect 的跨-world幅度排序设成了额外必要条件。

ATTR-LQ1 只修复这一 claim/measurement 分解，不修 runtime：per-world paired physical causal effect仍是硬门，recall/value/write exact controls仍是硬门；world-relative layer reweight 改由 direct final Action learned-margin读取。fresh `73701..73708` 已按 frozen target 得到 development `7/8`，independent raw-only完全复现；唯一73702失败的是 deterministic weak-credit cell floor，不是 paired observer noise，因此不改判也不调0.25。当前问题已收缩为：同一 gates 与 `>=7/8` aggregation 能否在 fresh formal `73801..73808` 独立确认；ATTR-LQ1F target `ee5391e1…` 已冻结，低于7/8即 formal NOT_SUPPORTED。

## ATTR-LQ1F retained-context temporal credit identifiability（2026-08-19）

ATTR-LQ1 development `7/8` 未被 fresh formal确认：LQ1F `73801..73808` canonical/independent均为 `6/8 < 7/8`。关键 73806 不是 observer sampling failure，也不是 learned-credit→Action owner断路；它在所有 per-world causal/mapping/exact-control gates通过时仍出现 `rest-contained` combined/final-margin cross-world reweight为负。

source-first eligibility lifecycle重放定位到 study wiring 的可识别性边界：为让 ordinary stage context 穿过 internal microstep，LQ1 使用 retention=1 retained context；该 context 在原 stage之后仍继续因果参与 attack/late ordinary policy decisions，因此 sampled-policy eligibility按设计重新 mark。到 delayed feedback 时 ordinary early/late edges都记录最新参与 age=0，无法再被解释成原始 early/late ThoughtEvent 的唯一 decision-time标签；internal transient path仍保留 recency separation。故 primary class=`E_task_not_identifiable`，不是 runtime bug。

这一结论不授权 temporal-mix/decay/latest/terminal-selector rescue：SG-11G5与G14–G20已分别证明 existing dual-basis recency geometry及后续局部路线不足，并冻结继续调这些轴。未来若自然任务确实需要同时区分 persistent-state current causal contribution 与 original historical decision locus，必须先给出新的 unexplained observation 再过 mechanism gate；不得从 LQ1F negative直接派生 selector/DAG-credit owner。
