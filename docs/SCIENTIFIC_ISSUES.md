# 当前科学问题
## 1. 职责
本文只登记仍会改变下一科学决策的问题。已关闭能力、冻结数字、历史 negative/invalid 与逐轮日志只查 `docs/results/` 和 machine ledgers；当前执行顺序查 `PROJECT_STATUS.md`。
## 2. 活动问题注册表

| ID | 当前问题 | 已知边界 | 下一合法动作 |
|---|---|---|---|
| SUBJECT-NN-01 | persistent Goal 如何在 candidate infeasible 后保留，并与 feasibility/prediction residual 并存 | policy mask 仍拥有最终 Action 权；v0.224 default-off pre-mask route 能回流普通 supply/demand residual，但没有 Goal owner，也不把 residual 变成 utility | 保留 residual 为 one-shot Objective-Fact；继续补 Goal/candidate/evidence 的并存 owner 审查，不用 mask bypass、selector 或 fixed energy value 代偿 |
| SUBJECT-NN-02 | 图怎样在 A/B 等实体与 A—B relation 间形成可学习的地址与候选 | R2 已实现 bounded neutral entity/relation slot、partner fact ingress 与 exact-one graph reference binding；v0.225 已让 selected event 的 explicit identity provenance 通过 exact `(row,event_id)` lookup 自动写入 working set，并清理 recycled/stale tags；v0.227 又补齐显式 relation sidecar 的 exact consumer；v0.228 保留 graph candidate target 的 identity-only 地址，v0.229 在 opt-in schema 中再保留 neutral result facts，但不写 current fact；v0.238.0 修复 ObjectiveItem neural emission-order logical port 与 eviction 后物理 slot 复用的错位，binding 现在按 emission sequence 回映真实 slot；relation endpoint 仍不能由 tags 共现推断，通用 Action operator 仍不存在 | 保持 selected/candidate provenance 与 result-fact ingestion 为 default-off neutral route；继续审查 request/contest/transfer operator、persistent Goal/residual 并存与 candidate comparison；permutation/remap/stale 作为可选诊断保留，不把 X/Y→A→B 变成生成门 |
| SUBJECT-NN-03 | 多个持续 cognition item 的优先顺序与 route 怎样表达 | R1 已实现 graph-emission ordinal/fixed budget；v0.230 让 opt-in R4 route 在一次 activation 读取最多 K 个 distinct event，但 emission order/ordinal 仍是唯一顺序，跨 activation visited/excluded 与多 consumer route 尚未闭合 | 保持 emission order 为唯一顺序；继续审查跨 chain evidence working-set owner，不加 priority scalar/argmax/semantic stop |
| SUBJECT-NN-04 | prediction 怎样比较 `candidate(A)` 与 `candidate(B)` | R3/E2 窄 projection 与 v0.224 signed SHARE control 只提供 fixture/control 级 feasibility/residual/world settlement；v0.228 保留 graph-emitted target identity，v0.229 的 opt-in result channel 只保留每个地址槽最新的 presence/feasible/signed residual/age，仍不提供 candidate comparison、target-specific selector 或 operator 语义 | 维持窄 projection、resource exchange 与 candidate-result persistence 作为 fallback/control；继续让普通 policy 保持 mask/arbitration 权威，先补通用 residual/Goal 并存与比较 owner 审查，等待自然多候选轨迹后再做可选诊断，不预装 A/B |
| SUBJECT-NN-05 | 完整深链怎样经训练压缩成浅映射 | existing plasticity/PC0 transport可复用，但 production 没有 multi-operation trajectory learning contract；R5 仅是窄 fixture | 若自然出现可比较的深链，再用 cognition-depth、credit/memory cuts、relation permutation、availability reversal 与 held transfer 做可选诊断；不得为取得现象预装 shortcut |
| SUBJECT-NN-06 | 在有限、相对混沌且不预装角色的 graph substrate 中，实体寻址候选、普通结算反馈与多步换 target 是否会自然出现 | v0.226 recording-only panel 已固定随机 graph 规则并保留命中/未命中；v0.227 只让显式 relation provenance 可被 selected event 消费；v0.228 保留 candidate target 地址，v0.229 只增加 opt-in neutral result-fact persistence；自然 candidate/address/result 暴露不等于 Goal、solver、value 或 `X/Y→A→B` 能力，通用 request/contest/transfer operator 仍缺 | 继续使用固定 seed/固定 tick 的 recording-only 观察；先按 A/B/C/D/E 审查 exposure、owner、relevance、selection、identifiability，不按命中率改 graph，不把 X/Y/A/B 链写成生成/资格硬门；自然轨迹出现后才可另立可选 observer cuts |
| SUBJECT-NN-07 | ThoughtEvent bounded arena 的 capacity、retention 与 parent ancestry 生命周期是否足以支撑 long-horizon ordered cognition | v0.232 panel 在 `capacity=12`、`retention=48` 时于 tick 150 因活动祖先保护 fail-closed；`capacity=64` 后 16 seeds×256 ticks 完成。v0.232.0 已在 strict ordered row 上按 descendant-first 级联清除 age-expired parent 的 descendants，并由 `validate_internal()` 检查 active parent 与 child-reference 计数；final-only T1–T8 窄路径保留旧 fallback/control 字节语义。该问题已从 shared owner 缺口降为已治理生命周期合同，不能解释为 SubjectVM 的求解 negative | 保持固定 capacity preflight 与 fail-closed 合同；下一步审查 persistent Goal/residual、candidate comparison 与通用 operator，不得按 A/B 命中率调容量或用静默丢 parent 代偿 |
| SUBJECT-NN-08 | ordinary world-intent/feedback 是否能在不引入窄 operator 的情况下保留 exact ObjectiveItem ancestry 并形成可复用的下一 tick 反馈接缝 | v0.236 修复 settlement fallback 遗漏 `objective_item_parent_ids` 的通用生命周期缺口；v0.237 在既有 ObjectiveItem owner 上增加 schema-gated exact settlement `event/tick/success` context，旧 schema/窄 control 保持不变；普通 target materialization、policy/mask/sampling、arbitration、settlement 与 ObjectiveEvent owner 已存在，但 generic request/contest/transfer/reproduction operator 仍未准入；`SHARE` 和继承的 `SubjectObjectIntentSystem` 只是 fallback/control | P0 先验证 parent/event/tick/stale/dead/remap/row-drift fail-closed、旧 checkpoint 空恢复、旧 schema 等价与新 schema 宽度；再判断是否存在可复用 generic operator；任何新 operator 另立中性 mechanism admission，不把 X/Y→A→B 写成生成或资格硬门 |
| PRED-ASSESSOR-01 | objective/world evidence 能否替代 manual prediction scorer | OA0 source contract与 pre-freeze diagnostic保留，未冻结 target | `HOLD_USER_REPRIORITIZED`；fresh `74501..74508` 继续禁止，不阻塞 SUBJECT-NN production work |
| VALUE-01 | residual/candidate relevance 如何形成内生 value 而非 designer reward；resource0 符号之外的价值形态（上下文条件/多坐标）能否被催化筛选 | Objective-Fact 与 signed residual 只描述事实/误差；SG-57 只关闭 resource0 bounded composition；固定价值 fixture/受控解释属中间件许可层，不进内生主张 | 主线等 carrier/addressing/candidate chain 存在后再定位；候选分支见 PROJECT_STATUS `[CANDIDATE BRANCH]`，逐分支独立准入；禁止固定 energy value 或 correct-target reward |
| SG-11 | high-confidence policy 下如何内生产生 alternative-Action exposure，并与 delayed credit / retained state 协同 | G4 static recoding 已资格，reversal 未资格；oracle exposure只证明 downstream sufficiency，既有局部 rescue 已冻结 | 当前 parked；未来恢复仍禁止 phase/correct-Action/oracle/latest/terminal selector |
| SG-10 | Shared ThoughtEvent single selected-event / finite working set 对一般 cognition 是否足够 | LRQ0/RBW0与 v0.230 关闭 bounded query/read 与 K≤4 同 activation token-block 接线；legacy route 仍单事件，跨 activation visited/excluded、fact-addressed K 选择、relation endpoint 与 R2 relation view 仍未合并为通用 consumer | 继续用自然轨迹暴露是否需要更强 working-set/consumer；不得 oracle 选正确 memory，也不得因 component 完成就宣称一般实体求解 |
| ENV-01 | 环境多元性是否足以支撑更一般主体能力 | 已有 multi-axis object/process/niche/custody substrate，正式多元资格仍 parked；PSR-01 曾因 substrate 符号类完全冗余中止，说明 fixture 可辨识性可退化 | 先推进主体 cognition；不得按 alive、谱系比例或单资源库存闭环调环境。R5 级 formal 前置：跨 fixture 家族迁移性诊断；符号类/结构冗余静态检查并入 fixture-health gate |
| LANG-01 | signal/communication 何时可称语言或认知 token | transport 与部分 communication substrate 已有，跨情境组合、指称与未见组合未资格 | 必须有符号置换、未见组合、因果使用与成本控制；不得把固定路标码叫词义 |
| TOPO-T0 | 固定拓扑在何种观察下可解锁结构变异审查 | 所有 lifetime 学习目前限于固定拓扑参数级；cognition gap 本身不构成新增 topology owner 的理由 | 解锁判据（预先冻结）：固定拓扑下出现可复现的"参数学习不足以关闭的 cognition gap"，且 A/B/D/E 解释已逐项排除；此时才准入独立 mechanism-admission review。继续禁止以扩 audit、selector 或阈值代偿 |
SUBJECT-NN-R3-COMPONENT | 图何时能**自己形成并学习发射** candidate operation（而非 caller/study 构造） | source review 已冻结断点与 A-E 竞争解释（v0.205_candidate_emission_review）：固定 query_token_ports 投影无 candidate 字段契约、无 emission 端口族/credit 载体、未执行 emission 无 world 信号，R3 residual 是唯一内生评估证据 | E1 已支持 exposure（4/4 seeds：coord0=energy 臂，coord1/2=partner 供给臂，角色集分离且过 tick 级置换零分布）；E2 已准入（v0.206 contract）：default-off token→candidate 生产 route 先行资格化，credit 载体与学习切片随后各自准入；仍禁止 harness 代答与 residual-as-value

