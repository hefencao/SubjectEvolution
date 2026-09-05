# SubjectEvolution 项目治理规则

本文档只规定**跨版本长期有效的科学治理、推断边界、探针隔离和文档权威**。分支、验证、patch replay、测试命令等操作流程不在这里维护；统一见 `docs/WORKFLOW_PROFILES.md` 与 `docs/TESTING.md`。

## 1. 每轮治理检查

每轮开始前必须先判断：

1. 当前任务验证的是**主体/环境本身的能力**，还是一个 downstream component；
2. 实验是否把正在验证的答案通过 selector、observer、target、阈值或 fixture 偷偷输入了主体路径；
3. 失败属于 capability、owner、signal exposure、training distribution、competition/noise、identifiability，还是仅仅实验门未过；
4. 是否已经出现第二次同类 negative；若是，必须先做路线恢复审查，禁止机械调 seed、threshold、density、horizon 或 selector；
5. 当前是否仍应“先构建、后资格”。能力/环境机制尚未完成时，审计不能替代实现。


### 1.0 状态治理优先于文档重建

Markdown 继续拥有机制、长期规则和完整结果叙事；`state/` 只拥有**当前 cross-link 与机器可检查状态**。每轮必须先读 `state/governance_manifest.json` 与五个 registry，再按 manifest 指向的 Markdown owner 展开。禁止从最近 handoff、最近实验文档或 `PROJECT_STATUS` 单独反推完整项目状态。

五个 canonical registry 固定为：

- `capability_registry.json`：当前已资格/未资格能力与 claim boundary；
- `experiment_registry.json`：实验身份、状态、停止/支持条件、要区分的解释；
- `hypothesis_ledger.json`：失败结果的竞争解释与 mechanism proposal；
- `decision_ledger.json`：已做决定、证据和下一顺序；
- `evidence_ledger.json`：formal/development/contract evidence 的身份与 artifact。

`governance_incidents.json` 单独维护“同类错误第二次出现 → 自动化评估”，不算第六个科学 registry。

registry 的增量迁移以"条目自足"为完成判据：每个 CAP/experiment/evidence 条目具备 `source_docs`、claim boundary 与 evidence 绑定后，即视为已迁移；迁移完成后 registry 是能力面唯一摘要源，Markdown 不再保留第二份摘要。

### 1.0.1 解释竞争优先

失败后默认先维护以下五类竞争解释，不直接把局部 task queue 当答案：

- A `signal exposure insufficient`；
- B `owner missing`；
- C `value system absent`；
- D `selection pressure insufficient`；
- E `task not identifiable`。

允许增加更细子类，但不得跳过 A～E。下一实验首先声明“它区分哪几个解释”，而不是只写“看看这个方案行不行”。

### 1.0.2 新机制进入门槛

新增 substrate / middleware / route / owner / selector 前，必须回答：**它解决哪一个当前无法由已有机制解释的观察？** 至少绑定已有 evidence，并说明为何现有机制不足；否则 proposal 只能留在 `hypothesis_ledger` 的 `HYPOTHESIS_ONLY`，不得直接实现。

### 1.0.3 Stop-first 与重复错误自动化

新实验先写停止条件，再写支持条件、协议与解释。停止条件回答“哪种观察足以让我们停止这条路线”，不能在结果后补。

同类操作/治理错误第二次出现时必须评估机器检查；若可自动化则加入 `se-workspace governance check` 或同等级 gate。第三次仍由用户手工纠正，视为治理失败，除非已明确记录自动化不可行的理由。

### 1.1 路线阻塞恢复审查

连续负结果或第二次校准同一失败模式后，必须重新读取项目 capability/ownership architecture，盘点已实现能力和冻结证据，并至少比较：

- 有效经验/暴露不足；
- 竞争、噪声或动作采样掩盖；
- 缺少普通 runtime owner；
- training distribution 不覆盖目标行为；
- task/measurement identifiability 不成立；
- 需要复用已有学习环、增加缺失底物，还是改变任务可识别性。

禁止因为局部任务树写着“下一轮”就继续阈值/null/selector chasing。

### 1.1.1 现象锚点不得倒写为生成合同

