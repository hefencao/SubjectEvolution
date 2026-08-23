# 当前科学问题
## 1. 职责
本文只登记仍会改变下一科学决策的问题。已关闭能力、冻结数字、历史 negative/invalid 与逐轮日志只查 `docs/results/` 和 machine ledgers；当前执行顺序查 `PROJECT_STATUS.md`。
## 2. 活动问题注册表

| ID | 当前问题 | 已知边界 | 下一合法动作 |
|---|---|---|---|
| SUBJECT-NN-01 | persistent Goal 如何在 candidate infeasible 后保留，并与 feasibility/prediction residual 并存 | policy mask 仍拥有最终 Action 权；v0.224 default-off pre-mask route 能回流普通 supply/demand residual，但没有 Goal owner，也不把 residual 变成 utility | 保留 residual 为 one-shot Objective-Fact；继续补 Goal/candidate/evidence 的并存 owner 审查，不用 mask bypass、selector 或 fixed energy value 代偿 |
| SUBJECT-NN-02 | 图怎样在 A/B 等实体与 A—B relation 间形成可学习的地址与候选 | R2 已实现 bounded neutral entity/relation slot、partner fact ingress 与 exact-one graph reference binding；v0.225 已让 selected event 的 explicit identity provenance 通过 exact `(row,event_id)` lookup 自动写入 working set，并清理 recycled/stale tags；v0.227 又补齐显式 relation sidecar 的 exact consumer；v0.228 保留 graph candidate target 的 identity-only 地址，v0.229 在 opt-in schema 中再保留 neutral result facts，但不写 current fact；v0.238.0 修复 ObjectiveItem neural emission-order logical port 与 eviction 后物理 slot 复用的错位，v0.241.0 又让 explicit relation provenance 沿 candidate/residual/intent/snapshot/event 保持为 structural sidecar；relation endpoint 仍不能由 tags 共现推断，通用 Action operator 仍不存在 | **P0：**保持 relation provenance 的端到端 exact carrier、self/partial/stale/dead/remap fail-closed 与旧半配对兼容；**P1：**审查通用 relation consumer、persistent Goal/residual 并存和 candidate comparison；**P2：**permutation/remap/stale 作为可选诊断保留，不把 X/Y→A→B 变成生成门 |
| SUBJECT-NN-03 | 多个持续 cognition item 的优先顺序与 route 怎样表达 | R1 已实现 graph-emission ordinal/fixed budget；v0.230 让 opt-in R4 route 在一次 activation 读取最多 K 个 distinct event，但 emission order/ordinal 仍是唯一顺序，request/carry 每行只有一个 exclusion，跨 activation visited/excluded 与多 consumer route 尚未闭合 | 保持 emission order 为唯一顺序；先治理跨 chain evidence working-set/lifecycle owner，不加 priority scalar/argmax/semantic stop |
| SUBJECT-NN-04 | prediction 怎样比较 `candidate(A)` 与 `candidate(B)` | R3/E2 窄 projection 与 v0.224 signed SHARE control 只提供 fixture/control 级 feasibility/residual/world settlement；v0.228 保留 graph-emitted target identity，v0.229 的 opt-in result channel 只保留每个地址槽最新的 presence/feasible/signed residual/age，仍不提供 candidate comparison、target-specific selector 或 operator 语义 | 维持窄 projection、resource exchange 与 candidate-result persistence 作为 fallback/control；继续让普通 policy 保持 mask/arbitration 权威，先补通用 residual/Goal 并存与比较 owner 审查，等待自然多候选轨迹后再做可选诊断，不预装 A/B |
| SUBJECT-NN-05 | 完整深链怎样经训练压缩成浅映射 | existing plasticity/PC0 transport可复用，但 production 没有 multi-operation trajectory learning contract；R5 仅是窄 fixture | 若自然出现可比较的深链，再用 cognition-depth、credit/memory cuts、relation permutation、availability reversal 与 held transfer 做可选诊断；不得为取得现象预装 shortcut |
| SUBJECT-NN-06 | 在有限、相对混沌且不预装角色的 graph substrate 中，实体寻址候选、普通结算反馈与多步换 target 是否会自然出现 | v0.226 recording-only panel 已固定随机 graph 规则并保留命中/未命中；v0.227 只让显式 relation provenance 可被 selected event 消费；v0.228 保留 candidate target 地址，v0.229 只增加 opt-in neutral result-fact persistence；v0.240/v0.241 已观察到稀疏粗粒度 target-address variation，可作为最低 `X/Y→A→B` 现象记录，但不等于 Goal、solver、value 或完整语义链，通用 request/contest/transfer operator 仍缺。生命周期可识别性仍是开放边界：正式 19 条 transition 中 17 条至少一端 `target_present_after_step` 不可用（仅 2 条两端均可见），v0.241 replay 为 21/23（仅 2 条两端均可见），所以当前只能称 address variation，不能称 live target switch | 继续使用固定 seed/固定 tick 的 recording-only 观察；先按 A/B/C/D/E 审查 exposure、owner、relevance、selection、identifiability，不按命中率改 graph，不把语义 X/Y/A/B 链写成生成/资格硬门；粗粒度现象已满足后，下一步转向可复用 owner 审查，不为重现其数量追加窄 operator |
| SUBJECT-NN-07 | ThoughtEvent bounded arena 的 capacity、retention 与 parent ancestry 生命周期是否足以支撑 long-horizon ordered cognition | v0.232 panel 在 `capacity=12`、`retention=48` 时于 tick 150 因活动祖先保护 fail-closed；`capacity=64` 后 16 seeds×256 ticks 完成。v0.232.0 已在 strict ordered row 上按 descendant-first 级联清除 age-expired parent 的 descendants，并由 `validate_internal()` 检查 active parent 与 child-reference 计数；final-only T1–T8 窄路径保留旧 fallback/control 字节语义。该问题已从 shared owner 缺口降为已治理生命周期合同，不能解释为 SubjectVM 的求解 negative | 保持固定 capacity preflight 与 fail-closed 合同；下一步审查 persistent Goal/residual、candidate comparison 与通用 operator，不得按 A/B 命中率调容量或用静默丢 parent 代偿 |
| SUBJECT-NN-08 | ordinary world-intent/feedback 是否能在不引入窄 operator 的情况下保留 exact ObjectiveItem ancestry 并形成可复用的下一 tick 反馈接缝 | v0.236 修复 settlement fallback 遗漏 `objective_item_parent_ids` 的通用生命周期缺口；v0.237 在既有 ObjectiveItem owner 上增加 schema-gated exact settlement `event/tick/success` context，旧 schema/窄 control 保持不变；普通 target materialization、policy/mask/sampling、arbitration、settlement 与 ObjectiveEvent owner 已存在，但 generic request/contest/transfer/reproduction operator 仍未准入；`SHARE` 和继承的 `SubjectObjectIntentSystem` 只是 fallback/control | P0 先验证 parent/event/tick/stale/dead/remap/row-drift fail-closed、旧 checkpoint 空恢复、旧 schema 等价与新 schema 宽度；再判断是否存在可复用 generic operator；任何新 operator 另立中性 mechanism admission，不把 X/Y→A→B 写成生成或资格硬门 |
| SUBJECT-NN-09 | 有认知内容但无 Action candidate 的 ordered operation 如何与 residual/entity/relation evidence 共存 | v0.243 已复用既有 ObjectiveItem owner 完成 default-off neutral cognition-item persistence；无 Action item 使用 `Action=-1`、padding、neutral residual=0，结构 sidecar 与生命周期检查保持 fail-closed | **P0 已关闭 carrier/owner 子问题；**继续审查 Goal/residual 并存、candidate comparison 与通用 operator；自然 X/Y 实验与报告仍暂缓，不把该实现外推为 Goal 或 solver 能力 |
| SUBJECT-NN-10 | 多证据 recall 如何跨 activation/tick 保持 visited/excluded、身份与时序，使 evidence→next operation→further recall 可复用 | v0.245 已选择方案 A，在既有 request/carry 内实现 default-off bounded exact event-id history（容量 `[1,16]`）、`source_tick`/`carry_serial`、strict-prior/same-tick、owner remap/death/expiry/eviction/drop 与 checkpoint/clone/cost accounting；`SubjectVMRecallVisitedSet` 仍不是 runtime owner，legacy single-exclusion/K=0/disabled 保持等价 | **P0 治理实现已完成；**继续验证多 activation 的可识别性与自然 exposure，但自然 X/Y 实验和轻量报告仍 HOLD；不以报告命中率追加 selector、第二 memory 或窄 operator |
| ENGINEERING-FROZEN-SOURCE-PIN-01 | frozen experiment 的 `source_identity` 如何在共享 runtime 的 default-off 演进后保持可复验，而不改写历史 target/结果 | `PRED-OA0` target 仍绑定 `49ff7f6d` 时的 `src/se/subject_vm/runtime.py` SHA；v0.245 生命周期实现只在 disabled/default-off 路径外增加 carrier，但当前 `verify_target()` 已 fail-closed，bounded FULL 第 8 批因此阻断。该失败是冻结合同/可复验性问题，不是 OA0 机制结果或 X/Y negative | **P0：**保持 OA0 历史 target/报告 byte-exact，先选择并冻结 source snapshot 或显式兼容性合同，独立验证 disabled path 行为等价；在此之前不刷新 target SHA、不恢复依赖该 target 的报告、不把 FULL 失败改成通过 |
| PRED-ASSESSOR-01 | objective/world evidence 能否替代 manual prediction scorer | OA0 bounded fresh panel 与 independent raw-only assessor 均 8/8 全门支持；只关闭一个 prediction-aspect transport 切片，其他 assessor 来源与 Goal/usefulness 仍开放 | 保留该窄能力为 fallback/control；不要把 objective residual 外推为 reward/value 或自然 Goal。后续主体工作继续审查可复用 Goal/residual/实体求解 owner，若新实验出现 stop condition 先搁置结果并治理，不调 gate 或新增窄能力 |
| VALUE-01 | residual/candidate relevance 如何形成内生 value 而非 designer reward；resource0 符号之外的价值形态（上下文条件/多坐标）能否被催化筛选 | Objective-Fact 与 signed residual 只描述事实/误差；SG-57 只关闭 resource0 bounded composition；固定价值 fixture/受控解释属中间件许可层，不进内生主张 | 主线等 carrier/addressing/candidate chain 存在后再定位；候选分支见 PROJECT_STATUS `[CANDIDATE BRANCH]`，逐分支独立准入；禁止固定 energy value 或 correct-target reward |
| SG-11 | high-confidence policy 下如何内生产生 alternative-Action exposure，并与 delayed credit / retained state 协同 | G4 static recoding 已资格，reversal 未资格；oracle exposure只证明 downstream sufficiency，既有局部 rescue 已冻结 | 当前 parked；未来恢复仍禁止 phase/correct-Action/oracle/latest/terminal selector |
| SG-10 | Shared ThoughtEvent single selected-event / finite working set 对一般 cognition 是否足够 | LRQ0/RBW0与 v0.230 关闭 bounded query/read 与 K≤4 同 activation token-block 接线；legacy route 仍单事件，跨 activation visited/excluded、fact-addressed K 选择、relation endpoint 与 R2 relation view 仍未合并为通用 consumer | 继续用自然轨迹暴露是否需要更强 working-set/consumer；不得 oracle 选正确 memory，也不得因 component 完成就宣称一般实体求解 |
| ENV-01 | 环境多元性是否足以支撑更一般主体能力 | 已有 multi-axis object/process/niche/custody substrate，正式多元资格仍 parked；PSR-01 曾因 substrate 符号类完全冗余中止，说明 fixture 可辨识性可退化 | 先推进主体 cognition；不得按 alive、谱系比例或单资源库存闭环调环境。R5 级 formal 前置：跨 fixture 家族迁移性诊断；符号类/结构冗余静态检查并入 fixture-health gate |
| LANG-01 | signal/communication 何时可称语言或认知 token | transport 与部分 communication substrate 已有，跨情境组合、指称与未见组合未资格 | 必须有符号置换、未见组合、因果使用与成本控制；不得把固定路标码叫词义 |
| TOPO-T0 | 固定拓扑在何种观察下可解锁结构变异审查 | 所有 lifetime 学习目前限于固定拓扑参数级；cognition gap 本身不构成新增 topology owner 的理由 | 解锁判据（预先冻结）：固定拓扑下出现可复现的"参数学习不足以关闭的 cognition gap"，且 A/B/D/E 解释已逐项排除；此时才准入独立 mechanism-admission review。继续禁止以扩 audit、selector 或阈值代偿 |
| SUBJECT-NN-R3-COMPONENT | 图何时能**自己形成并学习发射** candidate operation（而非 caller/study 构造） | source review 已冻结断点与 A-E 竞争解释（v0.205_candidate_emission_review）：固定 query_token_ports 投影无 candidate 字段契约、无 emission 端口族/credit 载体、未执行 emission 无 world 信号，R3 residual 是唯一内生评估证据 | E1 已支持 exposure；E2 已准入 default-off token→candidate 生产 route；仍禁止 harness 代答与 residual-as-value |