### 2.1 `fb11f0d5` 最新提交审查：优先级与治理启动
本节只记录最新提交引入或暴露的治理问题，不把探针结果升级为主体能力。优先级含义：P0 会污染证据或可能造成共享运行时错绑，必须先冻结；P1 是进入下一主体/世界机制前必须关闭的 owner/contract 缺口；P2 是在重新申请 evidence 前补齐的可复现性要求。

| 优先级 | 问题 | 证据与判定 | 立即治理动作 |
|---|---|---|---|
| P0 | 消费观测量误命名 | **已治理（v0.221.0）**：原 `carrier_consumption_ticks=71` 已改名为 `ordinary_feedback_updated_targets`；runtime 另行记录 `staged_batches/rows` 与 `consumed_batches/rows`，自然探针显示四项 carrier 计数均为 0，而 `matched=0` 保持不变 | 保留 E6 探针 `recording-only`；不得把普通反馈更新数解释为 carrier 消费；下一步进入 P1 per-match staging/context 生命周期审查 |
| P0 | E3 行约定可歧义错绑 | **已治理（v0.221.0）**：载体快照 schema 升为 v2；builder 必须显式声明 `positional` 或 `indexed`，不再按 shape 猜测；normalized/builder 拒绝负行、越界、重复行及 structural-port 长度错配；同形状歧义与多行边界回归已覆盖 | 保留多实体自然消费冻结；下一步只审查 per-match staging/context 生命周期；不得把该修复解释为自然 carrier consumption |
| P0 | candidate target / cognition provenance 丢失 | **已治理（0.222.0）**：candidate ABI 保留 graph operation 的 `entity_reference_entity_ids` 与实际 `cognition_ordinals`；缺失的 legacy caller 不提供生产 target 证据 | 保持缺失/不一致时 fail-closed；进入通用 candidate→intent owner 后再重新申请 evidence |
| P0 | E6 settlement target 可能把 owner 当 target | **已治理（0.222.0）**：ObjectiveEvent snapshot 增加 stable `target_entity_ids`；`_auto_bind_emission_credit()` 仅使用 settled target provenance，owner ID 不再回退；subset rows 按 row 查找，缺失/歧义只计数 | 继续完成 per-match staging/context 生命周期审查；自然 E6 matched/staged/consumed 仍不是能力晋升证据 |
| P1 | E6 staging/context 生命周期未闭合 | 单行匹配会 stage 整个 snapshot；残差 latest sidecar 未明确一次性失效，无法证明 unmatched/expired carrier 不被消费 | 做 per-match staging、residual 清理与 multi-row/expiry cut 的 source review；不把 Part B 解释为已具备自然学习闭环 |
| P1 | world intent 仍不可结算 | canonical Action 没有增量执行 seam，参数化候选没有生产 target/argument 通道；`missing_context=60` 是 owner 缺口而非神经网络失败；已有 `SubjectObjectIntentSystem` 明确不是 Subject Graph consumer | 只扩展通用 intent owner/world resolver，让任意中性 proposal 有机会进入普通 arbitration/settlement；target/argument transport 与 stale/dead fail-closed 是架构门，但不要求网络生成 X/Y/A/B 或某个固定 Action；保持 `TOPO-T0` hard-blocked，不在主体内写 fixture-specific route |
| P1 | 参数化字段与 canonical Action 映射的通用 operator 语义仍开放 | **最小 transport 已治理（0.223.0）**：`ActionIntentBatch`/ObjectiveEvent 保留 stable target、bounded argument coordinates/values、cognition provenance；candidate Action 不匹配 policy Action 时不成为 selector；stale/dead fail-closed。arguments 仍是中性 payload，尚无 request/contest/transfer/reproduction 语义 | 保留 transport 为 default-off；若要增加通用 operator，另立 world-substrate mechanism admission，说明已有 evidence 为什么不足；不得按 A/B/energy 或繁殖 fixture 命名；窄 ABI 继续作为对照 |
| P2 | 探针 lineage 不足 | founder wiring、固定小图、无 target/source fingerprint 与独立 raw-only assessor；只能作边界诊断 | 补齐 lineage/assessment 合同后才可注册为可比较 evidence；当前 negative 和 recording-only 限定必须保留 |
| P2 | 把观察锚点倒写成生成/资格硬门 | 若把 `X/Y→A→B`、target permutation、availability reversal 或固定多步 cuts 写成实现必须满足的 support condition，网络会被反向训练/接线成窄 solver | 将这些保留为自然轨迹出现后的可选 observer 诊断；硬门只检查无 oracle、无第二 solver、身份不丢失、普通结算与 stale/dead fail-closed |