用于暴露能力边界的现象（例如观察到一条实体间多步求解轨迹）只是
observer-side 的诊断锚点，不是主体必须生成的固定步骤、固定 Action、固定
target 或固定参数组合。架构扩展只能补足可复用的中性 carrier、owner、寻址、
时序和普通世界结算能力；不得为了让某个现象出现而预装正确实体、目标、查询、
优先级或 solver。

目标置换、可用性反转、memory/credit cut 等可以作为后续可选诊断，帮助区分
解释，但除非单独冻结了对应研究问题，不得把它们或某个 X/Y/A/B 链写成实现
准入的硬支持条件。硬门只保留证据安全与架构所有权不变量：无 oracle/semantic
label、无第二套 solver、稳定身份不丢失、普通 arbitration/settlement 不被绕过，
以及 stale/dead 引用 fail-closed。

已有窄能力实现不因边界收紧而删除。它们可以作为 default-off 的组件对照、
fallback 或诊断基线保留，但必须在 owner、配置、证据和 claim boundary 中明确
标记其窄范围；不得把窄实现接到新的生产主体路径后再以通过原 fixture 解释为
通用能力。

### 1.2 被验证能力与探针隔离

探针可以很强，但探针输出不得参与正在验证的能力。

- 若验证 `selected locus → write → policy → world`，study-only selector 可以作为前置 fixture；
- 若验证 autonomous attribution，selector/A7/binder/oracle 只能 observer-side 事后比较；
- 若验证 reinforcement-like learning，外部不得把正确 attribution 或固定 value target 写回主体；
- observer identity、causal provenance、ground truth 可以用于审计，但不能成为 Subject Graph 的隐藏输入。

一句话原则：**探针可以验证能力之后的链路，不能替主体实现能力本身。**

## 2. 科学推断层级

必须区分以下层级，不得越级命名：

1. substrate/mechanism exists；
2. controlled functional response；
3. causal mediation / attribution alignment；
4. retained lifetime learning；
5. lifecycle selection leverage；
6. de-novo evolutionary enrichment；
7. context-generalized capability；
8. natural ecology / communication / language /主体性等更高层结论。

一个低层门通过不能自动授权更高层声明。冻结结果的精确资格只在 `docs/results/` 记录。

## 3. Objective-Fact、价值与强化学习边界

Objective-Fact 是客观事实，不是价值。不得把某个坐标预设为“好/坏”、reward、fitness 或 utility。

Subject Graph 可以从 observation、state、Thought recall、feedback 等普通 ingress 形成内部 modulation 和 lifetime plasticity；催化选择的职责是通过客观资源、生存、繁殖与 interaction consequence 形成长期选择梯度，从而筛选**如何解释这些事实**的遗传结构，而不是由实验代码给 reward。

价值语义属于**中间件许可**层：固定 sign/value fixture、受控图内 sign 解释（如 PRED-ERR-I0/PRED-CI0 桥）与训练期 teacher/assessor 中间件允许用于推进组件与链路资格，但必须同时满足：(a) 不进入被验证为主体内生能力的输入路径；(b) 不据此声称价值体系已经演化或内生。中间件的存在不改变"催化筛选是价值唯一合法来源"的长期主张路径。

## 4. Subject Graph VM 治理

### 4.1 架构先验与具体认知分开

允许提供通用计算底物，例如 node/edge、retained state、port/gate、bounded recall、categorical sampling、eligibility、plasticity、成本与受控写入；不得把具体概念、正确因果对象、语义角色或实验答案编码成架构常数。

### 4.2 单一路由所有权

同一种状态、Action、feedback、ThoughtEvent、communication event 或 graph write 必须有明确唯一 owner。adapter 可以独立存在，但只负责通用转导/路由/容量/时序/成本；adapter 本身必须先能独立正确工作，且不能替主体完成价值判断或归因。

### 4.3 Bootstrap 机制

bootstrap 只用于让通用架构可执行和可审计。任何 fixed mean、single recall、bootstrap readout 等都必须明确标记为当前架构 baseline，而不是被解释为已验证的最优认知机制；未来可作为对照组。

### 4.4 临时写入边界

