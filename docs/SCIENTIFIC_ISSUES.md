# 当前科学问题
## 1. 职责
本文只登记仍会改变下一科学决策的问题。已关闭能力、冻结数字、历史 negative/invalid 与逐轮日志只查 `docs/results/` 和 machine ledgers；当前执行顺序查 `PROJECT_STATUS.md`。
## 2. 活动问题注册表
| ID | 当前问题 | 已知边界 | 下一合法动作 |
|---|---|---|---|
| SUBJECT-NN-01 | persistent Goal 如何在 candidate infeasible 后保留，并与 feasibility/prediction residual 并存 | policy mask 仍拥有最终 Action 权；v0.224 default-off pre-mask route 能回流普通 supply/demand residual，但没有 Goal owner，也不把 residual 变成 utility；v0.247 已完成 neutral item/result/entity/relation 的同 activation exposure，尚无 Goal 语义或 comparison owner | 保留 residual 为 one-shot Objective-Fact；继续补 Goal/candidate/evidence 的并存 owner 审查，不用 mask bypass、selector 或 fixed energy value 代偿 |
| SUBJECT-NN-02 | 图怎样在 A/B 等实体与 A—B relation 间形成可学习的地址与候选 | R2 已实现 bounded neutral entity/relation slot、partner fact ingress 与 exact-one graph reference binding；v0.225 已让 selected event 的 explicit identity provenance 通过 exact `(row,event_id)` lookup 自动写入 working set，并清理 recycled/stale tags；v0.227 又补齐显式 relation sidecar 的 exact consumer；v0.228 保留 graph candidate target 的 identity-only 地址，v0.229 在 opt-in schema 中再保留 neutral result facts，但不写 current fact；v0.238.0 修复 ObjectiveItem neural emission-order logical port 与 eviction 后物理 slot 复用的错位，v0.241.0 又让 explicit relation provenance 沿 candidate/residual/intent/snapshot/event 保持为 structural sidecar；relation endpoint 仍不能由 tags 共现推断，通用 Action operator 仍不存在 | **P0：**保持 relation provenance 的端到端 exact carrier、self/partial/stale/dead/remap fail-closed 与旧半配对兼容；**P1：**审查通用 relation consumer、persistent Goal/residual 并存和 candidate comparison；**P2：**permutation/remap/stale 作为可选诊断保留，不把 X/Y→A→B 变成生成门 |
| SUBJECT-NN-03 | 多个持续 cognition item 的优先顺序与 route 怎样表达 | R1 已实现 graph-emission ordinal/fixed budget；v0.245 在既有 request/carry 内补齐 default-off bounded exact event-id history，legacy single-exclusion 与 disabled route 保持等价；emission order/ordinal 仍是唯一因果顺序，不是 priority scalar | 保持 emission order 为唯一顺序；继续观察 evidence/addressability 与多 consumer route，不加 priority scalar/argmax/semantic stop |
| SUBJECT-NN-04 | prediction 怎样比较 `candidate(A)` 与 `candidate(B)` | R3/E2 窄 projection 与 v0.224 signed SHARE control 只提供 fixture/control 级 feasibility/residual/world settlement；v0.228 保留 graph-emitted target identity，v0.229 的 opt-in result channel 只保留每个地址槽最新的 presence/feasible/signed residual/age，仍不提供 candidate comparison、target-specific selector 或 operator 语义 | 维持窄 projection、resource exchange 与 candidate-result persistence 作为 fallback/control；继续让普通 policy 保持 mask/arbitration 权威，先补通用 residual/Goal 并存与比较 owner 审查，等待自然多候选轨迹后再做可选诊断，不预装 A/B |
| SUBJECT-NN-05 | 完整深链怎样经训练压缩成浅映射 | existing plasticity/PC0 transport可复用，但 production 没有 multi-operation trajectory learning contract；R5 仅是窄 fixture | 若自然出现可比较的深链，再用 cognition-depth、credit/memory cuts、relation permutation、availability reversal 与 held transfer 做可选诊断；不得为取得现象预装 shortcut |
| SUBJECT-NN-06 | 在有限、相对混沌且不预装角色的 graph substrate 中，实体寻址候选、普通结算反馈与多步换 target 是否会自然出现 | v0.226 recording-only panel 已固定随机 graph 规则并保留命中/未命中；v0.227 只让显式 relation provenance 可被 selected event 消费；v0.228 保留 candidate target 地址，v0.229 只增加 opt-in neutral result-fact persistence；v0.240/v0.241 已观察到稀疏粗粒度 target-address variation，可作为最低 `X/Y→A→B` 现象记录，但不等于 Goal、solver、value 或完整语义链，通用 request/contest/transfer operator 仍缺。生命周期可识别性仍是开放边界：正式 19 条 transition 中 17 条至少一端 `target_present_after_step` 不可用（仅 2 条两端均可见），v0.241 replay 为 21/23（仅 2 条两端均可见），所以当前只能称 address variation，不能称 live target switch | 继续使用固定 seed/固定 tick 的 recording-only 观察；先按 A/B/C/D/E 审查 exposure、owner、relevance、selection、identifiability，不按命中率改 graph，不把语义 X/Y/A/B 链写成生成/资格硬门；粗粒度现象已满足后，下一步转向可复用 owner 审查，不为重现其数量追加窄 operator |
| SUBJECT-NN-07 | ThoughtEvent bounded arena 的 capacity、retention 与 parent ancestry 生命周期是否足以支撑 long-horizon ordered cognition | v0.232 panel 在 `capacity=12`、`retention=48` 时于 tick 150 因活动祖先保护 fail-closed；`capacity=64` 后 16 seeds×256 ticks 完成。v0.232.0 已在 strict ordered row 上按 descendant-first 级联清除 age-expired parent 的 descendants，并由 `validate_internal()` 检查 active parent 与 child-reference 计数；final-only T1–T8 窄路径保留旧 fallback/control 字节语义。该问题已从 shared owner 缺口降为已治理生命周期合同，不能解释为 SubjectVM 的求解 negative | 保持固定 capacity preflight 与 fail-closed 合同；下一步审查 persistent Goal/residual、candidate comparison 与通用 operator，不得按 A/B 命中率调容量或用静默丢 parent 代偿 |
| SUBJECT-NN-08 | ordinary world-intent/feedback 是否能在不引入窄 operator 的情况下保留 exact ObjectiveItem ancestry 并形成可复用的下一 tick 反馈接缝 | v0.236 修复 settlement fallback 遗漏 `objective_item_parent_ids` 的通用生命周期缺口；v0.237 在既有 ObjectiveItem owner 上增加 schema-gated exact settlement `event/tick/success` context，旧 schema/窄 control 保持不变；普通 target materialization、policy/mask/sampling、arbitration、settlement 与 ObjectiveEvent owner 已存在，但 generic request/contest/transfer/reproduction operator 仍未准入；`SHARE` 和继承的 `SubjectObjectIntentSystem` 只是 fallback/control | P0 先验证 parent/event/tick/stale/dead/remap/row-drift fail-closed、旧 checkpoint 空恢复、旧 schema 等价与新 schema 宽度；再判断是否存在可复用 generic operator；任何新 operator 另立中性 mechanism admission，不把 X/Y→A→B 写成生成或资格硬门 |
| SUBJECT-NN-09 | 有认知内容但无 Action candidate 的 ordered operation 如何与 residual/entity/relation evidence 共存 | v0.243/v0.246 已复用既有 ObjectiveItem owner 完成 default-off neutral cognition-item persistence 与窄 residual 路由解耦；v0.247 composite input 已通过 focused、治理与 shared-runtime FULL，使三类中性 facts 可同时暴露，但不提供 Goal 语义、比较或优先级 | **P0 carrier/exposure 治理已完成；**继续审查 Goal/residual 并存、candidate comparison 与通用 operator；自然 X/Y 实验与报告仍暂缓，不把该实现外推为 Goal 或 solver 能力 |
| SUBJECT-NN-10 | 多证据 recall 如何跨 activation/tick 保持 visited/excluded、身份与时序，使 evidence→next operation→further recall 可复用 | v0.245 已选择方案 A，在既有 request/carry 内实现 default-off bounded exact event-id history（容量 `[1,16]`）、`source_tick`/`carry_serial`、strict-prior/same-tick、owner remap/death/expiry/eviction/drop 与 checkpoint/clone/cost accounting；v0.259 又沿真实 observation→carry→strict-prior→feedback→graph→commit 链复核 `min_age=1`、same-tick internal rejection、commit-after-stage、age/one-shot/source exclusion；`SubjectVMRecallVisitedSet` 仍不是 runtime owner，legacy single-exclusion/K=0/disabled 保持等价 | **P0 治理实现已完成；**时序合同复核通过，继续验证多 activation 的可识别性与自然 exposure，但自然 X/Y 实验和轻量报告仍 HOLD；不以报告命中率追加 selector、第二 memory 或窄 operator |
| SUBJECT-NN-11 | neutral cognition-item persistence 是否错误依赖 pre-mask candidate-residual 窄路由 | v0.243 owner 已能保存无 Action operation，但生产适配器在 residual ingress 或 pre-mask 关闭时提前返回，导致同一 graph operation 没有 owner-issued 地址，混淆 carrier 缺失与主体未生成内容 | **P0 治理已实现：**将既有 item owner 调用与 residual evaluation 解耦；objective-item schema 开启时无 Action operation 仍按 emission order 持久化，窄 residual、policy、world 与 sidecar 语义保持不变。focused/治理/core FULL 已通过，继续审查 Goal/residual 并存与自然 exposure；不得新增 selector、priority、Goal、第二 memory 或专用 operator |
| SUBJECT-NN-12 | graph operation 已发出 entity/relation address，但 Shared Recall consumer 是否丢弃 structural provenance，导致组合能力与 exposure 缺口不可识别 | v0.247 composite input 只保证同一 activation 同时暴露中性 facts；v0.248 已治理同 activation consumer，但跨 tick carried request 仍需按当前 working-set lifecycle 复核 | **P0 治理已完成：**default-off addressed-operation schema 已复用既有 request/ThoughtEvent arena，以 entity tag 与 relation event ID 的显式 strict-prior 交集消费地址；v0.249 又在 `SubjectVMRuntime.activate()` 复核当前 entity/subject 与 relation-event view，target death/remap、relation clear/eviction、row drift 或 view 缺失均 `address_invalid`/零选择。focused、shared-runtime bounded FULL 与治理检查通过；自然 X/Y、OA0 live rerun 与轻量报告继续 HOLD，不新增 selector、priority、Goal、第二 memory 或专用 operator |
| SUBJECT-NN-13 | ObjectiveItem target sidecar 与 neutral item facts 是否存在神经输入不可识别的断裂，导致同一 residual 绑定 A/B 时 graph input 完全相同 | owner 已保存 target entity/subject identity，但旧 `neural_objective_item_values()` 只输出 `present/feasible/residual/age`；source-first 置换复现显示 entity/item/完整输入不变，sidecar 只有在输出/observer seam 才可见 | **P0 组件治理已完成：**既有 working-set owner 内的 default-off target-slot one-hot input ABI 已实现；stable identity、subject、Action、parent、ordinal、provenance 仍留 sidecar，旧 schema 与 disabled/legacy 等价。stale/dead/remap/ambiguous 全零、width/name/checkpoint/clone、legacy/composite 回归、治理检查、compileall 与 shared-runtime core FULL（269 files、58/58 batches，`complete=true`、`passed=true`，source fingerprint `40cbe71f…`）通过；只关闭中性输入可识别性接缝，不提升 Goal/residual/value/comparison/solver 或自然实体求解资格。自然 X/Y、OA0 live rerun 与轻量报告继续 HOLD，不新增 selector、priority、Goal、第二 memory 或专用 operator |
| SUBJECT-NN-14 | ObjectiveItem parent ancestry 是否存在神经输入不可识别的断裂，导致不同 continuation chain 的相同 item facts 与 target binding 完全相同 | v0.250 只把 target sidecar 暴露为 entity-slot one-hot；parent identity、emission-order ancestry 与 item lifecycle 仍只在 structural sidecar，图无法区分“沿哪个 retained item 继续”与并列 item | **P0 组件治理已完成：**复用既有 ObjectiveItem/working-set owner，default-off ancestry schema 在 target segment 后追加 logical emission-order item-slot parent one-hot；唯一 exact parent 才置位，parentless/stale/dead/remapped/evicted/ambiguous 全零。该组件不提升 Goal/residual relevance、comparison、priority、solver 或自然 X/Y 资格，自然实验与轻量报告继续 HOLD |
| SUBJECT-NN-15 | ObjectiveItem 与来源 ThoughtEvent/latent operation 是否缺少通用 exact identity，使相同 neutral item 字段的不同 latent provenance 无法安全重入 | source-neutral 对照确认 `_record_objective_item_operations()` 与 internal/final ThoughtEvent commit 分属不同 owner；legacy/opt-in ObjectiveItem 输入与 Shared Recall request 均不含 item→source exact join。ordinary parent-item→final-event feedback 只覆盖 candidate 例外，no-Action/internal ThoughtEvent 仍有 generic gap | **P1 generic carrier 组件已支持：**v0.256 以 owner-issued item handle→pending metadata→成功 internal/final ThoughtEvent commit 的 exact structural binding 补齐 source join；source event ID/tick/kind 不进入 neural float，event/item 失效、row drift、tick mismatch、eviction、ambiguous 均 fail-closed。271-file/59-batch bounded FULL 与 focused/governance/version checks 通过；仍不提供 source-token semantics、Goal、selector、第二 memory 或 X/Y 专用能力，相关自然实验与轻量报告继续 HOLD |
| SUBJECT-NN-16 | natural candidate 是否能在同一条 ordinary world-intent 上同时暴露 target 与 argument，形成既有 E4 exact binding 所需的联合 evaluation context | v0.262 recording-only panel（8×64）记录 target-only 471、argument-only 1,462，但交集为 0；`matched/staged/consumed=0/0/0`。v0.263 supplied-fixture contract 又确认现有窄 SHARE owner 在 context 已提供时可完成 transport→ObjectiveEvent→E4 exact binding；v0.264 operation-level producer audit 进一步记录 15,861 个 emitted rows 中 597 个 entity+argument、1,462 个 exact Action+argument，但 entity+exactly-one Action+exactly-one argument 仍为 0，且 candidate key reconciliation failures=0；v0.265 controlled downstream contract 则证明 supplied target sidecar 下 ordinary consequence→E4 exact bind→E6 next-activation consumption 可闭合。因此当前仍支持 natural producer/co-exposure gap，而不是 world transport 丢字段；这是 exposure/identifiability 边界，不是 learning 或 selection negative；不得把 controlled sidecar 回写为 natural exposure | 保持 natural panel、producer audit 与 controlled contract 证据分离；继续独立验证 natural exposure、lifetime learning 与客观 lifecycle selection；催化筛选继续 HOLD |
| SUBJECT-NN-17 | single-parent clonal heredity 的横向组合缺口如何以最低人工假设进入 two-parent heredity，并让 globally available structural branches 在不使用 hidden mate oracle 的前提下真正进入 local reproductive access | v0.521 将 natal dispersal failure定位到 contact conversion；v0.522 source-first owner review 进一步确认现有 stable target transport、current detected partner identity、address persistence、ordinary paid locomotion 与 object-bearing mediation先例均已存在，但 `MOVE_SOCIAL` 仍是 trust-group common-gradient movement，stable entity target 不影响 direction。最小未覆盖 seam 是 current-observed entity address→locomotor bearing，而不是 mate selector | **P0：**`PREFLIGHT_SUBJECT_GRAPH_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_MEDIATION`；只机械验证 parameterized `MOVE_SOCIAL(target_entity)`：Action不重采样、target必须当前检测可见、retained address fail-closed无GPS、unparameterized语义/既有movement cost保持；不实现shared runtime、不调distance/cost/radius/mutation、不用hidden structure/genotype/lineage/fitness；Selection/V7继续HOLD |
| ISSUE-SUBJECT-NN-E6-CONTINUOUS-PROBE | E6 continuous probe 能否识别 natural emission-carrier consumption，还是仍被 missing evaluation context 与 carrier staging lifetime 混淆 | v0.220 probe 的自然 settlement 仍缺参数化 Objective-Fact evaluation context，`matched=0` 必须保留；v0.261 已在 default-off runtime 中实现 per-match subset、serial、expiry/drop、row/owner remap、checkpoint/clone 与 accounting；v0.263 只验证 context 已提供时现有窄 SHARE owner 的合同，v0.265 又在 study-local controlled arm 验证 E6 `matched=1→staged=1→consumed=1` 与 cut fail-closed，但二者都不产生 natural context 或 natural learning evidence | 保持 natural recording-only 边界；若恢复自然消费，仍需独立验证 natural exposure、lifetime learning 与 ordinary-consequence cross-generation selection；不得把 v0.261 component、v0.263 supplied fixture、v0.265 controlled contract 或催化环境中的客观结果直接写成 reward/value |
| ENGINEERING-FROZEN-SOURCE-PIN-01 | frozen experiment 的 `source_identity` 如何在共享 runtime 的 default-off 演进后保持可复验，而不改写历史 target/结果 | `PRED-OA0` target 仍绑定 `49ff7f6d` 时的 `src/se/subject_vm/runtime.py` SHA；v0.245 生命周期实现只在 disabled/default-off 路径外增加 carrier，但当前 `verify_target()` 已 fail-closed。该失败是冻结合同/可复验性问题，不是 OA0 机制结果或 X/Y negative | **P0 治理实现完成：**选择历史 source snapshot；`src/se/historical_target_provenance.py` 现在能按显式 commit 验证并物化无 `.git` 临时树，`scripts/run_pred_oa0_historical_reproduction.py` 仅从该树运行旧 runner/独立 assessor。严格 live guard、旧 target/报告/canonical identity 保持不变；历史复现不等于当前代码复验，OA0 与自然 X/Y 报告继续 HOLD，后续只可在新 target/新复验合同下重新评估 |
| PRED-ASSESSOR-01 | objective/world evidence 能否替代 manual prediction scorer | OA0 bounded fresh panel 与 independent raw-only assessor 均 8/8 全门支持；只关闭一个 prediction-aspect transport 切片，其他 assessor 来源与 Goal/usefulness 仍开放 | 保留该窄能力为 fallback/control；不要把 objective residual 外推为 reward/value 或自然 Goal。后续主体工作继续审查可复用 Goal/residual/实体求解 owner，若新实验出现 stop condition 先搁置结果并治理，不调 gate 或新增窄能力 |
| VALUE-01 | residual/candidate relevance 如何形成内生 value 而非 designer reward；resource0 符号之外的价值形态（上下文条件/多坐标）能否被催化筛选 | Objective-Fact 与 signed residual 只描述事实/误差；SG-57 只关闭 resource0 bounded composition；固定价值 fixture/受控解释属中间件许可层，不进内生主张 | 主线等 carrier/addressing/candidate chain 存在后再定位；候选分支见 PROJECT_STATUS `[CANDIDATE BRANCH]`，逐分支独立准入；禁止固定 energy value 或 correct-target reward |
| SG-11 | high-confidence policy 下如何内生产生 alternative-Action exposure，并与 delayed credit / retained state 协同 | G4 static recoding 已资格，reversal 未资格；oracle exposure只证明 downstream sufficiency，既有局部 rescue 已冻结 | 当前 parked；未来恢复仍禁止 phase/correct-Action/oracle/latest/terminal selector |
| SG-10 | Shared ThoughtEvent single selected-event / finite working set 对一般 cognition 是否足够 | LRQ0/RBW0与 v0.230 关闭 bounded query/read 与 K≤4 同 activation token-block 接线；legacy route 仍单事件，跨 activation visited/excluded、fact-addressed K 选择、relation endpoint 与 R2 relation view 仍未合并为通用 consumer | 继续用自然轨迹暴露是否需要更强 working-set/consumer；不得 oracle 选正确 memory，也不得因 component 完成就宣称一般实体求解 |
| ENV-01 | 环境多元性是否足以支撑更一般主体能力 | 已有 multi-axis object/process/niche/custody substrate，正式多元资格仍 parked；PSR-01 曾因 substrate 符号类完全冗余中止，说明 fixture 可辨识性可退化 | 先推进主体 cognition；不得按 alive、谱系比例或单资源库存闭环调环境。R5 级 formal 前置：跨 fixture 家族迁移性诊断；符号类/结构冗余静态检查并入 fixture-health gate |
| LANG-01 | 个体间 signal/structured knowledge 何时成为统一 Subject Graph 内可演化的信息流，而非 legacy copy/固定通信基线 | legacy exact-context knowledge transfer 可因果改变 zero-direct-sample recipient Action；role-neutral carrier/physical transport/receiver/target-selection 与 SubjectVM knowledge-response ingress 组件存在，但 unified evolved knowledge lifecycle、跨情境组合/指称、稳定 communication selection direction 均未资格 | recombination admission 后单独审查 representation/provenance/corruption/verification、sender/receiver/storage/attention/routing 成本与 ingress cuts；禁止第二 cognition network、free teacher、correct query/value 注入；语言资格仍需符号置换/未见组合 |
| TOPO-T0 | 固定拓扑在何种观察下可解锁结构变异审查 | 所有 lifetime 学习目前限于固定拓扑参数级；cognition gap 本身不构成新增 topology owner 的理由 | 解锁判据（预先冻结）：固定拓扑下出现可复现的"参数学习不足以关闭的 cognition gap"，且 A/B/D/E 解释已逐项排除；此时才准入独立 mechanism-admission review。继续禁止以扩 audit、selector 或阈值代偿 |
| SUBJECT-NN-R3-COMPONENT | 图何时能**自己形成并学习发射** candidate operation（而非 caller/study 构造） | source review 已冻结断点与 A-E 竞争解释（v0.205_candidate_emission_review）：固定 query_token_ports 投影无 candidate 字段契约、无 emission 端口族/credit 载体、未执行 emission 无 world 信号，R3 residual 是唯一内生评估证据 | E1 已支持 exposure；E2 已准入 default-off token→candidate 生产 route；仍禁止 harness 代答与 residual-as-value |
历史 v0.221–v0.244 的逐轮治理记录已退出本活动 owner，详情保留在对应 `docs/迭代/`、`docs/results/` 与 machine ledgers；这里仅保留仍影响下一决策的活动问题与当前 source-pin 处置。
### 2.18 `v0.245` 方案 A 落地：只关闭 bounded evidence carrier
v0.245 在既有 ThoughtEvent arena/request/carry 边界内落地
`bounded-evidence-lifecycle-next-activation-recall-carry-v1`。carry 以 stable
entity/subject 映射恢复 row，保存 oldest-to-newest exact event-id history；R4/ordered
continuation 把一个 activation 的全部 selected IDs 传入下一 request，history 仅作为
中性地址过滤。容量满时 oldest-first eviction 有明确计数；future/same-tick、tick gap、
owner mismatch、death/remap、expiry/ambiguous shape、serial mismatch 均 fail-closed，且
runtime-owned lifecycle accounting 记录 drop/eviction/cost。
focused lifecycle、legacy-equivalence、checkpoint/clone 与原有 QC0/R4/MS0/ObjectiveItem
回归通过后，该问题只从“owner/ABI 缺口”降为“可选自然 exposure 评估”；它不证明 Goal、
candidate comparison、failure recovery、A/B solver 或 trajectory compression。自然
X/Y 报告继续 HOLD，既有窄实现仅作为 fallback/control/对照。
### 2.19 `PRED-OA0` frozen source-pin 阻塞：先治理可复验性，报告 HOLD
v0.245 的生命周期代码是共享 `runtime.py` 的 default-off 扩展。它没有把 Goal、正确
对象或实验答案送入主体，但会使 v0.200/PRED-OA0 frozen target 中绑定的旧
`source_identity` 与当前工作树不一致。`verify_target()` 已按冻结合同拒绝该状态；因此
OA0 research rerun 的失败必须被视为持久的 P0 工程治理问题，而不是通过更新 target
SHA、改写结果或放宽 verifier 来“修绿”。core bounded FULL 已将 OA0 移出，不能据此恢复
OA0 或自然 X/Y 报告。
治理顺序：