历史 v0.221–v0.240 的逐轮优先级表已退出本活动 owner，详情保留在对应 `docs/迭代/`、`docs/results/` 与 machine ledgers；这里仅保留仍影响下一决策的活动问题和当前 v0.240/v0.241 处置。

### 2.14 `v0.240` 正式结果后的优先级治理

- **P0：已关闭本轮记录接缝。** proposer、residual、relation 与 lifecycle 均按显式 provenance exact join；缺失、歧义、stale、dead、remap、row drift、eviction、parent-drop 与 unjoinable 继续 fail-closed。`relation bridge=0` 不是 relation 能力 negative。
- **P1：粗粒度自然地址变化已满足最低观察条件，但通用求解 owner 仍开放。** 19 条 folded transition 与 3 条 negative-residual transition 足以把有限 substrate 的 target-address variation 记录为粗粒度 `X/Y→A→B` 类现象；由于 ordinary failure→different target=0、relation bridge=0，不能把它升级为完整语义链、failure recovery、relation inference 或 solver。下一动作是 source-first 审查可复用 relation consumer、Goal/residual 并存和 ordinary feedback owner，不实现 X/Y/A/B 专用 operator。
- **P2：Goal、比较、value、selection 与深链压缩未测试。** 不以本 panel 的零结果或少量 transition 调整 graph、capacity、ports、horizon、policy、learning，不新增 selector、priority scalar 或 semantic stop；已有窄实现继续作为 fallback/control/对照。