临时/guarded write、rollback、read-only observer 等基础设施可以验证后半链，但不能把 study oracle 的 target/selector 当成 autonomous write authority。

### 4.5 声明容量必须等于执行容量

runtime/config 允许声明的每一维容量都必须被执行路径真实读写；若声明维度暂不执行，必须先移出 birth mutation 与 checkpoint 语义承诺，不得保留"基因可变但表型不可见"的中性漂移面。已知违例与处置见 `SCIENTIFIC_ISSUES.md` 的 `SUBSTRATE-01`。

历史遗留的声明维度（如 stage1/stage3c5 的 `node_state_width>1`）已进入冻结研究身份与 checkpoint payload，按冻结字节兼容原则保留原样；此类维度不得被任何 birth mutation 或选择压力触及。新引入的 schema/config 面不得再暴露未执行容量；为既有维度补齐真实执行的，必须作为独立切片走 §1.0.2 准入。

### 4.6 Legacy 认知路径的退役判据

legacy QE0/QC0/MS0/MR0/IT0 路径在 ordered carrier 达到以下条件前不得删除：ordered schema 已覆盖其全部生产用途、无 frozen result 依赖其 byte 语义、且退役经独立 `[ENGINEERING]` 切片验证。退役判据一旦写下，兼容义务只减不增；禁止以"暂时并行"为名无限期扩双栈。

### 4.7 引导生成与网络偏置的准入程序

催化选择难以筛出某类结构（如 Goal 样 token 再入）时，可引入最小预设的引导生成或显式标记的网络偏置/bootstrap 先验：

1. 先记录催化不足的具体证据（哪类结构、何种选择梯度下未富集），不得以直觉代证；
2. 先验必须作为架构 baseline 声明（见 4.3），保留对照与未来撤销路径；
3. 逐切片走 1.0.2 mechanism-admission，声明它关闭哪个无法由已有机制解释的观察；
4. `goal_satisfied`、correct target/query 等答案标签仍受 §1.2 探针隔离与 §4.1 架构常数禁令约束，不得编码进主体路径。

### 4.8 已资格 substrate 上的候选分支

在已资格底物上开辟分支研究线（如价值形态、知识/语言结构、注意力机制、神经表示迁移）合法且受鼓励，但每条分支仍是独立实验身份：composition 类研究复用冻结 substrate 时仍须预注册与实验身份；引入新 owner/route 时须过 1.0.2 准入。分支证据按 `docs/WORKFLOW_PROFILES.md` 的 HOLD/PROMOTE 处置；禁止把候选分支一次预装成完整方案或替代主线准入顺序。

## 5. 环境、选择与多元性

- 环境机制不得读取 alive、population、lineage、outcome 后闭环调参；
- 不得通过调高/调低单一资源保护目标谱系比例；
- 环境多元性应考虑空间、时间、尺度、迁移、局部可达性以及 terrain/signal/hazard 等联合分布，不等于资源种类数量；
- 在催化选择中，应优先让普通随机探索仍有低概率命中有效行为、无效/静态策略长期承受客观生命周期劣势、有效行为获得足够资源/繁殖机会，并保持对 requester/responder 的物理后果由普通世界结算产生；
- 环境不得偷偷读取 desired policy 或 value sign。

## 6. 操纵、暴露与观测

必须分别报告：

- manipulation 是否实际改变了目标机制；
- 目标机制是否有足够 exposure/support；
- observer/identity/export 是否正确；
- 行为或世界是否真正改变；
- 重复单位是什么。

同一 source 内的实体、窗口、事件、坐标、tick 不是额外独立样本。普通重复单位优先是独立 source checkpoint/seed；任何例外必须预注册理由。

## 7. 结果后设计限制

正式 target 冻结后不得根据结果：

- 换 seed；
- 放宽 threshold/gate；
- 延长 horizon/episode；
- 调 density/resource/contest；
- 选择 winner/latest/top-k；
- 增加 response-specific slot 或 fixed response window；
- 删除失败 arm/claim 只保留成功部分。

如果需要改变，必须另立新 protocol，并保留原 negative。

## 8. 冻结结果与工作区边界