本轮治理已关闭 P0 target/provenance 与 cognition-order 错绑（0.222.0），并在 0.223.0 完成最小中性 world-intent transport；E6 per-match 生命周期与通用 operator 仍开放。`X/Y→A→B` 是能力边界的观察锚点，不是生成目标；已有窄实现保留为 default-off、fallback 或对照，不得接成新的主体生产 shortcut。该顺序不引入 priority scalar、stop owner、Goal owner 或第二套 solver。
### 2.2 `6519591f` 之后的 v0.224 治理：先分离事实回流与世界结算
本轮继续按架构缺口推进，不按 X/Y 繁殖例子倒推专用网络。优先级如下：

| 优先级 | 问题 | 判定 | 治理动作 |
|---|---|---|---|
| P0 | pre-mask residual 是否会被 settlement 成败位覆盖，或因 birth/death/row drift 错绑到别的实体 | **已关闭组件边界**：完整 activation row 对齐、one-shot 清理、stale/dead fail-closed；已有 pre-mask batch 不被 settlement bridge 覆盖 | 保留 residual 为普通 Objective-Fact；继续禁止 residual 改写 mask、sampling、arbitration 或 commit；任何新生命周期 owner 需另立审查 |
| P1 | 参数化 argument 是否会滑向窄 `ASK/CONTEST/energy` solver | **控制范围已冻结**：仅实现 role-neutral signed `SHARE` energy/raw-resource exchange，source/receiver capacity 由普通 world owner 结算；legacy/disabled 等价 | 将该能力单独登记为 default-off fallback/control；不得以 X/Y/A/B、固定 Action、priority 或 reward 扩展；通用 operator 另立 mechanism admission |
| P1 | proposer-facing relation endpoint 与物理 transfer direction 是否混淆 | **已关闭组件边界**：`owner/target` 保留关系 provenance，`source/receiver` 负责 energy/raw commit、delayed material feedback 与 benefit-flow 观察 | 保持两套 sidecar 分离；source/receiver 不可由 dense owner row 推断，缺失即 fail-closed |
| P2 | focused exchange/residual tests 是否被误读为自然 A→B 能力 | **未声称**：当前只验证中性 transport、容量、stale/dead、row drift 与 legacy equivalence；无自然轨迹、Goal persistence、candidate ranking 或 general solver 结论 | `X/Y→A→B`、permutation、reversal、cut 只作自然轨迹出现后的 observer 诊断；窄实现继续保留为 fallback/control |