1. 保留旧 target、诊断/开发报告和 canonical identity byte-exact；不把当前 runtime
   的行为重跑结果覆盖历史 evidence；
2. 在独立 source snapshot 或明确的 default-off compatibility contract 之间择一，证明
   OA0 的 disabled path 与冻结执行源等价，并让 verifier 能区分历史复现与当前代码；
3. 只有 source-pin 合同完成且 OA0 research rerun 恢复后，才重新评估是否需要任何报告
   动作；自然 X/Y 轻量报告在此之前保持 HOLD。
### 2.20 source snapshot 治理实现：历史复现与 live rerun 分离

本轮选择历史 source snapshot，而不是改变 `verify_target()` 的严格 live source guard。
`verify_historical_target_source_identity_at_commit()` 要求 target bytes 与完整
`source_identity` 在明确的 `49ff7f6d885090696f0b399628db56416f86d30a` 同一提交中共存；
`materialize_git_source_snapshot()` 以无 `.git` 的临时 tree 供复现。OA0 专用入口
`scripts/run_pred_oa0_historical_reproduction.py` 在该 tree 的 `PYTHONPATH` 下分别执行
历史 development runner 与 independent raw-only assessor，并把输出标记为
`historical_reproduction`、`current_live_rerun_eligible=false`。