### 2.15 `v0.241` 最新 shared-runtime carrier 治理：先保 provenance，再审可复用 owner

本轮承接 v0.240 的 recording-only 结果。panel 中的 `19` 条 target-address transition 已按当前口径接受为最低限度的粗粒度 `X/Y→A→B` 类现象；`relation bridge=0` 仍只说明本 panel 未观察到显式 relation 连接，不能以此补一个 `X/Y/A/B` 专用求解器。当前共享 runtime 只补中性 provenance carrier，并修复旧 fixture 被新严格配对检查误伤的问题。

| 优先级 | 问题 | 判定 | 治理动作 |
|---|---|---|---|
| P0 | explicit relation provenance 是否在 candidate→residual→intent→snapshot→event 传播中丢失或错绑 | **开始治理：carrier 已补齐，能力未晋升。** relation slot、event、source/target entity 与 endpoint subject 只作为 structural sidecar；exact row/event、stable entity→subject 校验、self/partial/stale/dead/remap fail-closed 已覆盖；旧事件只带一个 target provenance 字段时按历史 unavailable 处理 | 保持 default-off；继续做 shape/subject-pair、non-contiguous row、checkpoint/clone、legacy schema 回归；不得把 sidecar 转成 float value、selector、Goal 或 relation meaning |
| P1 | relation sidecar 是否有可复用的 graph consumer，能否与 persistent Goal/residual 和多个 candidate 共存 | **开放 owner 缺口。** 粗粒度 target-address 现象已被接受，但 v0.240 的 relation bridge=0 不是 relation 能力 negative；现有 R2/R4 只提供地址与 provenance，R3/E2/E3/E4/E5/R5/SHARE 仍是窄 control/fallback | 先审查已有 working-set、ThoughtEvent、ordinary feedback 与 world settlement owner 的组合；只有发现已有 owner 无法解释具体观察时，才按 `new_mechanism_gate` 提案；不实现 ASK/CONTEST/TRANSFER/REPRODUCE 或 A/B 专用 operator |
| P2 | 如何识别自然求解、Goal relevance、candidate comparison 与深链压缩 | **本轮未测试。** transition、residual sign、emission order/cognition_ordinal 都不是资格或 priority；request 不以归零表示 stop | 保留窄实现与 recording panels 为 fallback/control/对照；未来若自然轨迹出现，再独立冻结 held outcome、availability/permutation、memory/credit cut 与 process evidence；不按命中率调 graph/capacity/ports/horizon/learning |