v0.224 的实现与边界见 `docs/迭代/v0.224_参数化世界Intent与pre-mask资源交换治理.md`。本节不授权新增
Subject Graph 网络、第二 solver、priority scalar、semantic stop、Goal owner、designer reward 或
`TOPO-T0` topology owner。
### 2.3 `v0.225` 选中证据消费治理：先封身份生命周期，再观察自然现象
本轮关闭的是 R4 selected-event provenance 的共享 owner 缺口，不是 X/Y 任务能力。优先级如下：

| 优先级 | 问题 | 判定 | 治理动作 |
|---|---|---|---|
| P0 | selected event 是否可能被 newer latest event 或回收槽位旧 tag 错解释 | **已关闭（v0.225.0）**：按 exact `(row,event_id)` 查找；槽位 clear/re-tag 完全清除旧 tags；missing/stale/不对齐零写入 | 保持 exact identity 与 fail-closed 回归；不得回退 `latest_slot` 或按位置猜测 |
| P1 | world target provenance 是否能以中性方式重新进入 recall working set | **组件已支持**：显式 target entity/subject provenance 进入 ThoughtEvent identity sidecar，再由 selected consumer 经既有 `record_entity_references()` 写入；不伪造 fact，不推断 relation | 保持 default-off；继续实现/审查 explicit relation provenance 的通用消费，不把多 tags 共现解释为 A—B |
| P2 | focused ingestion 是否被误读成自然 Goal/solver 或 `X/Y→A→B` | **未声称**：R4/R5 与 v0.224 窄实现都是 mechanism/control evidence；自然轨迹尚需有限、相对混沌 graph substrate 的 recording-only 观察 | 仅记录自然是否出现类似链；permutation/reversal/cut 作为事后可选诊断，窄实现保留为 fallback/control，不设固定目标或资格硬门 |

v0.225 的中文设计源为 `docs/迭代/v0.225_选中证据working-set消费治理.md`。本轮不新增
Goal/solver/planner/value/priority/stop/topology owner，也不因自然轨迹尚未出现而追加 selector 或
专用 operator。
### 2.4 `v0.226` 自然轨迹 recording-only 治理：先观察，不把稀疏命中倒写成窄 solver
本轮的优先级是观察完整性与架构边界，而不是提高某个链的命中率：

| 优先级 | 问题 | 判定 | 治理动作 |
|---|---|---|---|
| P0 | observer 是否把 subject/entity、candidate/residual、ordinary route/settlement 错接 | **已关闭 observer-side 计数偏差**：`target_subject_id` 保持 subject 语义；无 target 的普通 Action 不计入 targeted success/failure；失败后换 target 只连接前后均有 target 的 ordinary route | 保持 exact row/target provenance、完整记录空/静默/歧义/失败；任何缺失 sidecar 不得从 owner row 猜测 |
| P1 | 有限随机 substrate 是否已经自然暴露可寻址候选与普通 world feedback | **仅 recording-only**：固定 panel 保留 addressed candidate、residual、ordinary targeted route 的命中与未命中；不存在自然 `X/Y→A→B`、Goal persistence 或稳定多步 solver 资格 | 继续固定 seed/tick 观察；命中与未命中都进入 panel summary，不按结果改变 graph 生成或增加 selector/operator |
| P1 | relation endpoint、candidate comparison 与 request/contest/transfer operator 是否仍由普通 owner 提供 | **开放 owner 缺口**：R2/v0.225 只提供 bounded identity/provenance，v0.224 `SHARE`/pre-mask 只是 fallback/control；不能从自然 target 暴露反推通用语义 | 若未来出现自然多步迹象，先做 source-first owner audit；增加通用 operator 必须另立 world-substrate mechanism admission，不按 X/Y/energy 命名 |
| P2 | 有价值的窄实现是否会因边界收紧被删除，或重新接成生产 shortcut | **保留**：R3/E2/E3/E4/E5/R5 与 v0.224 路径仍可作 default-off fallback/control 和对照 | 在 capability/decision/evidence claim boundary 中标记窄范围；不得用其 fixture 命中替代自然能力证据 |