因此 G015 的历史完整性证明、历史复现和当前 live rerun 现在是三个不同层次：G015 不替代
study-local `verify_target()`，历史复现不刷新旧报告，当前 source mismatch 仍必须
fail-closed。治理实现不增加 Goal、priority、selector、comparison、solver 或任何
X/Y 专用 operator；OA0 与自然 X/Y panel/轻量报告继续 HOLD，下一步回到当前网络的
可复用 owner 与能力边界审查。
### 2.21 v0.248 operation address consumer 缺口：先治理 exposure，报告 HOLD

v0.247 的 composite input 解决了多个 neutral segment 不能同 activation 共存的问题，
但没有解决 operation structural address 的消费问题。当前 graph 可以在 operation token
对应的 entity/relation port 上发出 exactly-one address，`bind_operation_references()` 也能
解析 stable entity/relation sidecar；然而旧 `as_recall_request()` 只把 token/query mask
送入 Shared Recall，导致历史选择完全看不到该 address。这个断点属于通用 B-owner/consumer
缺口，不应再用 X/Y 命中率判断。

治理只增加一个 default-off addressed-operation schema，并在既有 ThoughtEvent arena 上
按显式 entity tag、relation event ID 做 strict-prior 过滤；entity 与 relation 同时出现时
取交集，地址无效时零选择。排序、相似度、`cognition_ordinal` 因果顺序、legacy request
ABI 与旧 schema 保持不变。focused entity-only/relation-only/intersection/invalid 回归
先行，bounded FULL 与治理检查完成前，自然 X/Y、OA0 live rerun 和轻量报告均保持 HOLD。