生成的 analysis、checkpoint、result bundle、patch、operator workspace 配置默认在项目树外。进入 Git 的正式 evidence 应紧凑、checksum/lineage 绑定，并包含失败/零结果和足够重建 assessment 的元数据。`evidence_ledger` 中的项目相对 artifact 属于持久 authority，治理检查必须确认其在 checkout 中存在；绝对路径 artifact 只表示 project-external result lineage，必须位于登记的绝对 `result_root` 下并有 SHA-256 绑定，但不得要求历史外部文件在每台机器或重启后永久存活。若历史条目只留下了不可复验的旧 checksum 字符串且原始工件已不可恢复，只能显式标记 `LEGACY_RECORDED_CHECKSUM_UNVERIFIABLE` 保留其历史 lineage，不得伪造/补猜 SHA-256，也不得因此提升该 evidence 的证据等级；新条目不得使用此兼容标记。

`se-workspace` 管理本地 result/patch 目录；study runner 只消费其路径，不拥有用户工作区配置。

冻结数字、source count、SHA、assessment 和完整结果叙事只写入 `docs/results/`；活动文档只保留当前状态引用。

冻结 assessment/protocol 校验和不得把易变发布元数据（如 `project_version`）纳入 canonical 载荷；已绑定旧版本的校验和属于治理缺陷，必须在版本推进时刷新 pin 或专项解耦，不得让 bounded FULL 长期带病。已知实例与处置登记在 `docs/PROJECT_STATUS.md` 的 `[ENGINEERING]` 待办。

## 9. 文档权威

**一个事实只有一个活动文档 owner。** 其他文档只能给一行摘要和链接，不复制完整规则、命令、数值或历史叙事。

`.agents/skills/` 属于 project-local **执行方法**，用于提醒读取顺序、决策流程和恢复步骤，不拥有科学事实、当前 machine state 或冻结结果。Skill 必须指向本节的唯一 authority；若两者冲突，先按 authority 执行并在同一治理单元修正 Skill，禁止让 Skill 演化成第二套规范。

历史 state regression 只冻结其历史 experiment/target/result/decision/evidence 与历史 next edge；不得要求旧单元永久保持 current active，亦不得枚举后续所有可能的 current issue status。当前 active/next cross-link 由单一 current-state contract 负责。历史 source SHA 表示“冻结时使用的字节必须仍可从 Git history 精确恢复”，不表示未来 working tree 的同路径文件永远不得演进。

| 内容 | 唯一权威位置 | 不应出现的内容 |
|---|---|---|
| 项目入口：使命、方法论亮点、冻结成果索引 | `README.md` | 版本号、当前前沿细节、活动任务、命令 |
| 项目使命、最高解释限制 | `docs/PROJECT_CHARTER.md` | 当前进度、命令、单轮结果 |
| 长期科学/推断/探针/文档治理 | `docs/PROJECT_GOVERNANCE.md` | Git 命令、test runner 参数、历史结果数字 |
| 当前系统依赖结构 | `docs/ARCHITECTURE.md` | 版本日志、下一实验 |
| 当前 Subject Graph VM 机制合同 | `docs/PARTITIONED_SUBJECT_GRAPH_VM.md` | Txx/SGxx 结果日志、当前任务安排 |
| ThoughtEvent/思维链/语言研究合同与未来设计边界 | `docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md` | 已冻结面板数字、Git/测试流程 |
| 环境对象/过程/观测的专项机制合同 | `docs/ENVIRONMENT_OBJECT_PROCESS_OBSERVATION.md` | 全项目当前状态、正式面板结果 |
| 知识层长期专项设计评估 | `docs/KNOWLEDGE_ARCHITECTURE.md` | 当前 runtime 状态、正式结果 |
| 分化/功能张量长期专项设计评估 | `docs/DIFFERENTIATION_ARCHITECTURE_ASSESSMENT.md` | 当前 runtime 状态、正式结果 |
| intervention taxonomy 与 entertainment 专项边界 | `docs/INTERVENTION_PROTOCOL.md` | 通用科学治理、当前实验状态 |
| 当前机器状态 cross-link、active/next、registry identity | `state/governance_manifest.json` + 五个 canonical registry | 完整机制叙事、历史结果全文 |
| 当前任务树、当前 authority、下一实现边界 | `docs/PROJECT_STATUS.md` | 历史结果正文、长期治理规则 |
| 当前尚未解决的科学问题 | `docs/SCIENTIFIC_ISSUES.md` | 已关闭问题、冻结结果日志 |
| 已冻结且验证的科学结果 | `docs/results/` | 下一轮计划、活动治理 |
| 跨迭代研究方向/阶段边界对齐 | `docs/alignment/` + manifest `alignment_authority` | 只埋在 `docs/迭代/`、靠 handoff 临时提醒 |
| 当前迭代设计/工作记录 | `docs/迭代/` | 冒充长期规范 |
| 集成处置、验证等级、分支/promotion/handoff/patch replay 操作 | `docs/WORKFLOW_PROFILES.md` | 科学推断规则、test tier 细节 |
| test tier、batch deadline、bounded FULL、resume | `docs/TESTING.md` | Git/promotion/科学结论 |
| 已交付版本历史 | `docs/CHANGELOG.md` | 活动计划 |
| 已退出活动层的历史快照/阶段说明 | `docs/history/` | 任何当前 authority、下一步或活动规则 |
| 可执行实验身份 | `protocols/decisions/`、`studies/*/workflow.toml` | 自然语言临时解释替代 machine identity |