v0.226 设计源为 `docs/迭代/v0.226_自然轨迹recording-only观察设计.md`，panel summary 为
`studies/d1z_subject_vm_natural_trajectory_observation_v1/panel_summary.json`。本轮不新增
Subject Graph 网络、Goal/solver/planner/value/priority/stop/topology owner；`X/Y→A→B`
仍是自然轨迹出现后的可读 observer 锚点，不是生成合同。
### 2.5 v0.226.0 active-row provenance 工程治理：先封错绑，再继续观察
本轮长跑暴露的是共享 runtime 的行身份问题，而不是自然链能力缺失。候选 batch 在静默/歧义过滤
后可能只保留稀疏 world rows；若把 world row 当作 activation batch position，会在 birth/death
压缩后把 token、eligibility carrier 或 trajectory target 绑到另一实体，甚至直接抛出
`KeyError`/`IndexError`。治理结论如下：

| 优先级 | 问题 | 判定 | 治理动作 |
|---|---|---|---|
| P0 | candidate/credit/trajectory 是否把 stable world row 当 dense position | **已关闭（v0.226.0）**：operation 真实 rows 贯穿 candidate ABI；row→position 只在 activation cohort 内解析；structural capture、emission snapshot 与 trajectory sidecar 均按 batch/operation 对齐 | 缺失或 stale provenance 一律 fail-closed；保留非连续 active-row 回归与长跑扫描；不得由 owner row、数组位置或 subject identity 猜目标 |
| P1 | 修复是否被误读为自然 solver 或提升窄实现 | **未改变能力边界**：修复只保证记录/载体完整性，未新增 Goal、relation inference、candidate comparison、request/contest/transfer operator 或 priority/stop owner | R3/E2/E3/E4/E5/R5 与 v0.224 SHARE/pre-mask 继续 default-off fallback/control；v0.226 panel 仍 recording-only，命中与未命中都保留 |

本轮 focused regression 与 seed `91003`、128 ticks 长跑均通过；该证据只支持 row/provenance
完整性，不支持自然 `X/Y→A→B`、Goal、solver、value 或 planning 资格。
### 2.6 `v0.227` selected relation provenance 治理：补显式消费，不生成关系语义
本轮关闭的是 R4 已准入 identity-only seam 的一个具体 owner 缺口：working set 已有
`record_relation_references()` 与 relation structural binding，但 selected ThoughtEvent
此前只消费 entity tags，显式 source/target/event provenance 在 recall 边界丢失。治理结论如下：

| 优先级 | 问题 | 判定 | 治理动作 |
|---|---|---|---|
| P0 | selected event 的显式 relation provenance 是否在 exact identity lookup 后丢失 | **已关闭（v0.227.0）**：ObjectiveEvent 的 source/target/event 及端点 subject 关系 sidecar 进入 bounded ThoughtEvent arena；selected event 仍按 exact `(row,event_id)` 查找，端点先走既有 identity-only entity owner，再写 relation slot | 维持 default-off；缺失、未来 tick、死/重映射（含 entity ID 被其它 subject 复用）端点或 relation rebind 一律 fail-closed；不得从 tag 共现推断端点 |
| P1 | relation sidecar 是否被误读为 relation meaning、candidate comparison 或 natural A→B solver | **未改变能力边界**：sidecar 只有稳定 event/endpoint identity 与 tick，神经输入仍只有 relation presence/age/endpoint slot one-hot | 继续审查通用 request/contest/transfer operator 与 candidate comparison；X/Y→A→B、目标置换/reversal/cut 只作自然轨迹出现后的可选 observer 诊断 |
| P2 | 现有窄实现是否因边界收紧被删除或接成生产 shortcut | **保留**：R3/E2/E3/E4/E5/R5 与 v0.224 SHARE/pre-mask 继续作为 default-off fallback/control | 在 capability/decision/evidence claim boundary 中标记窄范围，不以 fixture 命中解释自然能力 |

该切片复用 R4/R2 的既有 owner，没有新增 memory、Goal、solver、value、priority、stop 或 topology owner；下一缺口仍是通用 operator/candidate comparison，而不是补一个 X/Y 专用路径。
### 2.7 `v0.228` candidate result neutral persistence 治理
`54d7f5a1` 的 source-first 结论：P0 已关闭 graph candidate target 的 live identity-only 跨 activation 保留（stale/dead/remap/self/row drift fail-closed，不能写 current fact）；P1 仍缺 Goal/residual 并存、candidate comparison 与通用 operator；P2 不把自然 `X/Y→A→B`、permutation/reversal/cut 变成生成门。
Stop-first 依据 `route` mechanism admission（world-intent/R4/R5 evidence）；保留 R3/E2/E3/E4/E5/R5、v0.224 与其它窄实现为 default-off fallback/control，不新增 selector、solver、GoalNetwork、priority/stop、reward 或第二 memory。v0.231 治理按优先级登记：P0 关闭每个 ordered activation 的 candidate/residual staging 丢失与 active-schema input width 遗漏；P1 保持 graph emission order、same-tick immutable view 且不引入 comparison/Goal；P2 保留上述窄实现及 v0.225/v0.227 provenance、v0.226 recording-only、v0.230 multi-evidence 作为对照。下一步只观察 role-neutral panel 的自然暴露，`X/Y→A→B` 不作生成或资格硬门。