### 2.22 v0.249 carried address 生命周期缺口：先复核当前 view，报告 HOLD

v0.248 关闭的是 address sidecar 从 graph operation 到 Shared Recall 的同 activation
consumer seam；source-first 沿真实 adapter→`consume_carried_recall_request()`→
`SubjectVMRuntime.activate()` 调用链继续检查时发现，carry 只按 owner entity/subject
重新映射 row。若下一 tick target 已死亡、subject 已 remap、relation endpoint 被清除或
relation slot 被驱逐，旧 entity/relation address 仍可能进入 arena，导致 stale exposure
与真正的 graph 组合失败不可区分。

该问题属于现有 working-set/Shared Recall owner 的通用 lifecycle seam，不是 Goal、value、
candidate comparison 或 X/Y 专用 operator。v0.249 复用当前 immutable view 做 entity/
subject 与 relation-event 存在性复核；view 缺失、row drift 或不唯一匹配只置
`address_invalid`，Shared Recall 零选择。focused runtime.activate 集成回归、v0.248
address/lifecycle/ordered/composite/ObjectiveItem/legacy 回归、治理检查与 bounded FULL
完成后，问题按 P0 关闭为组件治理；自然 X/Y、OA0 live rerun 与轻量报告仍 HOLD，下一步
只继续审查可复用的 Goal/residual/evidence 组合 owner，不按实验现象追加窄能力。