v0.241 carrier 后的 compatibility/replay（`/tmp/se-xyab-natural-panel-v241`）按同一冻结合同得到 23 条 folded transition（5/16 seeds），再次支持上述粗粒度 exposure；它不覆盖正式 v0.240 bundle，也不改变 relation bridge、ordinary-failure 条件或任何语义资格判定。

兼容性处置是治理的一部分：新 producer 对完整 sidecar 严格校验，旧 producer 的半配对 target 字段则视为 unavailable 而非抛错，以免把历史 fixture 的 schema 缺失误报为主体能力错误。该处置不放宽 explicit relation 的完整性门，也不允许从 owner row、slot 共现或 observer 输出猜测身份。T1 integrity pin 仅因 observer-side arena schema 增加 relation diagnostics 而刷新，不能把 checksum 变化解释为科学能力变化。

### 2.16 `v0.243` 无 Action cognition item 的 owner 治理收口

v0.242 source-first 审查发现，已有 ObjectiveItem owner 的写入入口只接收 pre-mask
candidate batch；ordered operation 即使有 graph 内容、ordinal 与 recall/query 轨迹，只要
没有唯一 Action candidate，就不会分配 owner-issued item identity。这是一个通用
carrier/owner 缺口，不是 X/Y 实验的 negative，也不应通过增加 selector、request threshold
或第二套 memory 修补。v0.243 已完成最小治理实现。