### 2.8 `v0.232.0` 最新提交后：ObjectiveItem / Goal-residual / 候选推进治理
v0.232.0 只修复 ThoughtEvent parent/child 生命周期，不能替代内容层 owner。本轮按优先级保留以下开放问题：P0——多个 candidate 与持久 fact/residual 是否能在同一 bounded address 面按 emission order 共存，以及下一 ordered operation 能否用 exact item/target sidecar 继续推进而不由 adapter 选 winner；P1——item 的容量、过期、row compaction、dead/remap、checkpoint/clone 是否 deterministic 且 fail-closed；P1——residual 必须继续是 Objective-Fact，窄 SHARE/R3/R5 只作 fallback/control；P2——`X/Y→A→B` 只作自然 observer 锚点，不作生成或资格硬门。
治理动作：复用 R2 working-set owner 增加 default-off、bounded、neutral ObjectiveItem；stable item/target/parent/Action/argument/ordinal 留在 structural sidecar，graph 只读 `presence/feasible/signed residual/age`，容量按 oldest emission order；v0.234 已补 configured exact item-reference sidecar binding，但 ordinary candidate continuation consumer 仍开放。禁止第二 memory、GoalNetwork、比较/priority/selector/solver/semantic stop。设计源为 `docs/迭代/v0.233_实体ObjectiveItem与候选推进治理.md`，机器状态为 `SUBJECT-NN-OBJECTIVE-ITEM-PROGRESSION`；旧 one-latest result、R3/E2/E3/E4/E5/R5、v0.224 与 recording-only panel 保留为对照。
### 2.9 `v0.235` exact item → ordinary candidate 推进治理
P0：exact item target 已经由 live owner slot 接入 ordinary candidate，Action/argument 仍来自图 token；item identity 只作下一 item 的 structural parent。P0：stale/dead/remapped/ambiguous/row-drift、item/direct-entity 冲突均 fail-closed，不从 dense row 或 observer 猜 identity。P1：focused/runtime 回归、治理检查与 bounded FULL（262 files、58/58 batches）通过；ObjectiveItem opt-in，旧 one-latest、R3/E2/E3/E4/E5/R5、v0.224 与 recording-only 继续作 fallback/control。P2：不把 transport 解释成 Goal/solver 或 X/Y 专用能力，`X/Y→A→B` 只作自然 observer 锚点；治理源为 `docs/迭代/v0.235_实体ObjectiveItem普通候选推进治理.md`。
本轮新增真实 ordered runtime 链 `exact item target → ordinary candidate → next item(parent=exact identity)`；仅登记 default-off engineering evidence，不运行自然资格 panel，也不按命中率反向调整网络。v0.236 的 P0/P1/P2 World-Intent source-first 优先级、机器 issue `ISSUE-SUBJECT-NN-WORLD-INTENT` 与历史 source 见 `docs/迭代/v0.236_实体WorldIntent通用反馈治理.md`；v0.237 feedback-context 增量权威见 `docs/迭代/v0.237_实体WorldIntent反馈上下文治理.md`；不新增 selector、Goal、semantic stop、第二 memory、solver 或 topology owner；同时，natural recording-only runner 已补齐 observer-side `intent_id`/candidate/ObjectiveItem-parent/target/argument/ordinal provenance join，记录时刻的 world-presence、重复/stale/无法 join 只作为证据完整性字段，不从 owner row 猜测、不反推 resolver 成功、不改 SubjectVM/world/generation、不提升自然 `X/Y→A→B` 资格，窄实现仍保留为 fallback/control/对照。面板后的优先级固定为：P0 关闭无 target 与 dense 空槽 `entity_id=0` 的 sidecar 错绑并保持双零；P1 只记录 16×256 中 13/16 candidate parent、13/16 residual parent 及空/静默/eviction/drop/ambiguous，不按比例调 graph/capacity/selector，继续审查通用 world owner；P2 保留 one-latest、R3/E2/E3/E4/E5/R5、SHARE/pre-mask、provenance、ordered lifecycle 与旧 recording panels 作为 fallback/control/对照，不接入主体 shortcut 或要求每个 source 命中。

### 2.10 `v0.237` World-Intent feedback-context owner 治理
本轮只治理可复用的事实关联缺口，不为繁殖例子补 operator：P0 普通 bridge 将 settlement 的 exact `event_id/tick/success` 写回同 row 的已有 parent，stale/dead/remapped/row-drift/zero identity fail-closed 计 drop；新 schema 仅暴露 per-item `present/success/age`，pre-mask residual 不覆盖、不比较、不排序，旧 schema 保持原宽度/行为。P1 focused owner/world regressions 与 impact-required bounded FULL（263 files、58/58 batches）均已通过，组件维持 default-off 工程边界；P2 继续 recording-only 保留自然 `X/Y→A→B` 的空/静默/冲突/失败/drop，不作资格硬门。既有 one-latest、R3/E2/E3/E4/E5/R5、v0.224 SHARE/pre-mask、provenance、ordered lifecycle 与 recording-only 路径保留为 fallback/control；不新增 ASK、CONTEST、TRANSFER、REPRODUCE、GoalNetwork、selector、planner、priority 或 stop owner。