### 2.23 v0.250 ObjectiveItem 目标绑定不可识别：中性输入接缝已治理，报告继续 HOLD
v0.249 后沿 `SubjectVMEntityRelationWorkingSetView` 、`build_objective_input_ports()` 与 `SubjectVMRuntime.activate()` 复核发现：ObjectiveItem owner 虽保存 `target_entity_id/target_subject_id`，旧神经输入却只暴露 `present/feasible/signed residual/age`。同一 owner row 中 A/B slot 仅交换 item target 时，entity/item/完整 graph input 逐项相同，只有 sidecar 能区分 A/B；这是通用 signal binding/identifiability 缺口，不是 Goal、value、comparison 或 X/Y operator。
治理复用既有 bounded working-set owner，准入 default-off `objective-entity-relation-objective-item-address-input-ports-v1`：每个 item 追加 entity capacity 宽度的 target-slot one-hot，只在 `(entity_id, subject_id)` 当前唯一匹配时置位，unbound/stale/dead/remapped/slot-missing/ambiguous 全零。stable identity、subject、Action、parent、ordinal、arguments、provenance 仍是 sidecar；旧 schema、checkpoint/clone、disabled payload 与 emission-order/capacity/retention 不变。

focused invalid-target、legacy/composite/checkpoint/clone 回归、compileall、治理检查与 shared-runtime core FULL 已完成：269 个 core files 的 58/58 batches 均通过，报告 `complete=true`、`passed=true`，source fingerprint 为 `40cbe71fe40b1c554e523916ef8f66f7f336900c569e28db336f919f0fec5f36`。因此 SUBJECT-NN-13 按中性输入可识别性组件关闭；该结果只确认现有 owner 能以 fail-closed 方式把 target sidecar 暴露为当前 entity slot，不提升 Goal persistence、residual relevance、candidate comparison、failure recovery、relation inference、generic operator、solver 或深链压缩资格。自然 X/Y、OA0 live rerun 与轻量报告继续 HOLD。