治理处置：

1. `v0.242_实体中性认知条目持久化治理.md` 先冻结停止条件、支持条件和中性协议；
2. 复用 R2/ObjectiveItem owner，在已有 opt-in ObjectiveItem + pre-mask route 中让每个
   emitted operation 至多产生一个 owner-issued item；无 Action 时 `Action=-1`、参数 padding、
   residual=0，仅保留结构地址与中性 features；
3. item identity、parent、target、ordinal、Action、arguments、provenance 永不进入 neural
   float；同 tick view 仍 immutable，下一 activation 才能看到新 item；无效/过期/重映射/
   歧义/row drift/eviction 一律 fail-closed；
4. focused owner/lifecycle/legacy-equivalence、治理检查与 bounded FULL 均已通过；新的自然
   X/Y 报告仍暂缓，不按 transition 数或命中率调 graph/capacity/ports/horizon/policy/learning；
5. 实现只关闭 carrier exposure/owner 子问题，不宣称 Goal、comparison、solver、value、
   request/contest/transfer、失败恢复或深链压缩能力；已有窄实现继续作为 fallback/control/对照。

### 2.17 `v0.244` 跨 activation recall evidence 生命周期：先治理，报告 HOLD

最新 source-first 审查确认 v0.243 的 no-Action cognition-item carrier 已经完成，但
R4 多证据读取的下一段通用生命周期仍有断点。当前一次 activation 可以从同一
ThoughtEvent arena 读出 `K≤4` 条 strict-prior evidence；然而 request 每行只有一个
`excluded_event_id`，`SubjectVMCarriedRecallRequest` 只保存上一条 source event，
ordered microstep 只临时排除上一轮选中项，`SubjectVMRecallVisitedSet` 也只是 helper/test
组件而非按 entity/subject 隔离的 runtime owner。因此下面的复用链尚未成立：

```text
current fact → evidence[0..K-1] → next operation
             → further recall（排除已消费 evidence）
```

治理优先级：

1. **P0 owner**：在现有 arena/request/carry 边界内择一冻结 bounded multi-exclusion
   carry 或 runtime-owned visited lifecycle；不得同时引入两套 memory/visited owner；
2. **P1 时序/身份**：保证 current fact 先 query、只读 strict-prior、同 tick 新 event
   不可见、下一 operation 才可继续 carry，row drift/death/remap/expiry/eviction/overflow
   和 tick gap 均 exact 或 fail-closed；
3. **P2 兼容/成本**：legacy single-exclusion、`K=0`、disabled schema、checkpoint/
   clone 与随机流保持等价，overflow/eviction/drop 与 search/read cost 有 runtime-owned
   记录；
4. **P3 实验**：上述治理完成前不运行新的 X/Y panel、不恢复轻量报告；完成后也只重新
   观察有限中性 target-address exposure，不把完整语义链、failure recovery、Goal、
   comparison、solver 或 trajectory compression 设为生成硬门。

`emission order/cognition_ordinal` 继续只是因果顺序，不是 priority scalar；低成本
request 可以持续产生，缺少 request 不能解释为 stop。已有窄 route、recording-only panel
与 OA0 继续作为 fallback/control/对照。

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
bounded FULL 第 8 批的失败必须被视为持久的 P0 工程治理问题，而不是通过更新 target
SHA、改写结果或放宽 verifier 来“修绿”。

治理顺序：

1. 保留旧 target、诊断/开发报告和 canonical identity byte-exact；不把当前 runtime
   的行为重跑结果覆盖历史 evidence；
2. 在独立 source snapshot 或明确的 default-off compatibility contract 之间择一，证明
   OA0 的 disabled path 与冻结执行源等价，并让 verifier 能区分历史复现与当前代码；
3. 只有 source-pin 合同完成且 bounded FULL 恢复后，才重新评估是否需要任何报告动作；
   自然 X/Y 轻量报告在此之前保持 HOLD。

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