### 2.11 `v0.238` 中性 target-switch 观察后的优先级治理
本轮只检查有限 substrate，不把“失败后换 target”写成生成目标。P0：唯一 `intent_id → ObjectiveEvent.entity_id` join，缺失/歧义/row drift 保持无法 join；P1：width-74/86 panel 均有 identity-bound failure 但 target-switch=0，不能区分 exposure、owner 或 identifiability；P2：value、selection、credit 未测试。

治理动作：固定 observer 协议并保留空、静默、失败、stale、eviction、parent-drop；不得按零结果调参、加入 A/B operator、comparison/selector/priority/stop，或把窄实现接成生产 shortcut。详见 v0.238 result/design owners；width-74 control 与既有窄实现保留为 fallback/control/对照。

### 2.12 `v0.239` 更宽 candidate 轨迹观察后的优先级治理

本轮修正 v0.238 的窄筛选：observer 同时保留 ordinary/non-ordinary candidate，不改变 SubjectVM/world。P0：只用显式 `policy_intent_id/intent_id → ObjectiveEvent.entity_id` 唯一 join，6 条无法 join 继续保留；P1：出现 16 条 folded different-target transition（4 个 source），但 `negative residual → different target=0`、`ordinary failure → different target=0`，且 1,885 条 residual sidecar unavailable；v2 analyzer 显示这 1,885 条全部是 source tick 无 residual sidecar，exact key 缺失/target mismatch/exact key 歧义均为 0，未把原因猜成 lifecycle 事件；P1：`cognition_ordinal`/emission order 只作 causal order，不是 priority scalar；P2：Goal/value/selection/深链压缩未测试。

治理动作：不把 transition 当 A/B、Goal、winner 或资格门，不调 graph/capacity/ports，不新增 comparison/selector/X/Y operator；已先在 study-local analyzer 增加 fail-closed 的 residual unavailable 原因计数，当前不修改 SubjectVM/world；后续只审查 producer/lifecycle recording seam、ordinal、parent/target lifecycle 的通用 owner。结果与设计 owner 为 `docs/results/SUBJECT_NN_WORLD_INTENT_CANDIDATE_TRAJECTORY_OBSERVER.md`、`studies/d1z_subject_vm_objective_item_trajectory_panel_v1/analyze_candidate_trajectory.py`、`docs/迭代/v0.239_实体WorldIntent中性candidate轨迹观察治理.md`；旧 target-switch observer、width-74 control 与其它窄实现继续作 fallback/control/对照。

### 2.13 `v0.240` X/Y→A→B 中性自然轨迹 panel preregistration

本轮把 v0.239 暴露的少量 target 地址变化扩展为独立、role-neutral、recording-only 观察，不把实验命名中的 X/Y/A/B 当作运行时角色。P0 是 candidate、residual、relation provenance 与 birth/death 是否能按同一 tick 对齐；P1 是有限随机 substrate 是否自然出现 proposer→A→B target transition；P2 是 Goal、比较、求解与深链压缩，本轮不测试。关系只接受 live working-set 的显式 event/source/target sidecar，residual 只接受 exact `(row, action, target, cognition_ordinal)`，缺失、歧义、stale、dead、remap、row drift、eviction、parent-drop 与 unjoinable 全部保留并 fail-closed。

冻结合同：`SUBJECT-NN-XYAB-NATURAL-TRAJECTORY`，schema `se-subject-vm-xyab-natural-trajectory-panel-v1`，独立 seeds `92101..92116`，每 source 512 ticks，24 initial entities、max 64、ObjectiveItem capacity=4、reference ports `(6,7,19,21)`、R4 K=2、ThoughtEvent capacity=64/retention=48、CPU backend 与普通 policy/world owners。study-local runner 已实现 live working-set relation sidecar、birth/death 与 residual-stage observer 字段，analyzer 及 synthetic exact-join/lifecycle tests 已通过；正式 panel 已完成且独立复核 16/16 report checksum、seed/tick/合同一致。结果为 18,725 条 identity-bound candidate、6 条 unjoinable、19 条 folded transition（5/16 seeds），其中 3 条带 negative residual observer 字段；ordinary failure→different target=0、relation bridge=0、lifecycle-marked residual absence=1,428、unknown/key mismatch/target mismatch/key ambiguity=0。结果只关闭 P0 recording seam 并暴露有限 target-address variation，不改变运行时，也不构成 X/Y→A→B、Goal、comparison、solver、value、selection 或深链压缩资格。不得把 X/Y/A/B、Goal、correct target/query/Action、energy value、reward、priority、selector、planner、solver 或 generic operator 注入主体、world、generation 或 candidate control；不得把 transition/relation/failure/residual 计数回流或用来调参。既有窄实现与旧 width-74/feedback panels 继续作为 fallback/control/对照。结果 owner：`docs/results/SUBJECT_NN_XYAB_NATURAL_TRAJECTORY_OBSERVER.md`。