### 2.24 v0.251 ObjectiveItem parent ancestry 不可识别：先治理输入接缝，报告继续 HOLD
v0.250 target-slot 暴露后，source-first 沿 `ObjectiveItem owner → normalized view → neural_objective_item_values() → build_objective_input_ports()` 发现 parent identity 仍只在 sidecar；不同 continuation chain 的相同 item facts 与 target slot 对 graph 完全相同，无法区分 ancestry exposure 缺失与网络未使用 ancestry。这是通用 signal binding/identifiability 缺口，不是 Goal、value、comparison 或 X/Y operator。
治理复用同一 bounded owner，准入 default-off `objective-entity-relation-objective-item-ancestry-input-ports-v1`，在 target entity-slot one-hot 后追加 retained logical emission-order item capacity 的 parent-slot one-hot；唯一 exact parent 才置位，parentless/stale/dead/remapped/evicted/row-drift/ambiguous 全零，stable identity/Action/arguments/ordinal/provenance 与旧 schema、checkpoint/clone、disabled、emission order、same-tick view、生命周期不变。停止/支持合同见 `docs/迭代/v0.251_实体ObjectiveItem父项槽绑定治理.md`；focused builder/runtime、compileall、治理和 shared-runtime FULL 完成前不恢复自然 X/Y、OA0 live rerun 或轻量报告，即使通过也只关闭 ancestry 输入可识别性，不提供 Goal、comparison、failure recovery、solver 或实体求解资格。