`AGENTS.md` 只是入口索引和少数不可绕过硬门，不再与上述 owner 共同维护第二份完整规则。

### 9.1 实验树导航：根 authority、活动路径与探索支线必须分层

实验 registry 是 parent/child 研究树，不是“最近文档列表”。全局 `authority_order` 只保留 machine registries、长期/当前 owner 与状态 owner；历史 `docs/迭代/`、旧 result、旧 decision 不得永久留在 global first-read。

新的非平凡节点至少记录 `parent_experiment_id`、自己的 `source_doc`、少量 branch-specific `context_docs`；有竞争探索时再登记 `exploration_refs`，frozen result 只由 evidence/decision 回链。manifest `experiment_tree_navigation` 只保存当前 `active_path/context_docs/paused_nodes/exploration_refs`，恢复顺序固定为“global roots → active path/context → active source”，siblings 仅在比较时读取。

重要竞争假设应使用独立 `branch-exp/` / `param-exp/` 与 branch-local source/study；HOLD 期间不改 canonical state，关闭后由 exploration record/snapshot 保留。具体恢复/维护步骤由 project-local docs/experiments Skill 执行，本节不复制操作清单。

### 9.2 文件行数预算必须保留维护余量

源码大模块、活动规范文档、入口和 project-local Skill 的行数门统一由 `scripts/line_budget_policy.json` 提供机器可读配置，并由 G016 在 `se-workspace governance check` 阶段执行。历史 hard limit 只是最后 backstop；accepted tree 必须低于更严格的 working budget，且 hard limit 与 working budget 之间至少保留 10% 空间。重复出现 `hard_limit-1` 视为治理失败信号，必须拆 owner、移除当前文档中的历史/重复内容或建立更合适的模块边界，不得提高阈值、靠压缩源码空白或等到 FULL 后期再修。具体执行步骤只写在 `.agents/skills/subjectevolution-size-governance/SKILL.md`。

## 10. 文档更新规则

机制变化更新对应架构 owner；科学状态变化同 commit 更新 `PROJECT_STATUS.md`；unresolved issue 只在 `SCIENTIFIC_ISSUES.md` 活动存在；正式结果全文只写 `docs/results/`；执行流程/test tier 分别只改 `WORKFLOW_PROFILES.md` / `TESTING.md`；authority matrix 只在本文件维护。`README.md` 不写版本/当前前沿，只索引使命、方法论、冻结成果和当前状态入口。

`docs/迭代/` 一旦承担“未来不读会改变方向”的职责，必须晋升 `docs/alignment/` 并由 manifest 登记；已冻结 source 保持 byte-exact，可另建 active alignment copy。中文是活动规范权威语言；active alignment 与 active experiment `source_doc` 必须有完整中文正文，历史 frozen source 不为语言治理事后改写。