### 2.14 `v0.240` 正式结果后的优先级治理

- **P0：已关闭本轮记录接缝。** proposer、residual、relation 与 lifecycle 均按显式 provenance
  exact join；缺失、歧义、stale、dead、remap、row drift、eviction、parent-drop 与
  unjoinable 继续 fail-closed。`relation bridge=0` 不是 relation 能力 negative。
- **P1：自然地址变化已暴露，但通用求解 owner 仍开放。** 19 条 folded transition 与 3 条
  negative-residual transition 只能说明有限 substrate 的 target-address exposure；由于
  ordinary failure→different target=0、relation bridge=0，不能命名为 failure recovery 或
  `X/Y→A→B`。下一动作是 source-first 审查可复用 relation consumer、Goal/residual 并存和
  ordinary feedback owner，不实现 X/Y/A/B 专用 operator。
- **P2：Goal、比较、value、selection 与深链压缩未测试。** 不以本 panel 的零结果或少量
  transition 调整 graph、capacity、ports、horizon、policy、learning，不新增 selector、
  priority scalar 或 semantic stop；已有窄实现继续作为 fallback/control/对照。
## 3. X/Y→A→B 当前识别问题
以下链是用于识别能力边界的观察锚点（若自然出现），不是要求网络预先生成的固定步骤：
```text
Goal: reproduction(X,Y) success
Fact/residual: X.energy insufficient
Memory/evidence: A participated in transfer; A—B relation
Candidate 1: ordinary interaction(target=A, resource=k)
Prediction 1: insufficient support
Candidate 2: ordinary interaction(target=B, resource=k)
Prediction 2: viable
World feedback: transfer/resistance/resource delta
```
若观察到类似轨迹，再用以下五类竞争解释定位断点；它们不是为了让网络过门而预装的 selector/cut：
1. **A exposure**：事实已经由 ordinary owner 产生，但没有进入 graph/working set；不得用 semantic adapter 修复；
2. **B owner**：ordered operation、entity/relation references、target/arguments 或 residual route 确实缺失；只能逐切片准入；
3. **C value**：计算链存在但网络不认为 residual/candidate 与 Goal 有关；不得固定 energy good/bad；
4. **D selection/learning**：深链可运行但没有被 credit/experience 压缩；不得用手写 shortcut 代替；
5. **E identifiability**：B 可能从 current observation 直接可见，或 harness/selector 替图选中；reciprocal entity/relation recoding 与 cuts 可作为事后诊断，但不是所有 world-owner 实现的固定准入门。
设计中的 A/B/energy/Goal 是 observer shorthand。runtime 可使用 ordinary Action enum、Objective-Fact coordinate、stable entity/event references 与连续 latent token，但不能收到 `correct_target=B`、`goal_satisfied`、`energy valuable`、correct query 或正确历史事件。
## 4. Request、顺序与截断

当前修正不寻找专门 `stop`：

- 低成本 cognition 中 request/operation 通常持续；
- R1 已让第一版逐 activation 只消费一条 operation；successive graph emission 的 `cognition_ordinal` 即 causal priority order；
- R1 operation silence 只控制 Shared Recall 是否消费，不 row-gate 剩余 cognition；
- fixed cognition budget、world boundary 与 ordinary compute cost 负责 yield，正常新 trace 为 `cognition_budget_exhausted`；
- `requested=false`/`stopped_no_request` 只是 legacy carrier/scheduler 事实，不是 completion claim；
- 若未来一次 activation 多输出，必须保存 graph causal emission order，adapter 不得排序或 argmax。

Goal、residual、candidate 与 recall evidence 的**并存能力仍未关闭**：R2/R4/v0.225 已有 bounded entity/relation reference table 与 selected identity-only ingestion，但不是通用 latent-item/Goal/candidate memory；relation 仍需 explicit provenance，selected token 也没有通用 candidate consumer。不得从“scheduler 会继续运行”或“A/B slot 可寻址”外推为“Goal 已被网络保持”或“A→B 已能求解”。
## 5. 深链压缩的资格边界

“训练后变浅”至少要同时满足：

- same held task/context 下完成相同或更好的 ordinary world outcome；
- executed cognition ordinals/recall operations 明显减少；
- B availability reversal 时能恢复深求解或换候选，而不是固定 B；
- entity/relation permutation 后保持功能映射；
- memory cut、credit cut、relation cut 分别产生预注册的选择性损害；
- observer 不进入 runtime selection/write。

单纯把历史 B 放入 current input、缓存 middleware winner、减少 scheduler max steps 或输出一个固定 Action，都不属于学习压缩。

## 6. 全局硬边界

- `TOPO-T0` hard-blocked；不得因 cognition gap 新增 topology owner。
- 不新增 `TeacherNetwork`、central critic、semantic reward、Q/planner/rollout、Goal bit、stop bit、Desire owner 或第二 memory。
- Objective-Fact 只描述发生的事实；prediction/feasibility residual 不给 coordinate 预设价值。
- probe/oracle 可作 observer 或验证 select 后链路，不能把 A/B、correct query/Action/target 写回主体。
- 第二次同类 negative 后回到 owner/exposure/identifiability review，不用更多 audit rounds 替代生产机制实现。