### 2.25 v0.252 ObjectiveItem 候选上下文不可识别：先治理输入接缝，报告继续 HOLD
v0.251 后 source-first 复核确认同 facts/target/parent/residual 下改变 Action/argument 时旧 graph input 不变；default-off candidate-context schema 只追加 bounded Action/coordinate/value 中性段并对越界、invalid、stale、ambiguous 全零。合同见 `docs/迭代/v0.252_实体ObjectiveItem候选上下文绑定治理.md`；focused、compileall、治理与 shared-runtime FULL 已通过，仍不恢复自然 X/Y、OA0 live rerun 或轻量报告，也不提供 Goal、comparison、solver、value 或专用 operator。

### 2.26 v0.253 ObjectiveItem relation context 不可识别：组件已治理，实验与报告继续 HOLD
v0.252 后 source-first 置换确认同一 ObjectiveItem facts/target/parent/Action/arguments/residual 在不同 explicit relation event 下仍产生相同旧 graph input；这是通用 relation-context signal exposure/identifiability 缺口，不是 relation inference、Goal、energy value、comparison 或 X/Y 专用 operator。
治理复用既有 `SubjectVMEntityRelationWorkingSetOwner`，新增 default-off `objective-entity-relation-objective-item-relation-context-input-ports-v1`，在既有中性段后追加 bounded relation-slot one-hot；仅当前 `(slot,event_id)` 精确匹配才置位，mismatch、stale/dead/remapped/evicted、越界、空或 ambiguous 全零，clear/eviction 同步清理 item sidecar。slot 顺序只表示结构位置而非 priority，event/endpoint/subject/provenance 仍留 structural sidecar；focused 56 项、compileall、治理检查、版本一致性与 shared-runtime FULL（270 core files、58/58 batches，`complete=true`、`passed=true`，source fingerprint `22eae4ede138084fbee384fffaf11bd4a089dd8444c893fa605b3fdcc7bc38f2`）通过。不新增 relation memory、selector、Goal、comparison、solver、failure recovery 或专用 operator，已有窄实现保留为 fallback/control/对照，自然 X/Y、OA0 live rerun 与轻量报告继续 HOLD。

### 2.28 v0.264 natural producer/co-exposure 审计：transport 已对齐，联合 producer 仍缺
v0.264 在同一 `91001..91008`×64 recording-only panel 上直接读取 runtime-owned emitted operation。15,861 个 operation rows 全部可见；2,097 个带 stable entity sidecar，597 个同时有 entity+argument，1,462 个同时有 exactly-one Action+exactly-one argument，但 entity+exactly-one Action+exactly-one argument 为 0。5,770 个 candidate 全部能以同 tick 的 `(row,cognition_ordinal)` 回溯到 emitted operation，reconciliation failures 为 0；因此当前证据不支持 target/argument 在 candidate/world transport 中丢失，更精确地指向自然 random substrate 的 row-local producer/co-exposure gap。

该 audit 仍是 observer-only：不新增 producer、selector、Goal、reward、comparison 或 semantic stop，不跨 operation 拼接字段，不放宽 E4 exact join，也不产生 E6 learning、lifecycle selection 或催化资格。v0.265 已在 supplied target sidecar 下单独验证 downstream E6 `matched=1→staged=1→consumed=1` 与 cut fail-closed；这不改变 natural producer/co-exposure gap。若需要 shared-runtime owner，必须有新的 unexplained evidence 与独立 mechanism-admission，不能由本 audit 或 controlled contract 直接准入。
## 3. X/Y→A→B 当前识别问题
以下链是用于识别能力边界的观察锚点。当前只要出现其中可由稳定 provenance 支持的粗粒度 target-address 现象，就记录为最低限度的 `X/Y→A→B` 类 exposure；这不是要求网络预先生成固定步骤，也不把现象提升为 Goal、relation inference、比较或求解资格：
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

Goal、residual、candidate 与 recall evidence 的**语义并存能力仍未关闭**：v0.247 只让同一 graph activation 同时看到三类 neutral features，仍不是通用 latent-item/Goal/candidate memory、comparison 或 consumer；relation 仍需 explicit provenance，selected token 也没有通用 candidate consumer。不得从“scheduler 会继续运行”、composite exposure 或“A/B slot 可寻址”外推为“Goal 已被网络保持”或“A→B 已能求解”。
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
- v0.456 NGLK engineering：default-off node-local host linkage已在0.271.0完成并通过bounded FULL（61/61 batches、282 core files）；NGLK只协调existing owner的node host，保持所有mutation marginals/value streams、FPLA/edge/specialized owner与single-parent reproduction。下一步先做F1-v16 matched-standing zero-Sim config composition；recombination/latent ownership/Selection继续defer。
