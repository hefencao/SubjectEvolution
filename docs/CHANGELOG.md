# Changelog

## v0.241.0 — neutral relation-provenance carrier and legacy compatibility

- 沿既有 `candidate → residual → ActionIntent → ObjectiveSnapshot → ObjectiveEvent` owner
  传播 explicit relation slot/event/source/target/entity-subject sidecars；它们保持 structural
  provenance，不进入 neural float、selector、value、Goal 或 world operator。
- 对 self、partial、stale、dead、remapped、row-drift 与 subject-pair 不一致统一 fail-closed；
  explicit relation sidecar 优先于 legacy target-only fallback，避免重复或错误覆盖关系记录。
- 旧事件仅提供半配对 target provenance 时恢复历史等价：将其视为 unavailable 并跳过 target/
  relation fallback，不把旧 fixture 的 schema 缺失误报为运行时错误。
- focused relation/candidate/working-set/world-intent regressions 与 T1 integrity pin 已更新；
  该工程 epoch 不构成 relation inference、candidate comparison、Goal/residual persistence、
  完整/语义自然 `X/Y→A→B` 或深链压缩资格；v0.240/v0.241 recording-only panel 的粗粒度
  target-address exposure 仅作为最低观察现象接受。既有窄实现继续作为 default-off fallback/control/对照。

## v0.230.0 — bounded multi-evidence cognition route

- 修复 R4 只读 helper 与实际 activation 之间的能力断点：新增 default-off
  `bounded-multi-evidence-token-block-prior-thought-event-recall-v1`，在 K≤4 时把 distinct
  strict-prior events 以 K×token_width block 送入同一 Subject Graph；旧 schema/K=0 的
  单事件宽度和行为不变。
- 每个 selected event 保留 exact identity、bounded parent DAG 与 provenance ingestion；
  graph recall port 的动态宽度、retention/eviction/dead/remap/row 生命周期均 fail-closed，
  不引入 selector、priority、Goal、value、solver 或 semantic stop。
- focused R4 activation、legacy multi-ingress 与配置边界回归通过；该 component 不构成
  自然 `X/Y→A→B`、Goal、candidate comparison 或通用 operator 资格。既有 R3/E2/E3/E4/E5/R5
  与 v0.224 窄实现继续作为 fallback/control。

## v0.229.0 — neutral candidate-result fact persistence

- the opt-in candidate-result input schema extends the existing R2 working set with one latest neutral result per addressed entity slot: presence, feasibility, signed residual and age are graph-visible, while Action/argument/ordinal remain structural sidecars.
- graph-produced pre-mask results persist across the next activation, expire with the bounded retention contract, and clear with entity eviction/dead/remapped lifecycle changes; no comparison, ranking, priority, Goal, value or policy control is added.
- focused and runtime integration tests cover graph emission, pre-mask persistence, next-tick input visibility, retention/eviction cleanup, checkpoint compatibility and legacy R2 isolation. This remains default-off; R3/E2/E3/E4/E5/R5 and v0.224 remain fallback/control.

## v0.228.0 — neutral candidate-result identity persistence

- graph-emitted candidate targets now reuse the existing bounded entity working set as an identity-only retained reference across activations; live entity/subject validation, self-target exclusion, stale/dead/remap fail-closed and existing age eviction/relation cleanup are preserved.
- retained candidate targets never set `observed`, `fact_present` or energy; candidate residual/result still uses the existing one-shot Objective-Fact ingress, with ordinary policy mask, sampling, arbitration and settlement unchanged.
- focused working-set tests cover persistence across refresh, neutral fact invariants, dead/unknown/remapped identities, self references, capacity eviction and linked-relation cleanup. This remains a default-off route component; R3/E2/E3/E4/E5/R5 and v0.224 SHARE/pre-mask implementations remain fallback/control, with no Goal, candidate comparison, solver, value or natural `X/Y→A→B` claim.

## v0.227.0 — R4 selected relation provenance consumer

- selected ObjectiveEvent source/target/event plus endpoint-subject provenance is retained in a bounded ThoughtEvent relation sidecar and resolved only through exact `(row,event_id)` lookup.
- selected relation endpoints first pass the existing identity-only working-set owner; missing, future, dead/remapped (including entity-ID reuse by another subject) and relation-rebind cases fail closed, and entity-tag co-occurrence never infers a relation.
- focused R4 regressions cover sidecar lifecycle, checkpoint compatibility, capacity/future-tick validation, exact consumer binding and neutral fact-presence invariants.
- This is a default-off identity/provenance component only. Existing R3/E2/E3/E4/E5/R5 and v0.224 SHARE/pre-mask implementations remain fallback/control; no relation inference, candidate comparison, Goal, solver, value, planning or natural `X/Y→A→B` claim is added.

## v0.226.0 — natural trajectory recording-only observation + active-row provenance repair

- 新增 study-local、角色中立的有限随机 Subject Graph substrate 观察器；记录 candidate、stable target provenance、pre-mask residual、普通结算、recall/provenance ingestion 与 ObjectiveEvent，不向 runtime 注入 Goal、正确 target、priority、stop、reward 或 solver。
- 固定 seeds `91001..91008`、每 seed 64 ticks 的 panel summary 保留命中与未命中；观察到的 addressed candidate 与 ordinary target route 只作为 recording-only evidence，不晋升自然 `X/Y→A→B`、Goal、solver、value、planning、selection 或 topology 能力。
- 修正 observer-side 计数：无 target 的普通 Action 不再计入 targeted success/failure；失败后换 target 仅在前后均为有 target 的 ordinary route 时计数；trace 的 `target_subject_id` 不再误称为 entity target。
- 既有 R3/E2/E3/E4/E5/R5 与 v0.224 窄实现保留为 default-off fallback/control。
- candidate route 现在保留 operation 携带的真实 world row；emission-credit/structural token capture 通过稳定 row→activation-position 映射，非连续或 stale row 不再触发 dense-index 错绑、`KeyError` 或 `IndexError`。
- trajectory 记录从候选批次读取已对齐的 target sidecar，并加入 birth/death 后稀疏 active-row 回归；该工程修复不改变默认关闭的窄能力边界。

## v0.225.0 — R4 selected provenance working-set consumption governance

- selected ThoughtEvent provenance now resolves by exact `(row,event_id)` identity; an older
  selected event cannot be replaced by a newer `latest_slot` event.
- all bounded entity tags are passed through the existing identity-only working-set owner;
  ObjectiveEvent target entity/subject provenance is retained as a neutral ThoughtEvent
  sidecar for later recall, without fabricating facts or relations.
- recycled or shorter re-tagged arena slots clear stale entity tags; missing/stale identities
  fail closed. The route remains default-off and focused evidence does not qualify natural
  `X/Y→A→B`, Goal, solver, value or planning capability.

## v0.221.0 — E3 emission snapshot row-contract governance

- 将 emission-credit snapshot ABI 升为 v2：builder 必须显式声明 `positional`（已按候选行选取）或 `indexed`（完整容量按稳定行号索引），不再根据数组 shape 猜测；normalized 与 builder 拒绝负/重复/越界行、before/after 错配及 structural-port 长度错配。
- 补充同形状歧义、多行 indexed/positional 与负行回归；该修复只关闭证据完整性 P0，不产生自然 carrier 消费或 emission-learning 能力结论。

## v0.220.0 — E6 continuous probe + emission-snapshot row-convention fix

- 修复共享运行时潜在缺陷：`build_emission_credit_snapshot` 此前把 `rows` 同时当作绑定键与位置索引，多实体生产路径（发射行 ≠ 前缀行）必然抛错；现支持双约定——调用方可传已按发射行选好的位置子集（count 对齐）或旧式全量载体数组。回归测试覆盖位置约定。
- E6 连续仿真 development 探针（`studies/d1z_subject_vm_e6_continuous_probe_v1`）：自然模式 60 ticks、founder 注入单实体发射器、无任何 caller 残差 staging。结果：候选 60/60 发射、结算匹配调度 `missing_context=60`、`matched=0`——自然消费需要评估 seam（Part A 域，v0.221 已冻结为不可准入）；E5 普通反馈可塑性照常运行（71 更新目标）。调度面验证为"正确但因缺失评估而闲置"。

## v0.219.0 — SUBJECT-NN-E6 Part B: settlement-matched credit scheduling

- 新增 default-off `emission_credit_binding_enabled`（feedback_plasticity 配置面）：启用后 `commit_objective_events` 在结算 seam 自动执行既有 E4 精确绑定——每行结算事件至多匹配一个已发射候选（残差经 R3 ingress staged 时由 runtime 缓存于 `last_staged_candidate_residuals`），匹配即写入一次并自动 staging 载体供 E5 消费；零差/歧义/不可比仅计数（`emission_credit_scheduling_accounting`）。固定客观时刻表：无阈值、无速率、无 reward。
- flag 关闭时逐字节不变；6 项确定性 mechanism tests 覆盖 flag-off 无写、单次绑定+staged 消费、零差计数、缺上下文与行不匹配 fail-closed。
- Part A（可行候选执行 seam）待生产评估语义设计后作为独立子切片交付。

## v0.218.0 — SUBJECT-NN-G3R: identity-tagged rejection ingress

- 新增 default-off `pre-mask-action-candidate-residual-ingress-v2`：在 v1 四拒识坐标 `[present, feasible, residual, identity_bound]` 之后追加被 staged batch 自身 `action_ids` 的 8 坐标 Action one-hot（自产 provenance；空行全零；clip 永不作用于 one-hot 块）；段宽 4→12，`subject_vm_feedback_event_width` 精确核算三态（disabled/v1/v2）。
- feedback ingress 校验对齐兄弟 face：v1/v2 启用要求 `candidate_residual_clip ∈ (0, 1e6]`，disabled 要求精确默认值。7 项确定性 mechanism tests 覆盖 one-hot 正确性、多行、缺席全零、clip 隔离、越界拒绝、v1 字节等价与校验规则。
- 边界：身份坐标只来自 runtime 自有 staged candidates，不得承载 harness 标签；无 storage/checkpoint 数组、无新学习面；G3 恢复接线留待 v0.214 冻结面板内独立迭代。

## v0.215.0 — SUBJECT-NN-R5 stage b: sim-level credit-consumption loop

- 面板 runner 重写为 sim-level loop：每 episode 驱动真实 `runtime.activate`；candidate 由图经 E2 结构端口产生，R3 pre-mask 评估，可行 candidate 作为普通 fixture 物理执行并把 ObjectiveEvent 提交进 runtime（真实结算事件）；E4 二元符号一致性事实写入 E3 载体、一次性 staged、E5 门控 plasticity 消费且 learned delta 限制在捕获净支持集。
- 开发面板（seeds 77101..77104）诚实结果：G1/G2/G4 与 G5 credit-cut 方向 4/4 支持；G3 B-reversal 恢复与 G5 memory-cut 损害未证明（identity-free residual facts / residual-fact-based solving），formal seeds 继续禁止至 canonical target freeze。新增独立 raw-only assessor 与 `tests/test_subject_vm_r5_stage_b_loop.py` loop-closure mechanism tests。
- 共享运行时修复：route-enabled activation 在静默/歧义 emission（derive 返回 None）时清空 emission-credit 快照而非解引用 null batch（fail-closed）；新增测试覆盖静默发射路径。

## v0.214.0 — SUBJECT-NN-R5 stage a: trajectory recording

- 新增 default-off `trajectory_recording_enabled`（activation config）：route 发射候选时按 (tick, cognition_ordinal, row) 记录结构化轨迹步骤（Action/entity slot/OF arguments/结构端口集合/E3 载体键 + 净支持集指纹）；`attach_residual` 允许 caller 评估后补录 objective residual/feasibility。
- `SubjectVMTrajectoryRecorder` snapshot/restore/clone 全量携带且相互独立；disabled 时零记录、零行为变化。5 项 mechanism tests 全绿。

## v0.213.0 — SUBJECT-NN-R4 subslice 3: widened multi-coordinate token block

- recall config 新增 `multi_evidence_max_results`（K，0=禁用）；runtime `select_multi_evidence_results` 构造 (rows, K*token_width) 加宽 token 块（newest-first、零填充），暴露 last_multi_evidence_results/token_block；确定性可复入。
- R4 组件面完成；node_recall_port 对加宽块的消费沿既有 RBW0 路径。

## v0.212.0 — SUBJECT-NN-R4 subslice 2: auto-ingestion call site

- recall config 新增 default-off `auto_ingest_selected_provenance`；开启且存在 working set 时，sim 级 activation 流程在初始 recall 选择后调用新 helper `ingest_selected_event_tags`，把选中事件的 arena 实体标签经既有 explicit seam 以 identity-only 写入 working set（每事件每 tick 至多一条引用）。
- flag 关闭或无 owner/无标签时零行为变化。

## v0.211.0 — SUBJECT-NN-R4 subslice 1: visited set / entity tags / ordered selection

- 新增 `SubjectVMRecallVisitedSet`（有界有序排除集，显式溢出淘汰计数）。
- ThoughtEvent arena 新增 `event_entity_tags` sidecar（容量 4，pre-R4 checkpoint 兼容零缺省）与 `tag_event_entities` / `event_slots_tagged_with` / `select_multi_evidence_events`：bounded newest-first 有序 strict-prior 选择，支持 visited 排除与实体标签过滤，零命中零选择。
- RBW0 式多坐标 ingress 接线与自动 ingestion 的 sim 级调用点属后续子切片；本切片为 owner 级组件。

## v0.210.0 — SUBJECT-NN-E5 carrier consumption gate

- feedback-plasticity config 新增 default-off `emission_carrier_consumption_enabled`；开启且存在 staged E3 载体时，下一次同 row activation 的 learned delta 严格限于快照净支持集（node fast/slow 与 edge 同步掩码），plasticity owner 内部完成支持集乘法。
- runtime 新增 `stage_emission_carriers`（一次性消费）；carrier-cut/plasticity-cut 精确零、双载体无串扰、disabled 时 legacy trace 字节不变。4 项 mechanism tests 全绿。

## v0.209.0 — SUBJECT-NN-E4 settlement credit binding

- 新增 default-off 绑定 route `bind_settlement_to_emission` / `apply_matched_settlement_credit`：settled ObjectiveEvent 按 (row, target entity id, argument coordinate) join 到唯一 emission 候选，score 仅为二元符号一致性事实 ±1；零匹配/歧义零写并区分 reason；经 apply_emission_credit exact-binding 回写。
- E2 ABI 语义精化：candidate.argument_coordinates 现存声明端口组内的 Objective-Fact coordinate（组内索引），非原始 token 坐标。
- 7 项 mechanism tests：双向 match、三类 no-match、ambiguous fail-closed、reciprocal 随客观符号翻转、端到端快照回写、非法 fact 拒绝。

## v0.208.0 — SUBJECT-NN-E3 emission credit carrier

- 新增 default-off `emission_credit_capture_enabled`：route 发生时按 (tick, cognition_ordinal, row) 捕获净 node eligibility/fast 与 edge eligibility gate 快照，并记录 emission 的结构 token 端口集合。
- `apply_emission_credit` 提供单一客观分数的 exact-binding 回写（零净载体精确零写）；score 限幅 [-1,1]；disabled 时零行为变化。
- 6 项 mechanism tests：键与端口捕获、exact binding/cut、score 限幅、双 emission 无串扰、misaligned rows 拒绝、disabled 等价。

## v0.207.0 — SUBJECT-NN-E2 candidate production route

- 新增 default-off graph→candidate 生产 route：`candidate_action_token_ports`(8) / `candidate_argument_token_ports` / 复用 R2 entity refs；exactly-one-or-zero 解析，多正 fail-closed 计数（ambiguous/silent），产出只读 `last_emitted_action_candidates` 与 route accounting。
- 零 policy/学习/credit 接触；disabled 时 R1/R2/R3 trace 逐字节不变；deterministic mechanism tests 5 项覆盖三组端口解析、fail-closed 与 disabled 等价。

## v0.206.0 — SUBJECT-NN-E1 read-only emission observer

- 新增 study-only 观察者实验 `SUBJECT-NN-E1`：确定性 founder 布线 fixture 上统计 token 坐标与客观 residual 符号的联合分离（Cohen's d ≥0.25），tick 级标签置换零分布 + 角色集分离 + 快照哈希隔离四门；4/4 fresh seeds 支持，独立 raw-only 复评一致。
- 结论：emission 的 exposure 信号已在 token 层存在；emission-learning 实现仍需单独准入，本切片零 shared runtime 改动。

## v0.205.0 — working-set hot-path vectorization

- `SubjectVMEntityRelationWorkingSetView.normalized()` 与 `neural_input_values()` 增加不可变视图内的 memoization：同一 world tick 内多消费方（ports/runtime/bind）不再重复全量拷贝与校验；缓存属性不进入 dataclass eq 字段。
- `bind_operation_references` 由逐 row Python 循环改为 2D 向量化 exactly-one 解析（counts/argmax/gather），resolved/ambiguous accounting 语义逐条保持。
- `refresh_observations` 的 slot 存活/过期扫描向量化（searchsorted-free dict lookup + 掩码运算），清槽复用既有 `_clear_entity_slot`（含 linked-relation 清理），candidate 插入循环语义与确定性驱逐顺序逐字节不变。

## v0.204.0 — SUBJECT-NN-R3 pre-mask candidate/residual component

- 新增 default-off `SubjectVMActionCandidateBatch` ABI（`se-subject-vm-action-candidate-v1`）：仅保存 Action identity、R2 entity reference slot、bounded Objective-Fact argument coordinates 与 cognition ordinal provenance；无 value/priority/goal 位。
- 新增纯函数 `evaluate_action_candidates`：对 caller 组装的客观 supply/demand 事实返回 signed residual 与 feasibility evidence；不排名、不做价值解释、不写 runtime 状态。
- feedback ingress 新增 gated 段 `pre-mask-action-candidate-residual-ingress-v1`：4 维 [present, feasible, residual, identity-bound]，按 `candidate_residual_clip` 截断，runtime 一次性 staging 在同 tick activation 消费；disabled 时 legacy 宽度与行为逐字节不变。
- deterministic mechanism tests 覆盖 `REPRODUCE insufficient` / `candidate(A) insufficient` / `candidate(B) viable`、reciprocal binding swap 随 supply 翻转而非标签、residual-cut 与 staging 行不匹配 fail-closed。Goal 持久性、自动 recall ingestion、多证据召回与深链压缩不在本切片。

## v0.203.0 — cognition observability guards

- 新增 `se.analysis.cognition_working_set_telemetry`：把 entity/relation working-set 的 fail-closed accounting 聚合为 resolved/ambiguous 分数与预算判定，快照中的 `accounting` 可直接提取，歧义不再藏在原始计数后面。
- 新增 `se.analysis.cognition_microstep_cost`：从 cognitive microstep trace 汇总每 tick 激活乘数、额外激活行、emitted/recall 行与 wall_seconds 统计，有序预算调度的性能回归可量化。
- 新增 `scripts/check_cognition_budget.py`：对任一 Simulation config 静态报告动态 ingress 宽度（legacy 16D + E×6 + R×(2+2E)）、结构引用端口占 token_width 比例与 `policy.partner_samples + 1` 容量余量，超阈值非零退出；不触共享 runtime。

## v0.202.0 — t1 integrity checksum decoupled from project version

- `subject_vm_thought_event_t1_integrity` 的 `assessment_sha256` canonical 载荷不再包含 `project_version`：冻结协议 pin 不再随工程版本推进失效，bounded FULL 不会因版本字段长期带病。
- 刷新 `protocols/decisions/subject_vm_thought_event_t1_v1.json` 的 `integrity_gate.integrity_assessment_sha256` 至新方案值；`verify()` 输出在版本推进前后保持同一哈希（确定性已验证）。

## v0.201.0 — bounded entity/relation working set

- Added a default-off entity-local working-set schema that exposes masked current partner identity/energy and explicit provenance-resolved entity/relation references to the unified Subject Graph. Stable identities remain structural sidecars; graph floats contain only objective masks/facts, staleness and relation endpoint one-hots.
- Added exact-one graph structural reference binding without priority, `argmax` or adapter ranking, plus bounded retention/eviction, lifecycle, checkpoint/restore/clone and same-view reuse across ordered cognition ordinals. Identity-only recall does not invent an energy fact and relation event provenance cannot be rebound.
- Preserved legacy 16D input and ThoughtEvent address identities, added CPU/GPU masked partner-identity parity, and kept the claim boundary below automatic recall ingestion, Action target/arguments, pre-mask residual solving, autonomous A→B cognition, multi-evidence recall and trajectory compression.

## v0.200.0 — ordered cognition operation carrier

- Added a default-off `SubjectVMCognitionOperationBatch` that preserves one graph-produced operation per activation with explicit `cognition_ordinal`; the carrier has no request threshold, priority score, completion flag, semantic Goal, or value field.
- Added a matched fixed-budget microstep schema. Shared Recall consumes emitted operations through an owner-local adapter, while every active entity receives the same bounded cognition steps even when its current operation carrier is silent; `stopped_no_request` remains legacy-only semantics.
- Preserved legacy QE0/QC0/MS0/MR0/IT0 config and scheduling paths. R1 does not add entity/relation working-set addressing, Action target/arguments, infeasible-intent residual return, trajectory compression, planner/Q/value, Desire, or topology.

## v0.198.0 — PRED-PC0 cognition-identity process credit

- Added a bounded training-time process-assessment carrier keyed to existing ThoughtEvent-style cognition identity; no permanent TeacherNetwork, Q/planner, Goal owner or second memory.
- Established the plural assessor boundary: manual/task teacher is middleware, objective evidence is direct hard evidence, and knowledge/social/self sources retain provenance/confidence pending reliability qualification.
- PRED-PC0 fresh development `74101..74108` is 8/8 supported with independent raw-only 8/8 all-gates; correct identity binding learns the intended reciprocal step roles, shuffled binding learns the reciprocal wrong roles, terminal-only remains step-identity ambiguous, and process-cut is exact zero.
- Restored frozen TA-01 attribution-chain document identity and moved live authority assertions to stable alignment documents; core tests now reject legacy non-normative iteration documents as current alignment authority.

## v0.198.0

- Restored the TA-01-bound `v0.193_思维链分层归因主实验链路.md` to its frozen byte identity; post-TA/LQ live evolution remains in stable `docs/alignment/THOUGHT_ATTRIBUTION_MAINLINE.md`, and live-authority tests now read that stable owner.
- FULL pre-freeze review corrected stale SG-44/SG-43 governance tests to read the stable `docs/alignment/ATTRIBUTION_PREDICTION_STAGE_BOUNDARY.md` authority instead of the explicitly non-normative legacy iteration navigation file; a general documentation-governance regression now rejects this class.
- PRED-PC0 introduces a default-off training-time process-supervision contract: assessor provenance binds to one existing cognition identity and one step-local eligibility contribution; it is not a permanent Teacher/Q/value owner and does not alter the ordinary Simulation feedback loop.
- Manual/task and objective assessors may directly supervise the bounded component; knowledge/social/self assessor records remain evidence-only until source-reliability/interpretation is separately qualified.
- Goal-driven cognition is blocked on process-credit qualification; PRED-LS0 remains carrier-plasticity evidence only and Desire remains parked.

## v0.195.0

- 新增 `scripts/package_disaster_recovery_archive.py`：灾难恢复包由脚本直接封装 tracked worktree + 真实完整 `.git`，并在打包前验证 exact HEAD/branch、clean status 与 `git fsck --full --no-dangling`；routine update 仍只使用 Exact Patch Replay。
- `package_project_archive.py` 明确保留为无 `.git` 的 portable source snapshot，避免 source archive 与 full-Git disaster recovery 再次职责混淆。

## v0.194.0

- ATTR-LQ1F fresh formal `73801..73808` 在 replacement target `ee5391e1…` 下冻结为 `6/8 NOT_SUPPORTED`，independent raw-only 逐 seed 完全复现；73802 仅失败一个 other-stage preservation gate，73806 的 retained ordinary 反向 relative credit 压过 internal transient 正向 credit，direct final-policy stage reweight 同步为负。
- 新增 posthoc temporal-identifiability audit：retention=1 ordinary stage context 会持续参与后续 ordinary Action 并被 sampled-policy eligibility 合法 re-mark，delayed feedback 时 early/late ordinary age 同为0，而 internal transient path 保留 age separation；据此将失败归为 `E_task_not_identifiable`，不修改 runtime、不重评分 formal，也不授权 temporal-mix/selector/new-owner rescue。
- ATTR-LQ1 fresh development `73701..73708` 在 frozen target 下为 7/8 supported，independent raw-only 同步复现；73702 作为 weak-credit source failure 原样保留，不调整 `0.25` floor。
- 冻结 ATTR-LQ1F fresh formal `73801..73808` replacement target `ee5391e1…`，参数、controls、final-Action mapping gates 与 `>=7/8` aggregation 均不改；initial pre-run target `795bc534…` 因 runner 允许隐式 partial resume 而在任何738xx执行前废止，replacement runner强制 fresh empty output root。
- 恢复 engineering-version progression：一个 accepted engineering/promotion unit 即使含多个工程 commit 也只推进一次版本；共享/操作工程表面变化若未相对 baseline 提升版本，validation 失败。
- 新增 `docs/alignment/` 稳定方向 owner；machine manifest 精确列出 always/active alignment first-read，避免关键对齐文件埋在 `docs/迭代/` 后失去约束力。
- frozen target 已绑定的旧迭代对齐文档保持 byte-exact；active alignment 使用独立 copy，避免为目录治理破坏历史 target identity。
- project archive 不再裁成“每版本仅一个迭代文档”，并保留 canonical machine state；state-first checkout/source snapshot 可以真实恢复治理上下文。

## v0.193.0

- 明确 release project archive 是无 `.git` 的 main 源码快照，不承担原分支或 commit SHA 恢复；新增 `PROJECT_ARCHIVE_HANDOFF.json`。
- exploration snapshot 升级为 v2，内嵌 self-contained Git bundle、累计 binary patch、commit graph、恢复说明和线性 format-patch series。
- 新增 snapshot restore 工具，可原样恢复多提交探索分支和原 commit SHA。
- exploration record 增加 first-parent、merge history、history shape 与 promotion mode；脏工作树、detached HEAD、非祖先 baseline 和直接推荐 merge commit 均被拒绝。
- T28/T29 科学状态不变。

## v0.192.0

- 将探索分支集成处置与验证深度拆成两条独立轴：`HOLD/PROMOTE/ARCHIVE` 和 `DOCS/PARAMETER/SCOPED/INTEGRATION/FULL/RELEASE`。
- `[PARAM-EXP]`、`[BRANCH-EXP]` 默认不进入 main；只有重要证据、可复用工具、被选默认参数或真实修复才从 main 建 promotion 分支挑拣或重做。
- 新增 `se-workspace exploration-record/list`，在项目外保存 baseline、branch/head、证据 checksum、推荐晋升提交和验证等级。
- 新增 `se-validate` 分级验证计划以及非 release 的 exploration snapshot 打包器；参数、study 定义和局部分析不再自动执行完整五分片或补丁重放。
- T28/T29 科学边界不变；T29 在治理切换后以 `HOLD` 探索继续，除非形成晋升依据。

## v0.191.0

- 新增 T28 预注册 L2 `0.08/0.16/0.24/0.32/0.40` REPRODUCE-row 剂量/暴露面板、全 panel 可行边界与共享 baseline/sham。
- 五点面板全部保持健康和控制精确，但 donor-direction 最多仅 `2/6` source action/world crossing，且最高剂量的 equal-dose orthogonal 同为 `2/6`；没有合格 bridge 剂量。
- 下一边界冻结为 T29 exact categorical draw margin 与 bounded crossing feasibility 审计，不得追加剂量或延长 horizon。

## v0.190.0

- 新增 T27 transient REPRODUCE-row world-trajectory bridge、冻结 target registry、sham 与 equal-L2 orthogonal controls。
- L2=0.08 在 6/6 source 中产生非零完整概率响应，但 0/6 跨越 sampled action、0/6 改变 world trajectory。
- 正式冻结为有限剂量不足；下一边界为 T28 保持 source/target/control/window 的离散剂量与暴露资格面板。

## v0.189.0

- 新增 T26 exclusive-support exact-state target registry、确定性 payload capture replay、固定 policy-function intervention、assessment、workflow、fixture 与决策协议。
- 96/96 pairs 全部可达；same-lineage trajectory-state 与 cross-lineage strategy response 在 12/12 组中均非零，且 strategy replacement 全部主导。
- `REPRODUCE` strategy row 与 `energy` feature 分别为平均绝对响应最大的 component；strategy response 符号跨 source 混合。
- T26 不改变 action/world/genotype；下一边界收窄为 T27 单 strategy component、有限剂量、物理可行 world-trajectory bridge。

## v0.188.0

- 新增 T25 精确注册 policy-state observer、确定性 sidecar、六 source 五臂 matched replay study、assessment、workflow、fixture 与决策协议。
- 精确状态包含完整 policy-time features、继承 strategy、action mask、knowledge/Subject VM residual logits 和 temperature；entity ID、tick 与 categorical draw 不进入状态签名。
- 12/12 source×phenotype 组的 exact policy-state 与 exact lineage-state overlap 均为零；正式冻结为 overlap precondition failure。
- T24 粗分箱 common support 不得提升为精确因果支持；下一边界为 T26 exclusive-support policy-time state intervention。

## v0.187.0

- 新增 T24 跨 T21/T22 source panel 的 eligible-state、完整 masked `P(REPRODUCE)` 与 sampled-intent mediation study、analysis、workflow、fixture 和决策协议。
- 明确区分 beginning-of-tick eligibility 与 pre-step metabolism 后的 authoritative policy-time mask；当前 runtime 没有独立 reproduction cooldown 状态。
- lineage-state common support 通过 `0.25` 门槛，分解最大重建残差为 `2.42861286636753e-17`。
- 12 个 source×phenotype 组中，dominant component 为共同状态/谱系组成 `6`、非共同支持 `3`、分类采样残差 `3`、同注册 lineage-state propensity `0`。
- 下一边界收窄为 T25 exact registered-state intervention 或 matched-state replay；不授权自然选择、适应度、认知意图或 recall-specific policy 优势。

## v0.186.0

- 新增 T23 跨 T21/T22 source panel 的 exposure-normalized demographic hazard study、analysis、workflow、fixture 与决策协议。
- 每 tick 精确记录 entity/lineage exposure、reproduction eligibility、intent、resource qualification、committed birth 与 founder/descendant death risk。
- T21 的两个 survival-driven raw class 均未保持 survival-hazard 主导；T22 的三个 birth-driven class 均保持 birth-hazard component。
- physical/equal-total 的 resource qualification 与 birth conversion 完全一致，birth-hazard 差异定位到 intent-per-eligible opportunity。
- 下一边界收窄为 T24 eligible-state 与 reproduction-intent propensity mediation；不授权自然选择、适应度或认知价值。

## v0.185.0

- 新增 T22 独立 source 人口机制类别复现 study、analysis、workflow、fixture 与决策协议。
- 新 source `13901～13903` 复现 birth-driven 类别，但未复现 survival-driven 类别；正式资格失败按原判据冻结。
- T21 demographic seed assessment helper 支持显式 record schema，以复用同一 committed lifecycle 分解而不复制分析逻辑。
- 下一边界收窄为 T23 exposure-normalized birth/death hazard 分解。

## 0.184.0

- 新增 ThoughtEvent T21 phenotype-specific birth/death/survival 与 lineage flow 分解审计。
- 每 tick 从 committed BirthAllocationPlan 与 DeathEventPlan 精确记录 birth/death identity，并处理 slot 复用和同 tick newborn death。
- 五臂全部健康，content/no-recall 与 equal-total controls 精确；所有 phenotype 的累计/区间人口恒等式通过。
- 三个 source 的方向切换均对应实际人口流差异，但期末主导机制分为 low-birth advantage、low-survival advantage、high-birth suppression 与 high-mortality excess，没有单一跨 source 机制。
- 下一边界为 T22 独立 source 人口流机制复现；不授权自然选择、适应度或认知优势。

## 0.183.0

- 新增 ThoughtEvent T20 每 40 tick 的密集只读谱系频率轨迹审计，健康门仍只使用冻结的 120/240/360/480 检查点。
- 保持 T19 的三个 source、安全尺度、五臂 shared-checkpoint controls、480 tick 和 mutation-off 合同不变。
- 期末 3/3 source 均表现为完整低成本方向，但只有 source 13802 满足期末连续四点、覆盖 120 tick 的稳定窗口。
- source 13801 与 13803 均出现支持→不支持反转；T20 冻结为时序稳定资格不足，不授权自然选择、适应度或认知优势。
- 下一边界为 T21 phenotype-specific birth/death/survival 与 lineage expansion/extinction 分解。

## 0.182.0

- 新增 ThoughtEvent T19 三 source、五臂共享 checkpoint 的物理成本介导谱系频率审计。
- 增加 study-only equal-total-cost control：逐 tick 保留 heterogeneous arm 的精确总扣除，并用稳定 entity identity hash 近似均匀分配，移除 phenotype-specific 成本梯度。
- 五臂全部通过健康门；identity/zero-content/no-recall 世界状态精确一致，equal-total 总扣除精确匹配。
- 期末 3/3 source 均出现平均结构成本下降、低成本 phenotype 频率上升和负成本斜率，但 source 13801 未在至少两个预注册检查点重复联合方向。
- T19 冻结为时间重复资格不足，不授权自然选择、适应度或认知优势；下一边界为 T20 同尺度 temporal-onset/frequency-trajectory 审计。

## 0.181.0

- 在独立 source 13801～13803 上预注册 `0.0000009765625～0.000015625` 更低二分尺度面板。
- `0.0000078125` 及以下均为 3/3 source 合格；`0.000015625` 仍仅为 2/3。
- 冻结跨旧/新 source 面板支持的安全点 `0.0000078125` 与首个更高失败点 `0.000015625`。
- identity、zero-content 与 no-recall 等成本 controls 全部精确成立；下一边界为 T19 共享 source lineage-frequency 审计，不授权自然选择或认知价值。

## 0.180.0

- 使用新独立 source 13801～13803 复测 T16 的 `0.000015625` 安全点与 `0.00003125` 失败点。
- Accounting baseline 为 3/3 合格；两个正尺度均为 2/3 合格，安全点跨 source 复现失败。
- 所有 identity/zero-content/no-recall 等成本控制精确成立；未替换 seed、降低门槛或追加尺度。
- 下一边界收窄为 T18 更低独立 source 尺度面板；lineage-frequency 与自然选择继续阻塞。

## v0.179.0 — ThoughtEvent T16 更低物理成本尺度边界资格

- 复用 T14/T15 三个 shared source、480 tick、健康门槛与等成本控制。
- 预注册 `0.000001953125～0.00003125` 连续二分面板，未根据中间结果追加尺度。
- `0.000015625` 及以下均为 3/3 source 合格；`0.00003125` 仍为 2/3 source。
- 冻结正安全点与首个更高失败点；下一边界为 T17 新独立 source 复现，不授权自然选择或 recall 结构优势。

## v0.178.0 — ThoughtEvent T15 物理成本尺度面板未找到正安全尺度

- 严格复用 T14 三个 shared source、480 tick、健康门槛与 identity/zero-content/no-recall 等成本控制。
- 预注册尺度为 `0`、`0.00003125`、`0.0000625`、`0.000125`、`0.00025`、`0.0005`，未根据中间结果追加点。
- Accounting-only 通过 3/3 source；最低正尺度 `0.00003125` 仅通过 2/3 source，`0.0000625` 及以上均为 0/3。
- T15 冻结为未找到正安全尺度，不授权自然选择或 recall 结构优势；下一边界为 T16 更低预注册尺度面板。

## v0.177.0 — ThoughtEvent T14 真实周转资格失败

- 在三个 shared source 上执行四臂、480 tick 真实 birth/death 周转。
- 冻结 T13 `0.0005 energy/count unit` 在 D1-N-derived 底物上的资格失败。
- Accounting-only 通过 3/3 source；physical identity、zero-content 与 no-recall cost-matched 从 tick 120 起失格。
- 等成本控制世界状态精确一致，失格归因于物理扣除而非 recalled content。
- 下一边界收窄为 T15 预注册 turnover-safe physical cost scale panel。

## 0.176.0

- 新增 ThoughtEvent T13 九 seed 共享 source 物理成本耦合与分项消融。
- 将 T12 count units 通过普通实体能量结算路径可选扣除，并报告结构、搜索、读取和 ingress 分项。
- 增加 zero-content 与 study-only no-recall 等成本控制；未观察到八 tick 立即崩落，但未资格化 birth/death 周转。
- 下一边界为 T14 shared-source 多代健康周转资格。

## 0.175.0

- 新增 ThoughtEvent T12 九 seed 表型敏感 recall-structure 成本底物。
- active path、单 coordinate ingress、gate magnitude、routed edge、edge gate、bandwidth、cross-region 和 neutralization 均可分项重建。
- disabled/zero-gate/neutralized path 不再支付 search/read/ingress；相同宽度 port identity 与不同 content mode 保持等结构成本。
- 成本仍为 value-free count-only instrumentation，不扣除 energy；下一边界为 T13 物理成本耦合与消融审计。

## 0.174.0

- 新增 ThoughtEvent T11 九 seed 共享 source 选择分离审计；四臂共享 snapshot、配对和 birth/death 预算，分支后关闭 mutation。
- downstream-expression 条件响应在 9/9 seed 中相对 neutral drift 与 score-permutation control 分离，但 observer score 不具有价值或适应度语义。
- 冻结当前 count-only 成本底物缺陷：8/9 source 的有效单路径结构成本恒为 12，仅一个 inactive path 暴露粗粒度 0/12 差异；不授权成本选择结论。
- 下一边界为 T12 表型敏感 recall-structure 成本底物和 neutral-disabled 合同。

## 0.173.0

- 新增 ThoughtEvent T10 九 seed 受控 source-health 与 hereditary-variation 审计，16 条 lineage 连续完成四次全量 birth/death 代际替换。
- 冻结多代 exact inheritance、结构多样性、变异保留、active recall path、clone/checkpoint、中和和成本合同。
- 明确人口规模由审计 harness 固定，T10 不构成自然选择、适应度、思维链或语义记忆证据；下一边界为 T11 中性漂移与下游选择分离。

## 0.172.0

- 新增 ThoughtEvent T9 九 seed 可演化 recall 结构底物 smoke，将 recall port、gate 与相关 edge routing 纳入有界出生 mutation。
- 结构 mutation 由稳定 identity 确定性派生，不消耗仿真随机流；mutation 后结构可继承、clone、checkpoint 并由普通 activation 表达。
- 新增非法 recall ingress/edge 的确定性中和，以及 birth mutation 与每 tick structure maintenance 计数成本。
- T9 仅资格化机制与中立性；不宣称自然选择发现了有用思维链，不授权 multi-head、retention 或语言。

## 0.171.0

- 新增 ThoughtEvent T8 九 seed 有界八代链动力学审计，在不增加读取机制的前提下比较 history gate `0.5`、`1.0` 与 `1.5`。
- 每一代 latest parent 与新 observation 通过同一固定图路径形成下一代 ThoughtEvent；后四代关闭新 observation，用于区分衰减、慢变残留与非零吸引子。
- 八代图执行最大重建残差为 `2.2623733553217562e-07`，新 observation 必要性下界为 `0.6741636735215311`。
- contractive gate 的隐藏尾段降至起点约 `6.23%`；amplifying gate 在 activation clip 内趋近非零吸引子，证明 lineage 变长本身不等于加工加深。
- T8 仍为 single-root、single-coordinate、single-parent 固定图递归；下一项转为 T9 可演化 recall port/gate/routing 结构边界，不授权 multi-head、retention 或语言。

## 0.170.0

- 新增 ThoughtEvent T7 九 seed 多代重组合审计；验证 `A + B → C` 后真实 recalled C 可在下一 tick 与 D 形成 grandchild E。
- T7 冻结两代 event identity、祖先来源必要性、内容/routing/zero-content controls 与等成本边界；每代仍为单历史 parent，不授权完整思维链、multi-head、retention 或语言。
## 0.169.0

- 新增 ThoughtEvent T6 九 seed 跨 coordinate 历史—当前组合审计及 no-composition、history-only、current-only equal-cost、rotated-history 与 routing-shuffle 对照。
- 固定图路径将 `parent[31]` 与独立 `signal-1` 经两条普通 node/edge path 汇入 `tanh node 11`，形成 `child[29]`，不拥有 action output。
- 图路径最大精确重建残差为 `2.1920419812637704e-08`；移除历史或当前来源的最小 child 变化分别为 `0.9550930857658386` 和 `0.9601118564605713`。
- 同号分层出现 `0.029615819454193115` 的非加性交互；routing shuffle 将历史贡献改道到 coordinate 28，child coordinate 29 回到 current-only。
- T6 只授权固定图中的跨 coordinate 历史—当前组合；lineage 仍为单 root、单 latest parent，不授权完整思维链、multi-head、retention、多历史 parent 或语言。

## 0.168.0

- 新增 ThoughtEvent T5 九 seed 图中介 parent-child transformation 审计及直接回灌、no-recall、内容置换、routing shuffle 与 zero-content 对照。
- 固定图路径为 `parent[31] → tanh node 8 → zero-delay edge 1 → tanh node 10 + current cue → child[31]`，不拥有 action output。
- 图路径最大精确重建残差为 `2.1920419812637704e-08`；隐藏输入阶段最佳固定标量 parent 系数仍留下 `0.00039002192223752674` 最大残差。
- routing shuffle 将 recalled effect 改道到 coordinate 30，child coordinate 31 回到 no-recall；zero-content 与 graph no-recall 完全一致。
- T5 只授权固定图中的非线性 parent-child 变换；lineage 仍是单 root、单 parent、同 coordinate 递归，不授权思维链、multi-head、retention 或语言。

## 0.167.0

- 新增 ThoughtEvent T4 九 seed 双 cue probe，验证当前 observation 缺失时的内容特异延迟表示恢复。
- identity arm 隐藏 cue 符号恢复率为 1.0；rotate control 为 0.5；no-recall 与 zero-content 不保留 cue。
- 冻结 latest-parent 单 root lineage 垄断：每主体最大 depth 9、dominant-root descendant fraction 1.0。
- coordinate 30 echo 严格按 gate `0.25` 递归；相反 cue 处旧 echo 比例为 `0.00390625`，未压制新 cue。
- 结果只授权 T5 图内 parent-child transformation 审计，不授权生态效用、思维链、multi-head 或 retention。

# 版本变更记录

## 0.166.0

- 增加默认关闭的 T3 单一路径前向 ThoughtEvent recall：确定性选择最近一个严格早于当前 tick 的 retained event，不使用 query network、随机检索、temperature 或固定认知角色。
- 增加 `node_recall_port`/`node_recall_gate` graph ingress、真实 parent DAG commit、recall checkpoint/clone/branch identity 与搜索/读取/ingress 计数成本。
- 冻结九 seed 四臂 panel：no-recall、identity、coordinate-rotation 和 zero-content 等成本 control；enabled 三臂每 seed 均形成 144 条前一 tick parent link。
- zero-content 与 no-recall token 完全一致；identity/rotation 只改变 coordinate 30，最大重建残差为 `5.96e-8`，四臂 action/event 语义保持一致。
- identity parent-child cosine 中位数仍为 0.999081～0.999789，因此 T3 只获得最小机制资格；下一项为 T4 延迟信息效用与 lineage echo 审计，不授权思维链、multi-head 或 retention。

## 0.165.0

- 完成 T2 前向 recall 前 ThoughtEvent 退化审计，使用 9 个新 seed、16 个稳定主体和每主体 12 个事件。
- 冻结两条 action-identical 只读臂：`port 11 + port 11` 重复坐标负对照，以及 `port 11 + port 7` rank-two 候选；两臂只在 token coordinate 30 上不同。
- 负对照每 seed centered rank 均为 1，精确重复比例为 95.83%～98.44%，证明诊断能识别 rank-one collapse。
- rank-two 候选每 seed 产生 192/192 个精确不同事件且 centered rank 均为 2，但连续同主体 token 的 cosine 中位数仍为 0.999049～0.999097。
- arena 生命周期逐 seed 精确满足 192 次 emission、48 次 expiry、0 次 overwrite、144 个最终保留事件，runtime parent_count 继续为 0。
- T2 只授权 T3 最小前向 recall 机制 smoke；不授权思维链、分布式认知、语言、对象指称、reference-count retention 或永久保留。

## 0.164.0

- 增加默认关闭的统一 ThoughtEvent T1 sidecar，复用 graph-produced continuous token 与稳定 event identity，同时与 action、Objective-Fact、value 和 modulation 结果分离。
- 实现有界 per-subject arena、parent DAG、硬 age ceiling、出生/死亡/compaction 生命周期、checkpoint/clone 与 enabled configuration/branch identity。
- parent 合同禁止 self、same-tick、cross-subject 引用，并禁止 child append 覆盖其 active parent；当前 runtime 自动事件 parent_count 保持 0。
- 增加 emission、coordinate、parent-link 与 retention 的计数成本；不扣除 energy，不形成价值、重要性或 retention 语义。
- T1 不读取 arena、不启用 read head 或前向 recall；下一项为 T2 token 退化、漂移、容量和成本的只读资格审计。

## 0.163.0

- 新增 `docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md`，将统一 ThoughtEvent、思维链、较长期记忆、communication interface、语言资格与外部原生频道干预收敛为独立研究合同。
- 明确下一轮只实现 T1 schema/identity/parent DAG/bounded arena/lifecycle/cost，不实现前向 recall、语言、世界频道、`RETHINK`、`NO_ACTION` 或 confidence gate。
- 将不同 seed/区域对同一对象的 signal、subgraph 和 region 差异登记为功能对齐问题；禁止按词形、node ID 或 region 硬对齐。
- 将“基础认知编码类似哈夫曼编码”收敛为成本约束编码同态假设：允许表面编码不同，只研究指称关系、组合运算和相对成本序是否保持；不预设 prefix-free、无损或最优编码。
- 同步项目治理、架构边界、科学问题注册表、机器可读 Epoch 合同和下一任务树；不改变 runtime 或 Stage 3C 冻结结果。

## 0.162.0

- 完成 Stage 3C-42 REST activation contribution 来源审计，只读复用 Stage 3C-40 冻结 top-five event support。
- 在 4 个 source、20 个 event identity、40 个 mode-event 上精确重建 REST output exposure DID；28 个 mode-event 非零，全部结构贡献来自当前 recurrent `edge-forward-gate`。
- inherited node-state、state×gate interaction、input、bias 与 output-gate 均未形成 exposure DID；gate 幅度不能区分 crossing 与 noncrossing。
- 将 SG-09 收窄到更上游 history/association/modulation→temporary-write proposal 来源，但暂停继续机械追加 Stage 3C。
- 下一项目边界切换为 `[EVOLVE-SUBJECT]` 统一 ThoughtEvent/思维链底层；不增加独立 `RETHINK` action，不拆分短期与长期 thought-token 表示。

## 0.161.0

- 增加默认关闭、观测专用的 Subject VM activation contribution trace，记录 node、edge、output-port、action-potential aggregation 与 active temporary-write/control-reservation lineage。
- activation 只执行一次；独立 observation writer 不读取随机流、不回写 runtime，也不进入 configuration、checkpoint、clone 或 branch identity。
- fresh continuation 与 paired branches 的 action、selected probability、categorical RNG trace、checkpoint state hash 和 branch identity 全部保持一致。
- trace 可精确重建 edge bounded transmission、node accumulator、output contribution 与 clipped action potential；仅证明执行分解，不构成 causal attribution。
- Stage 3C-42 获得只读启动资格；`NO_ACTION` 不采用，低代价/低扰动 action 作为独立分支议题暂时搁置。

## 0.160.0

- 完成 Stage 3C-41 action-logit 与 CDF boundary pressure 来源分解，只读取 Stage 3C-40 冻结的每 source top-five opportunity。
- 在 18 个 source、90 个事件、180 个 mode-event comparison 中，130 个非零 masked-logit 变化全部只发生在 `REST` action port；其他 action 概率变化均来自 softmax 质量重分配。
- 六个 crossing 中 `REST` logit 正、负变化各三次；五次受到其他 action probability 净抵消，两次发生 nearest endpoint 切换。
- noncrossing 的最大 `|REST logit delta|=0.169867` 和 `|REST probability delta|=0.029693` 都高于 crossing 最大值，排除符号或幅度作为单独分界。
- 将未解决问题收窄到 source history 如何经 temporary write、node/edge activation 和 output gate 形成 `REST` output；下一步先完成语义中立 activation contribution trace，不授权 value、reward 或 retention。

## 0.159.0

- 完成 Stage 3C-40 精确 categorical action-boundary opportunity 审计，在原 panel 与独立 panel 的 matched-horizon 四臂链上导出完整 categorical trace。
- 逐事件重建原 sampled action 的 CDF interval、uniform draw、原余量、extended exposure 边界移动及压力/余量比，并精确重现 Stage 3C-34 crossing。
- 原 panel 的 alignment-specific crossing source 仍为 12305、12308；另有 12307 的 alignment-common crossing。独立 panel 全部事件保留正余量，最大压力/余量比为 0.68848。
- 证明 draw proximity 或 CDF shift 绝对值单独都不足以解释 crossing；边界移动方向、幅度与 alignment mode 共同决定结果。
- 将下一边界收窄为 Stage 3C-41 只读 action-logit/CDF pressure source 分解，不授权新 panel、后见阈值、value 或 retention。

## 0.158.0

- 增加默认关闭、观测专用的 categorical sampling trace，记录完整 mask、masked logits、probability、CDF、counter-based RNG key/draw、sampled action 与 CDF interval。
- 普通采样与 trace 采样共用同一计算核；writer 不生成随机数，不参与 policy、intent 或 settlement。
- 从 checkpoint、restore 与 clone 语义状态中排除 trace payload，保持旧 checkpoint 兼容。
- paired runner 支持按全部主体或指定 subject ID 导出，并把 source、plan、branch 与 checkpoint lineage 写入 manifest。
- 增加 fresh-run 与 paired-branch 完整性审计，要求 action、selected probability、checkpoint state hash、lineage 和 branch identity 在 trace 开/关之间完全一致。
- 修正 Subject Graph VM epoch 顶层状态长期停在 Stage 3C-36 的过期合同；科学前沿仍冻结在 Stage 3C-39，Stage 3C-40 仅因观测能力完成而解除阻塞。

历史条目保留各版本交付时的原始措辞，仅用于版本追溯，不构成当前规范合同。自 v0.155 起，新增条目以中文为权威文本。

## 0.157.0

- 完成 Stage 3C-39 跨 panel action-boundary opportunity 只读审计，复用原 panel 与独立 panel 的冻结 Stage 3C-34 输出。
- 两个 panel 的 continuous divergence event 总数为 129 与 123；potential L1 mean 的 source 中位数为 0.07092 与 0.06866，tick 10 及以后占比为 0.543 与 0.577。
- 独立 panel 的 selected-action probability 绝对变化并不更弱；所有已观察幅度指标范围重叠，且没有单一单调高阈值能分离原 panel 的 crossing source。
- 结合 Stage 3C-36，排除 candidate support 或局部 token 几何未迁移作为零 crossing 的解释；first-state recurrence composition 变化仍未被证明是直接原因。
- 将剩余不确定性收窄到冻结 trace 未记录的完整 masked logits 与 counter-based categorical draw；下一步转为 `[ENGINEERING]` 语义中立导出，禁止继续抽取 panel 或调整 exposure/threshold。

## 0.156.0

- 使用 Stage 3C-37 checksum-bound selector-consistent qualification overlay，在独立 seed panel `12401–12409` 上完成原先预注册的 Stage 3C-28→34 crossing replication 链。
- 九个独立 source 均出现 exposure-dependent、alignment-dependent 的连续 Subject VM potential divergence，但没有任何 source 跨越实际 sampled-action 边界。
- alignment-differential action crossing、Objective-Fact crossing 和 surviving fact effect source 均为空；predictor 与 outcome 精确相等，但由于没有阳性 source，只冻结为未反驳的 vacuous match，不构成非空复现支持。
- 为 Stage 3C-28 增加严格的 frozen-study→deterministic-replay lineage bridge；必须同时验证 Stage 3C-37 checksum、两侧 study identity、Stage 3C-27 identity、source-state hash 与 winner reconstruction。
- 下一边界转为只读跨 panel crossing-opportunity 分解，不授权新 source 搜索、value、keep/revert、learned weight 或 permanent retention。

## 0.155.0

- 将当前具有规范效力的活动文档统一改为中文权威文本，以减少术语、权限边界和证据表述中的翻译歧义。
- 保留代码标识、CLI、协议字段、任务类型、枚举与数学符号的原始名称。
- 在 `AGENTS.md` 中增加中文权威与术语一致性规则，并增加防止活动规范文档重新退化为英文主体文本的回归检查。
- 不修改 runtime、configuration、checkpoint、Stage 3C 冻结结果或 Stage 3C-38 的授权边界。

## 0.154.0

- Rewrote `PROJECT_CHARTER.md` as the durable project mission and interpretation boundary, removing current-stage state, duplicate numbering, and universal fixed seed counts.
- Rewrote `PROJECT_GOVERNANCE.md` as a cross-version governance contract rather than an append-only version check log.
- Rewrote `PARTITIONED_SUBJECT_GRAPH_VM.md` as the current VM mechanism and safety contract; Stage 3C chronology remains in `docs/results/`.
- Preserved the prior texts under `docs/history/v0.153/` as non-normative audit snapshots.
- Added documentation-governance tests for charter, governance, and Subject VM authority boundaries.

## 0.153.0

- Adds Subject VM Stage 3C-37 query-level near-exact tie origin audit over deterministic replays of both frozen rank-two source panels.
- Reproduces all 1,728 multi-candidate queries, frozen Stage-3C-27 counts and stored winner identities while requiring exact source-state hash identity.
- Resolves all seven Stage-3C-27 `1e-8` near-tie cases as strict positive float64 age-one margins under the actual runtime `1e-12` comparator; latest-on-tie changes no winner.
- Shows the candidate directions and stored second coordinates are distinct, with 1,715–2,140 float32 ULP separation; direct-float32 score instability is explicitly counterfactual because runtime scoring is float64.
- Freezes a selector-consistent qualification overlay without rewriting historical artifacts and authorizes the disjoint-panel crossing replication as the next separate stage.

## 0.152.0

- Adds the Stage 3C-36 checksum-bound read-only cross-panel geometry transport decomposition.
- Finds candidate support is identical across all 18 sources and median winner reuse remains 0.4643.
- Localizes the 387 to 369 age-one occupancy change primarily to same-first-state query composition (344 to 320), not conditional selection rates.
- Finds strict-versus-older local-step separation remains about 200-fold, while five additional near-exact ties directly trip the formal Stage-3C-28 qualification gate.
- Leaves exact tie origin unresolved and blocks gate relaxation, source replacement and crossing replication.

## 0.151.0

- Moves operator workspace configuration from `se-study` to the dedicated `se-workspace` command while preserving the existing `.se-workspace.toml` schema and settings.
- Adds `se-workspace path result|patch` for scripts and Git handoff without re-declaring an already configured directory.
- Replaces the unconditional full process in `AGENTS.md` with explicit scoped-fix, standard-code, scientific-freeze and release-handoff profiles in `docs/WORKFLOW_PROFILES.md`.
- Keeps branch and commit commands mandatory while making merge, tag, archive and full release checks conditional on a versioned handoff.
- Leaves Stage 3C-35 evidence and the Stage 3C-36 scientific frontier unchanged.

## 0.150.0

- Adds project-external `patch_dir` workspace configuration and requires directory-prefixed patch paths in Git handoff commands.
- Preregisters Stage 3C-35 on disjoint source seeds 12401–12409 without changing the frozen rank-two protocol.
- Stops the chain when Stage 3C-28 rejects the new panel because the Stage 3C-27 geometry prerequisite does not reproduce.
- Finds pooled strict-geometry age-one selection decreases from 386/387 to 363/369 and exact latest-tie use increases from 1/864 to 6/864; only 12402 and 12408 pass all three per-source diagnostics.
- Leaves the crossing classifier untested rather than replacing seeds or relaxing the gate.

## 0.149.0

- Adds the Stage 3C-34 read-only event-level audit over the frozen Stage 3C-33 eight-arm trajectories.
- Requires identical 144-event support across all conditions, alignment modes, and live/control roles and exactly reproduces each Stage 3C-33 source-balanced fact vector.
- Finds exposure-dependent Subject-VM action-potential divergence in all nine sources, any sampled-action crossing in seeds 12305, 12307, and 12308, and alignment-specific action crossings only in 12305 and 12308.
- Localizes four alignment-specific sampled-action crossings followed by twelve differential Objective-Fact events, eight of them delayed after the crossing event; these two sources exactly match the two nonzero Stage 3C-33 effects.
- Shows seed 12307 has an alignment-common action transition removed by the cross-mode contrast and finds no differential Objective-Fact crossing later cancelled only by source balancing.
- Records that exact numeric action-boundary distance is not observable from the frozen trace because full masked policy logits and the categorical draw are not persisted.
- Extends repository governance so every delivered iteration includes concrete branch, patch, commit, merge, and annotated-tag Git commands.

## 0.148.0

- Reorganizes the active documentation contract without changing scientific evidence, runtime behavior, configuration, or checkpoint schema.
- Rewrites `ARCHITECTURE.md` as a current structural contract rather than a per-version experiment diary.
- Rewrites `SCIENTIFIC_ISSUES.md` as an active issue registry with explicit status and next evidence boundary.
- Replaces append-only Stage 3C status sections with a typed task progress tree separating mainline experiments, branch experiments, parameter exploration, evolution code, engineering, and documentation governance.
- Adds `AGENTS.md` with mandatory Git-title types, branch policy, document placement, experiment governance, validation reporting, and three-artifact delivery rules.
- Adds a frozen Subject VM Stage 3C result ledger and regression tests preventing renewed document-boundary drift.

## 0.147.0

- Adds Subject VM Stage 3C-33 three-condition exposure-length propagation intervention.
- Separates observation-horizon effects from temporary-exposure effects with 3/8, 3/11 and 6/11 exposure/horizon conditions over the same four-arm source panel.
- Adds live-ledger dose-integrity assessment proving identical transaction/update identity and an exact target-tick exposure increase from 48 to 96 in all 18 source×mode comparisons.
- Audits evaluation support and rejects rollback-complete one-tick windows as the primary exposure estimator because their completion set changes with rollback duration.
- Adds a fixed-common-horizon full-trajectory estimator using identical 144-event support per source, mode and role.
- Freezes sparse exposure-dependent trajectory effects in seeds 12305 and 12308, with no stable signed or absolute Objective-Fact coordinate across nine sources.
- Persists the governance rule that exposure studies must separately verify ledger dose, common trajectory support and observation coverage.

## 0.146.0

- Adds Subject VM Stage 3C-32 four-arm runtime subject-time alignment intervention from shared frozen rank-two source checkpoints.
- Adds identity and cyclic-donor association-coordinate policies through one deterministic sort/copy path while preserving exact per-tick float32 marginals.
- Advances trace checkpoint storage to v10 to persist explicit alignment policy; v9 and older checkpoints retain native behavior.
- Binds alignment mode, port and source-tick origin into paired branch identity and rejects incomplete or mismatched lineage.
- Adds source-balanced 21-coordinate difference-in-differences with manipulation, compute/storage and forced-rollback integrity screens.
- Freezes the nine-source result: selector identity and update routing change in all sources, while nonzero Objective-Fact cross-mode evidence appears in only one source and no coordinate is stable.

## 0.145.0

- Adds Subject VM Stage 3C-31 read-only subject-time alignment ablation over frozen Stage 3C-23 rank-two checkpoints.
- Preserves the exact per-tick second-coordinate marginal multiset, authoritative raw-threshold candidate opportunity and candidate-evaluation count while breaking each coordinate value's binding to its own subject history.
- Restricts the primary comparison to within-first-state competitions and reports all 21 selected-history objective-fact contrasts component-wise without scalar value or automatic keep/revert.
- Adds a checksum-bound CLI, decision protocol, declarative nine-source workflow and regression tests without runtime or checkpoint changes.
- Freezes 460 same-state competitions across nine sources: alignment ablation changes 39.53%–74.51% of winners and lowers the median age-one fraction from 51.85% to 22.92%.
- Finds nine objective-fact coordinates with larger absolute contrast after ablation in all nine sources, but no stable negative coordinate and no uniform 21-coordinate direction; retains all value, learning and retention authorizations as false.

## 0.144.0

- Adds Subject VM Stage 3C-30 zero-weight rank-collapse and bounded positive second-coordinate weight robustness audit.
- Finds rank collapse changes 6.25%–17.71% of multi-candidate winners while preserving first-state occupancy exactly; positive weights `0.1–10` preserve nearest-second-coordinate within-state ordering in all sources.
- Excludes the independent top-level native `src/gui/` workspace from release-freshness hashing while retaining `src/se/gui/` and all Python product code in the test boundary.
- Adds no learned weight, reward, runtime write or permanent retention.

## 0.143.0

- Adds Subject VM Stage 3C-29 read-only transition-class and opportunity-conditioned basin assessment.
- Excludes the 16 forced single-candidate assignments per source and verifies the checksum-bound Stage 3C-28 lineage before analysis.
- Finds raw exact-transition enrichment in 9/9 sources but only 0.908–1.165× enrichment after conditioning on current state, with no universal dominant transition class.
- Finds nearest same-state second-coordinate opportunities selected at rate 1.0 and non-nearest opportunities at 0.0 in all nine sources; selected local-step mismatch medians are 0.425–0.533 of unselected medians.
- Freezes and summarizes the complete Stage 3C-23→29 addressing chain without runtime/checkpoint changes or authorization of learning, value, causal credit or permanent retention.

## 0.142.0

- Adds Subject VM Stage 3C-28 read-only discrete-state and subject-anchored recurrent-basin assessment.
- Shows that three first-coordinate states are shared across all nine sources but same-phase transition agreement has no consistent excess over cross-phase agreement.
- Shows that the second visible coordinate is overwhelmingly subject anchored (ICC 0.9966–0.9988) and that same-state winners are enriched 1.80–2.08× over candidate availability without exact token repetition.
- Adds a reproducible nine-source study workflow, decision protocol, CLI and tests without runtime or checkpoint schema changes.

## 0.141.0

- Adds Subject VM Stage 3C-27 read-only visible-token trajectory kinematics assessment.
- Separates source-boundary single-candidate forcing, exact latest-on-tie selection and strict age-one normalized-dot geometry.
- Finds 386 of 387 multi-candidate age-one selections are strict geometry wins; only one query requires latest tie-break.
- Finds strict age-one queries have roughly 200-fold smaller local normalized-token steps than older-winner queries, with selected age strongly tracking first-readout state persistence and recurrence.
- Adds a reproducible CLI, workflow, decision protocol and regression tests without runtime or checkpoint changes; permanent retention and learning claims remain unauthorized.

## 0.140.0

- Adds Subject VM Stage 3C-26 read-only historical-age and query-phase opportunity assessment.
- Separates 16 source-boundary assignments with only one eligible candidate from the remaining 96 multi-candidate queries per source.
- Finds age-one candidate occupancy remains highest or tied after forced assignments are removed, while reused winners arise earlier than single-use and unselected events.
- Confirms raw opportunity count does not fully explain reuse: opportunity-normalized reused-winner selection rate is at least the single-use rate in all nine sources.
- Adds a reproducible CLI, workflow, protocol and regression tests without runtime or checkpoint changes; permanent retention and learning claims remain unauthorized.

## 0.139.0

- Adds Subject VM Stage 3C-25 read-only deterministic winner-basin reuse assessment.
- Separates absolute and score-spread-normalized best-versus-second margins from historical-event eligibility opportunity and repeated winner occupancy.
- Confirms across nine independent sources that reused winners are not concentrated in the smallest normalized margins and are selected across distinct exact query vectors.
- Adds a reproducible CLI, declarative study workflow, decision protocol and regression tests without changing runtime or checkpoint schemas.
- Keeps permanent retention, automatic keep/revert, scalar reward, topology evolution and universal-attention claims unauthorized.

## 0.138.0

- Adds Subject VM Stage 3C-24 read-only rank-two selection coverage and score-margin assessment.
- Reconstructs every delay-valid, nonzero and above-threshold candidate and exactly verifies stored latest/top-1 event IDs and similarities.
- Confirms rank-one and rank-two arms retain the same 112 eligible historical events and 432 above-threshold references per source.
- Finds rank two eliminates exact best-score ties but selects a strict subset of rank-one event identities in all nine sources, lowers inverse-Simpson effective coverage and increases reuse concentration.
- Adds no runtime or checkpoint field, persistent memory, addressing change, learned weight, retention authorization or scientific learning claim.

## 0.137.0

- Adds Subject VM Stage 3C-23 dual-readout rank reachability assessment.
- Extends the experiment-only fixed bootstrap with an optional second readout-only node on token port 30; old defaults, config identity and checkpoint schema remain unchanged.
- Screens existing objective input coordinates without value semantics and selects port 7 by a frozen geometry-only rule on the nine-source panel.
- Compares duplicated uncertainty rank-one geometry against uncertainty plus local-resource-ratio-3 rank-two geometry while similarity, latest top-1, target/carrier, delta, exposure and rollback remain fixed.
- Finds rank two in 9/9 sources but no increase in temporary commits or stable objective coordinates; permanent retention and learning claims remain unauthorized.

## 0.136.0

- Adds Subject VM Stage 3C-22 selected historical-event coverage and reuse assessment.
- Reconstructs delay-valid, nonzero and above-threshold candidate opportunity from read-only control checkpoints and verifies stored latest/top-1 selections exactly.
- Separates unique selected-event coverage from reference count, repeated selection, Gini concentration and Shannon/inverse-Simpson effective event counts.
- Confirms the uncertainty readout changes ranking without changing candidate eligibility: 112 unique eligible events and 432 above-threshold references remain available per source, while only 85–94 identities are selected and maximum reuse rises to three.
- Adds no runtime state, checkpoint field, addressing rule, update scale, retention policy or permanent write.

## 0.135.0

- Adds Subject VM Stage 3C-21 subject/event-specific objective-input readout assessment.
- Adds an experiment-only readout-only node 8 with no action output, no local eligibility and one association-visible trace to token port 29.
- Compares the same node fed by `constant-one` input port 0 or `uncertainty-mean` input port 11 while similarity, candidate limit, target family, carrier, update scale, exposure, rollback and retention remain fixed.
- Verifies identical pre-bootstrap sources, selected subjects and read-only objective behavior; thought tokens differ only on the authorized port-29 readout.
- Finds within-tick subject variance in all nine sources and within-subject temporal variation in 143/144 subjects; selected delays spread across 1–6 instead of collapsing to delay 1.
- Finds no additional commits or stable objective coordinates: both arms commit 144 times and remain 0/21, while completed windows change 129 to 125 and objective-divergent sources 3/9 to 2/9.
- Adds a common nine-node study config, workflow, decision protocol, CLI and deterministic tests without checkpoint-schema or persistent-memory growth.
- Authorizes no uncertainty value semantics, causal-credit conclusion, permanent retention, learning, subjecthood or universal-attention claim.

## 0.134.0

- Adds Subject VM Stage 3C-20 fixed-bootstrap visible graph-state readout reachability assessment.
- Adds an experiment-only, default-off node-0-state to association-visible token-port-29 readout without changing project config identity, checkpoint schema, similarity, candidate limit, update scale or permanent-retention policy.
- Verifies identical pre-bootstrap sources, selected subjects and read-only objective behavior across baseline/readout arms; thought tokens may differ only on the authorized visible coordinate.
- Shows centered visible rank rising from 0 to 1 and nontrivial normalized-dot score spread, while within-tick subject variance remains zero and every source shares the same temporal trajectory.
- Records that the readout changes selected associations from delay 1 to delay 2 and reduces funnel coverage without producing any stable objective coordinate.
- Adds the Stage 3C-20 workflow, decision protocol, CLI and deterministic tests; no runtime persistent-memory or checkpoint-schema growth is introduced.

## 0.133.0

- Adds Subject VM Stage 3C-19 external association-visible token-geometry separability assessment.
- Confirms ports 29-31 are constant `[0,0,1]` across 1,152 frozen-panel tokens; centered rank is zero and all 3,888 eligible normalized-dot scores are 1.0.
- Adds the Stage 3C-19 workflow, decision protocol, CLI and deterministic tests without runtime or checkpoint schema changes.
- Authorizes no retention, value, learning, subjecthood or universal-attention claim.

## 0.132.0

- Adds Subject VM Stage 3C-18 bounded association candidate-allocation assessment.
- Preserves latest-on-tie addressing and compares a one-candidate baseline with an at-most-two-candidate equal-weight objective-fact aggregation under one unchanged proposal/update budget.
- Adds fixed-capacity primary/secondary association audit facts and upgrades the trace checkpoint schema to v9 while preserving legacy primary associations and empty secondary defaults.
- Records candidate reference count, delay distribution, unique historical-event coverage and event-reuse concentration outside the runtime learning path.
- Finds that top-2 adds 864 secondary references, 28 proposals and 8 completed windows, but no commits, no unique-event coverage and no stable objective coordinate; objective divergence incidence changes from 3/9 to 2/9 sources.
- Adds the Stage 3C-18 workflow, decision protocol, CLI, packaging contract and deterministic isolation/checkpoint tests.
- Authorizes no learned attention weights, scalar objective, permanent retention, causal-credit claim, learning claim or general-attention claim.

## 0.131.0

- Adds Subject VM Stage 3C-17 equal-similarity temporal tie-break assessment.
- Preserves the nine-source, 32-entity, eight-tick, exposure-three carrier-on `edge_forward_gate` baseline and changes only latest-versus-oldest tie resolution.
- Adds a paired-plan runtime override without changing config identity, checkpoint schema or persistent memory.
- Finds 1008/1008 latest-arm assignments at delay 1, while the oldest arm spans delays 1–6 but reuses only 32 historical events per source with maximum reuse six.
- Finds 942 versus 801 modulation proposals, 129 versus 105 completed windows, and 3/9 versus 2/9 sources with objective divergence; both arms remain 0/21 stable coordinates.
- Adds workflow, decision protocol, CLI, isolation tests and checkpoint-free packaging.
- Authorizes no value ranking, causal-credit conclusion, permanent retention, automatic keep/revert, topology evolution, learning, subjecthood or universal-attention claim.

## 0.130.0

- Adds Subject VM Stage 3C-16 fixed-bootstrap edge eligibility-carrier reachability assessment.
- Extends the short paired study bootstrap with an explicit `edge_forward_gate` target route and a separately audited edge-0 local-carrier switch.
- Holds the frozen nine-source, 32-entity, eight-tick, exposure-three CPU panel fixed while changing only the existing edge eligibility flag/gate.
- Preserves the carrier-off zero-window arm as an unreachable-funnel baseline rather than treating it as a Stage-3C-8 replicate.
- Requires identical pre-bootstrap source state/config hashes, stable-subject selection, read-only control behavior and read-only token/association/modulation funnel across arms.
- Finds 0 target bindings/commits/windows with the carrier off and 688 bindings, 144 temporary commits and 129 paired windows with the carrier on; the reachable arm remains 0/21 stable objective coordinates.
- Adds a declarative Stage 3C-16 workflow, decision protocol, CLI, packaging contract and deterministic isolation tests.
- Authorizes no value semantics, causal-credit conclusion, automatic keep/revert, permanent retention, topology evolution, learning, subjecthood or universal-attention claim.

## 0.129.0

- Adds Subject VM Stage 3C-15 external six-family local-sensitivity and algebraic-degeneracy assessment.
- Replays bounded `±0.05` one-step probes from the same checksum-bound quiescent source checkpoints without persisting probe mutations or adding runtime/checkpoint state.
- Separates first-post-bootstrap and warmed-delayed-edge operating contexts so delay-dependent edge sensitivity is not misclassified as structural inactivity.
- Reports action-potential, token and sampled-probability finite-difference responses together with descriptive discrete-action/objective discontinuities.
- Distinguishes local mechanical sensitivity from current single-winner eligibility reachability.
- Confirms `node_bias` and `node_input_gate` are numerically degenerate under the constant-one bootstrap input, `node_trace_gate` is token-channel sensitive, `edge_forward_gate` is delayed-context sensitive, and `edge_bandwidth` is locally inactive because the clamp is not engaged.
- Adds a declarative Stage 3C-15 workflow, decision protocol, CLI and deterministic reproducibility tests.
- Authorizes no value ranking, causal-credit conclusion, permanent retention, automatic keep/revert, topology evolution, learning, subjecthood or universal-attention claim.

## 0.128.0

- Adds Subject VM Stage 3C-14 fixed-bootstrap parameter-family reachability assessment.
- Extends the short paired study runner with an explicit, checksum-visible bootstrap target-family route and pre-bootstrap source identity records.
- Compares isolated `node_bias` and `node_output_gate` one-hot routes on the frozen nine-source, eight-tick, exposure-three CPU panel.
- Records and rejects the algebraically degenerate `node_bias` versus constant-one `node_input_gate` pilot before scientific interpretation.
- Keeps permanent retention, scalar objectives, topology evolution, universal-attention claims and Epoch 1 entry disabled.

## 0.127.0

- Adds Subject VM Stage 3C-13 temporary-parameter-exposure adequacy assessment.
- Keeps the nine-source, 32-entity, sixteen-bootstrap-subject, eight-tick CPU panel fixed and changes only synchronized live/control exposure duration from 2 to 3 ticks.
- Adds a checksum-bound paired-plan override restricted to `rollback_after_ticks` and the required matching `control_horizon_ticks`, applied after loading the identical source checkpoint.
- Requires equal source state/config hashes, bootstrap lineage and event-by-event read-only control behavior across exposure arms.
- Finds mean effective semantic ticks per commit increasing from 1.000 to 1.993, action-potential differences from 371 to 423 and sampled-probability differences from 377 to 426.
- Finds no increase in discrete-action crossings: three events in two sources become two events in one source; both arms retain 0/21 stable objective coordinates.
- Reports export-boundary pending finalization and preserves incomplete windows without promoting them to paired evidence.
- Authorizes no claim that longer exposure is beneficial or harmful, no permanent retention, scalar objective, automatic keep/revert, causal-credit, stable-learning, subjecthood or general-attention claim.

## 0.126.0

- Adds Subject VM Stage 3C-12 trace-safe branch-horizon adequacy assessment.
- Compares branch horizons 5 and 8 on the identical nine-source, 32-entity, sixteen-bootstrap-subject CPU panel while changing no update, rollback, delta, topology or retention parameter.
- Verifies identical source checkpoint state hashes, identical bootstrap lineage and exact equality of all event-shaped trace arrays before the five-tick stop boundary.
- Keeps both horizons within complete bounded-trace coverage without enlarging runtime trace state or persisting full execution paths.
- Finds 111 versus 143 completed paired windows, but the same three discrete-action difference events in the same two sources and 0/21 stable objective coordinates in both arms.
- Separates new tail action-boundary crossings from delayed continuation of an already-diverged objective path.
- Authorizes no permanent retention, scalar objective, automatic keep/revert, causal-credit claim, stable-learning claim or general-attention claim.

## 0.125.0

- Adds Subject VM Stage 3C-11 independent-source sample-adequacy assessment.
- Keeps the 32-entity, five-tick, sixteen-bootstrap-subject contract unchanged and expands only the predeclared independent source panel from three to nine seeds.
- Reports source-level action/objective divergence incidence, completed-window nonzero-source incidence, descriptive Wilson intervals and source-prefix sensitivity without promoting entities, subjects or windows to independent replicates.
- Corrects Stage 3C-10 contract interpretation: paired admission/evaluation symmetry is distinct from later shadow-transaction path equality after the live branch has altered its own future internal path.
- Adds explicit trace-retention coverage so long-horizon divergence counts cannot be misreported as complete zeros after ring overwrite.
- Separates per-run artifact integrity checksums from a deterministic Stage 3C-11 semantic-result hash based on source state identities and score-free analysis results.
- Finds 111 fully paired windows across nine sources, but only two sources with trace-level action/objective divergence and one source with a nonzero completed-window objective vector; no objective coordinate passes the descriptive stability screen.
- Authorizes no permanent retention, scalar objective, automatic keep/revert, causal-credit claim, stable-learning claim or general-attention claim.

## 0.124.0

- Adds Subject VM Stage 3C-10 external funnel, update-visibility and paired-branch divergence diagnostics.
- Records bounded association rejection reason and eligibility age-at-binding fields while preserving v0.123 checkpoint compatibility.
- Reports source/subject funnel coverage, raw and canonical rejection classes, update magnitude/range ratios, temporary-effect exposure, addressing concentration, target reuse, branch divergence timelines and aggregation sensitivity.
- Reproduces the v0.123 three-source study without changing its mechanism or parameters: pairing and rollback contracts remain intact, while parameter-level effects rarely cross the discrete-action boundary.
- Keeps fixed bootstrap addressing explicitly replaceable and authorizes no permanent retention, scalar objective, causal claim, learning claim or general-attention claim.

## 0.123.0

- Adds the Stage 3C-9 short fixed-bootstrap paired data-study runner and workflow.
- Mirrors guarded-live admission in read-only control through zero-write control reservations.
- Adds explicit export-boundary transient finalization without additional semantic ticks.
- Produces a three-source score-free paired infrastructure pilot with no permanent retention.

## 0.122.0

- Adds Subject VM Stage 3C-8 component-wise reproducibility assessment outside the runtime.
- Requires checksum-valid Stage-3C-7 assessments that passed their engineering screen and revalidates referenced Stage-3C-6 exports.
- Uses independent source checkpoints as the highest replicate level, stable subjects within sources, and paired windows within subjects.
- Computes the source replicate as a mean of per-subject window means so subjects with many windows cannot dominate the cross-source result.
- Collapses identical repeated source inputs and rejects conflicting data for the same source-state hash.
- Reports per-coordinate sign counts, source values, mean, median, sample dispersion, MAD, extrema and configurable central quantile intervals.
- Adds the `se-subject-vm-component-reproducibility` command.
- Defines no coordinate value weights, universal scalar objective, benefit score, automatic keep/revert decision, causal authorization or permanent parameter retention.

## 0.121.0

- Adds Subject VM Stage 3C-7 repeated paired-evidence adequacy and integrity assessment outside the runtime.
- Verifies Stage-3C-6 export checksums and referenced final checkpoint file/state identities before assessment.
- Reports independent source-state count, duplicate source use, paired-window coverage and explicit unpaired reason classes.
- Audits rollback failures, pending writes, locked rows, objective-fact clipping and paired evaluation count-cost matching.
- Reports component-wise alive-entity, primary-subject, entity-state and environment-field branch divergence without treating divergence as automatic invalidity.
- Provides explicit configurable engineering screening thresholds, defaulting to three independent shared-checkpoint pairs, while denying universal scientific sufficiency.
- Adds the `se-subject-vm-paired-evidence` command.
- Defines no objective-coordinate weights, scalar score, automatic keep/revert decision, permanent parameter retention or causal authorization.

## 0.120.0

- Adds Subject VM Stage 3C-6 shared-checkpoint paired-evaluation planning, execution and export.
- Requires a trusted quiescent source checkpoint with empty evaluation/live-write ledgers, no pending writes and no locked rows.
- Freezes guarded-live and read-only-control branch identities against source state hash, exact final tick and canonical branch configuration.
- Permits only `subject_vm.live_write.enabled` to differ between the two branch contracts.
- Persists branch identity and plan hash in final checkpoint lineage and verifies them during export.
- Extracts only completed, rollback-verified Stage-3C-5 windows and pairs them by stable subject, source event, window and target/update contract.
- Emits component-wise objective differences while preserving unpaired windows and explicit pairing loss.
- Defines no scalar score, fixed value weighting, automatic keep/revert decision, permanent parameter retention or automatic causal claim.
- Adds the `se-subject-vm-paired-evaluation` plan/run/export command.

## 0.119.0

- Adds Subject VM Stage 3C-5 fixed-capacity objective evaluation windows.
- Uses one evidence schema for guarded-live windows and read-only controls under the same prepared transaction contract.
- Records 21-dimensional objective fact sums, absolute sums and maximum absolute values together with observation and action-result counts.
- Observes only future events and marks guarded-live windows complete only after exact Stage 3C-4 rollback.
- Keeps control windows parameter-read-only and completes them at the same configured horizon.
- Stores target, candidate-delta and rollback-integrity metadata without full activation paths or eligibility snapshots.
- Defines no scalar score, fixed value weights, reward, utility, valence, runtime counterfactual or automatic keep/revert decision.
- Keeps registration and observation costs count-only with no entity-energy debit or additional parameter write.
- Upgrades v0.118 checkpoints to an empty evaluation ledger without fabricating evidence.

## 0.118.0

- Adds Subject VM Stage 3C-4 explicitly opted-in guarded live parameter writes.
- Requires a previously prepared and rollback-verified Stage 3C-3 transaction plus a second exact float32 compare-and-swap before commit.
- Records committed targets in a fixed-capacity per-subject applied ledger with bounded pending, target-count and absolute-delta window budgets.
- Forbids overlapping pending writes to the same stable target and applies each event all-or-none.
- Automatically attempts exact post-value-guarded rollback before activation when the short window expires.
- Locks further writes for a subject after rollback failure instead of silently accepting partial recovery.
- Supports a trajectory-neutral Stage 3C-4 control with the same contract and `enabled=false`.
- Keeps commit and rollback costs count-only, with no energy debit, topology write, event-defined reward or Epoch-1 claim.
- Upgrades v0.117 checkpoints to empty live-write ledger and trace metadata without fabricating applied updates.

## 0.117.0

- Adds Subject VM Stage 3C-3 exact float32 compare-and-swap shadow transactions.
- Validates all proposed targets as one all-or-none event transaction before any application is considered.
- Applies projected values only to a private fixed-width shadow vector and verifies exact rollback to captured pre-state.
- Rejects stale targets, changed current values, inconsistent projected values, nonfinite shadow values and over-wide transactions.
- Persists shadow transaction evidence and count-only plasticity cost units without debiting entity energy.
- Upgrades v0.116 checkpoints to empty shadow-transaction metadata without fabricating applied updates.
- Keeps permanent parameter, eligibility, retained-state and topology writes unauthorized; recorded parameter writes remain zero.

## 0.116.0

- Adds Subject VM Stage 3C-2 bounded update-safety proposals without graph parameter writes.
- Revalidates stable target ID, slot, expression state, family kind and required port before forming a candidate delta.
- Uses the role-neutral bootstrap product of family proposal, historical local eligibility and configured step scale.
- Applies per-family delta clips, proportional per-event L1 scaling and configured parameter lower/upper projection.
- Persists expected current parameter values as future compare-and-swap and rollback guards together with raw and bounded candidate deltas.
- Keeps audit-only proposals from consuming an applied long-window budget and records zero parameter writes.
- Upgrades v0.115 checkpoints to empty update-safety metadata without fabricating deltas.
- Does not authorize parameter, eligibility, retained-state or topology writes, physical plasticity debit, learning claims or Epoch-1 qualification.

## 0.115.0

- Adds Subject VM Stage 3C-1 exact target proposal binding without parameter writes.
- Snapshots at most one still-valid local eligibility carrier per parameter family after decay and before current-tick activation marks.
- Prevents same-tick activity from selecting itself as historical credit and stores only bounded target metadata, not full eligibility arrays or execution paths.
- Explicitly classifies normalized-dot delayed association and single-winner eligibility selection as bootstrap biases for faster graph shaping, not universal attention claims.

## 0.114.0

- Adds Subject VM Stage 3B-3 bounded, rejectable modulation proposals over six generic parameter families.
- Uses graph-produced token coordinates for a proposal request, twenty-one objective-fact projection weights and six parameter-family weights.
- Excludes all association, proposal-request, fact-projection and target-projection controls from delayed-token similarity.
- Computes proposal strength from normalized current-minus-historical objective facts without fixed reward, valence or polarity.
- Keeps association similarity and delay out of proposal magnitude; they remain address metadata only.
- Stores only request/proposal flags, a role-neutral reason code, bounded scalar signal and six-dimensional family vector.
- Performs no concrete node/edge binding, eligibility modulation, graph parameter write, action feedback, RNG use or physical plasticity debit.
- Upgrades v0.113 checkpoints to empty proposal metadata without fabricating proposals.

## 0.113.0

- Adds Subject VM Stage 3B-2 bounded delayed association candidates inside the existing continuous token/objective-event ring.
- Uses one graph-produced token coordinate as an association request gate and excludes that control coordinate from similarity.
- Selects only strictly older candidates inside configured delay, trace-retention and local-eligibility horizons using deterministic normalized token similarity and stable tie-breaking.
- Preserves explicit unassigned outcomes for no request, zero query, missing candidates and below-threshold similarity.
- Stores only stable historical event reference, event tick, delay and similarity; no node/edge IDs, activation masks or full execution paths are persisted.
- Upgrades v0.112 Stage-3B-1 checkpoints to empty association metadata without fabricating delayed links.
- Keeps objective event coordinates unsigned and disconnected from eligibility modulation, graph parameter writes, action output and RNG consumption.
- Does not implement credit assignment, modulation, plasticity, physical graph costs, GPU execution or Epoch-1 qualification.

## 0.112.0

- Adds Subject VM Stage 3B-1 short-lived local node/edge eligibility carriers inside the existing unified graph.
- Marks only graph-selected actual executed-node output and bandwidth-bounded edge transmission; no historical execution path is copied into the token/event ring.
- Adds deterministic elapsed-tick decay, clipping and fixed-horizon expiry with checkpointed accounting counts only.
- Preserves structural eligibility gates/flags across birth while resetting dynamic values and ages; clone, checkpoint, compaction and death follow the existing stable-owner lifecycle.
- Upgrades v0.111 Stage-3A runtime/storage payloads to explicitly empty local eligibility without fabricating historical activity.
- Keeps objective events unsigned and entirely disconnected from eligibility updates in this stage; unassigned events remain valid.
- Keeps action outputs, entity trajectories and RNG consumption neutral relative to Stage 3A for the same graph.
- Does not implement token/event matching, credit assignment, parameter plasticity, physical cost debit, GPU execution or Epoch-1 qualification.

## 0.111.0

- Adds Subject VM Stage 3A graph-produced continuous internal tokens and bounded objective-event history.
- Rejects persistent per-event node/edge path storage: no executed-node IDs, transmitted-edge IDs, activation masks or whole-network snapshots enter the long-term ring or checkpoint.
- Adds generic per-node token readout ports and gates so the graph, rather than the engine, chooses which internal values contribute to a fixed-width token.
- Keeps continuous token geometry as the authoritative representation; cryptographic or avalanche hashes are not used for learning or attribution.
- Records objective action resolution, stable subject references, sampled probability and post-commit body/position/information/raw-store deltas without reward, valence or polarity.
- Makes trace memory independent of graph node/edge capacity and preserves bounded expiry, birth/death reset, compaction, clone, checkpoint and Stage-2 empty-ring upgrade behavior.
- Keeps eligibility, credit, plasticity, physical cost debit, topology development, GPU execution and Epoch 1 qualification unauthorized.

## 0.110.0

- Freezes a machine-readable routing-ownership contract before Stage-3 trace/plasticity work.
- Retains legacy knowledge residual, latent router and working-memory implementations as fixed-cognition baselines for old configurations, checkpoints and comparison panels; no automatic semantic migration is performed.
- Makes Stage-2 Subject VM the sole optional primary-path action-residual owner and rejects configurations that also enable legacy knowledge, latent, working-memory or sparse-selection routing.
- Adds a runtime defense at the policy boundary against simultaneous realized legacy knowledge residuals and Subject VM action potentials.
- Keeps knowledge provenance stores, functional modules and candidate/group graphs outside Subject VM as objective storage, embodied mechanisms or observations reachable only through future narrow adapters.
- Adds architecture tests proving `subject_vm` does not import concrete knowledge, differentiation, social or candidate-subject implementations.
- Serializes isolated pytest file shards to remove cross-shard tool-resource races caused by round-robin membership changes while preserving deterministic shard reports.
- Preserves disabled and legacy configuration identity, historical checkpoint behavior, action strategy, physical masks, action sampling and world-commit ownership.
- Does not implement objective event traces, delayed plasticity, topology development, physical graph costs, GPU Stage-2 execution or Epoch-1 qualification.

## 0.109.0

- Freezes and implements the Stage-2 CPU-reference activation adapter for `partitioned-subject-graph-vm-v1`.
- Adds approved objective input ports and bounded action-potential output ports without fixed reward, trust, knowledge value, role or group semantics.
- Adds four role-neutral scalar operators, region update schedules, deterministic within-tick phases, strict zero-delay causal ordering and one-tick recurrent edges.
- Adds bounded node, edge-bandwidth and aggregate output execution with no random-number consumption.
- Integrates graph action potentials into the existing policy logits before the existing physical action mask and categorical arbitration; no competing controller or action lifecycle is introduced.
- Adds structural and use accounting as checkpointed counts only; Stage 2 does not debit physical energy or authorize selection interpretation.
- Preserves exact disabled, Stage-1 and enabled-but-empty CPU trajectories, and restores v0.108 Stage-1 runtime/storage payloads with zero activation bindings.
- Declares Stage-2 execution CPU-reference-only and rejects GPU execution rather than silently dropping graph effects.
- Hardens full-suite validation by draining concurrent pytest shards through per-shard files, and makes `conda-check` reject an unactivated environment before it can test against a stale editable checkout.
- Does not implement usage traces, delayed plasticity, topology mutation, developmental expression, physical graph costs, Epoch 1 experiments or subjecthood claims.

## 0.108.0

- Implements Stage 1 inert `partitioned-subject-graph-vm-v1` infrastructure under `src/se/subject_vm/` without routing graph output into action.
- Adds disabled-by-default versioned configuration with exact canonical normalization and rejection of concrete cognition fields such as trust, friend/enemy, knowledge value, interest reward and group bonuses.
- Adds fixed-capacity unified node/edge identity storage partitioned into the four frozen computational regions, including internal state, activation metadata and future plasticity-eligibility placeholders.
- Adds stable entity/subject ownership, structural birth inheritance with dynamic-state reset, death cleanup, slot reuse protection, explicit compaction boundary, clone, checkpoint and regional-branch handling.
- Preserves frozen legacy config identities and checkpoint config hashes when the Subject VM is disabled; compatible checkpoints lacking the new field restore safely.
- Declares a host-authoritative Stage-1 CPU/GPU-hybrid contract with no device allocation, synchronization, random-number use, action effect or runtime cost.
- Adds exact neutrality tests for disabled versus enabled-but-empty CPU trajectories and a short infrastructure smoke configuration.
- Does not implement activation routing, delayed plasticity, graph mutation/costs, relation/group replacement, Epoch 1 qualification or any subjecthood claim.

## 0.107.0

- Freezes `partitioned-subject-graph-vm-v1` as the primary entity-subject implementation direction without changing runtime behavior.
- Allows preset general cognitive architecture and initially biased computational regions while forbidding preset concrete cognition, subjective valence, social concepts and role conclusions.
- Defines one stable node/edge identity space with fast sensorimotor, persistent-state, delayed-association and integrative-drive regions, shared activation routing and later delayed-plasticity routing.
- Defines causal phase safety, bounded objective provenance, unassigned consequence, developmental activation and separate structural/runtime/memory/bandwidth/plasticity costs.
- Replaces the Epoch 1 primary contract with functional qualification v2: delayed history use, behavioral intervention, baseline exceedance, cost compensation and independent replication without requiring matching representations.
- Marks D1-X/Y as rejected primary subject models while retaining them as fixed-cognition comparison baselines and engineering fixtures.
- Authorizes only the next inert schema/storage implementation stage; action influence, plasticity, group rules and subjecthood claims remain unauthorized.

## 0.106.0

- Adds opt-in `delayed-multichannel-interest-v2`, retaining D1-X material return as one short-horizon channel rather than complete partner value.
- Attributes transferred knowledge to its stable source only after later receiver-side verification against a realized five-dimensional outcome.
- Records signed prediction quality, confidence-weighted evidence and verification delay, and settles knowledge on an independent long window and learning rate.
- Keeps material and knowledge evidence separately auditable; verified information quality is explicitly not yet causal information use or downstream fitness benefit.
- Adds checkpoint-compatible knowledge-interest ledgers, orphaned-source accounting, D1-Y configuration/debug tools, workflow and tests.
- Freezes debug seed 106011: 234 knowledge evidence events and six knowledge settlements occur, but population falls below the debug floor and 110 events expose the missing historical-subject relation store.
- Preserves legacy relation semantics and protocol identity when the new schema is disabled; no Epoch 1, group-rule, gene, selection or subjecthood authorization is granted.

## 0.105.0

- Adds opt-in `delayed-material-interest-v1` relationship updates and keeps exact legacy fixed SHARE trust semantics by default.
- Removes immediate trust gain/loss from the D1-X configuration; successful transfers create bilateral familiarity and accumulate directed realized giving/receiving ledgers and partner-return learning.
- Settles material-interest windows after a configured delay, moving directed partner value toward the observed share of material returned by that partner within the bilateral evidence window, without group, role, lineage or genotype bonuses.
- Adds relation-network metrics, D1-X configuration/debug tools, a staged Epoch 1 entry contract and a declarative debug workflow.
- Keeps Epoch 1 unqualified: non-material consequences, predictive validity, independent long-horizon replication and shared-checkpoint neutralization are still required.
- Preserves old config identity and checkpoint compatibility when the new schema is disabled.

## 0.104.0

- Introduces versioned scientific epochs separating long-horizon emergence from short mechanism development.
- Registers the entity-subject prototype gate as a realized interest-feedback network and the group-subject prototype gate as effective group-owned rules; current fixed SHARE trust and threshold groups explicitly fail both gates.
- Adds `se-epoch show`, `freeze-base`, `region-plan` and `region-branch`.
- Freezes qualified full-world checkpoints together with matching qualification, registry and SHA-256 lock.
- Adds `regional-active-set-branch-v1`, preserving the complete environment coordinate frame while pruning outside entities, cross-boundary relations and delayed messages.
- Records regional pruning as an intervention rather than biological death or exact full-world continuation.
- Defers physical-grid cropping until source-coordinate, halo/open-boundary flux and relaxation contracts exist.
- Adds D1-W workflow, tests and documentation; no epoch transition, interest-feedback relation update or group rule is claimed.

## 0.103.0

- Separates movement resistance from communication-medium openness instead of forcing terrain to affect locomotion and signal transport in the same direction.
- Adds opt-in independent signal-openness mosaics for field diffusion and direct-message attenuation while preserving exact legacy defaults.
- Reports movement-resistance and signal-openness variance and spatial correlation as map properties rather than universal laws.
- Freezes D1-U CPU/GPU-hybrid corrected-semantics evidence while retaining the failed population-readiness boundary.
- Assesses direct conflict as a future explicit, low-lethality, default-disabled `INTERFERE` actuator and does not enable attack or synthetic body damage.
- Adds D1-V workflow, tests, documentation and console entries.

## 0.102.0

- Replaces synthetic rival-harvest body damage with observational depletion pressure; actual harvest depletion remains the sole resource-competition commit.
- Makes resource signals read post-harvest current resource state.
- Adds opt-in terrain-resisted field diffusion and terrain/distance-attenuated direct messages with exact disabled-default compatibility.
- Freezes the same-seed D1-T CPU/GPU-hybrid diagnostic disagreement and adds D1-U backend debug contrast without scientific parity claims.
- Adds D1-U workflow, tests, documentation and console entries.

## 0.101.0

- Closes D1-S as an overall formal failure: all seeds reproduce structured processing division, but seed 100101 violates the preregistered population floor.
- Diagnoses absent scout-like division as a missing physical value chain rather than a simple shortage of ticks or group labels.
- Adds opt-in raw-load mobility burden, symmetric local rival-harvest contest, shared inherited danger reach and contest-bearing danger signals.
- Adds source-bearing direct danger-message geometry so FLEE can move away from the sender's conflict frontier on both CPU and GPU policy paths.
- Adds read-only reconnaissance diagnostics that require stable group membership, frontier signalling, same-group danger reception and directionally aligned escape; no role label or reward feeds back into simulation.
- Freezes debug seed 101011: the full physical chain is observed with a qualified debug population substrate, but no persistent reconnaissance-candidate lineage appears.
- Keeps formal social-role, multi-seed role-panel, gene, paired, selection and adaptation authorization false.
- Includes reconnaissance windows and summaries in compact result bundles and updates project version to 0.101.0.

## 0.100.0

- Freezes the supplied D1-R formal result as threshold-not-reached: all three seeds complete tick 1800, but only two reproduce at least two persistent within-group division candidates.
- Records the deep bottleneck and low final lineage breadth of seed 97103 as a confound that blocks social-structure replication and all gene-level interpretation.
- Adds configurable antipodal resource-circuit weight and uniform province-radius scaling while preserving the normalized per-channel global mean material opportunity.
- Introduces D1-S with stronger replicated material circuits, new independent seeds and unchanged genes, recipes, exchange rules, costs, group thresholds and formal division criteria.
- Adds optional whole-run minimum-population and final effective-lineage gates to the environment-structure summary.
- Extends compact result packaging to include evolution progress, group windows/summaries, environment-atlas evidence, termination and scientific-validity metadata by default.
- Adds exact size/SHA-256 verification for frozen predecessor and parameter-debug evidence.
- Closes D1-R formal-panel authorization and declares no gene-retention, paired, selection or candidate-ledger workflow in D1-S.
- Updates project version to 0.100.0.


## 0.99.0

- Scopes current-iteration placement checks to the current version while allowing local historical documentation to remain.
- Excludes `docs/迭代` and legacy `docs/v0.xx` history from active README command-duplication checks.
- Restricts declarative-workflow command-script checks to studies that actually declare `workflow.toml`, preserving retired study history.
- Recursively prunes non-current iteration files/directories and legacy `docs/v0.xx` trees only in the disposable project-archive copy.
- Adds regression coverage proving archive cleanup does not delete source-tree history.
- Makes no change to D1-R environment parameters, genome, costs, seeds, ticks, GPU semantics, or scientific authorization.
- Updates project version to 0.99.0.

## 0.98.0

- Fixes hybrid GPU D1-R runs that could fail with `GPU step omitted required resource gradients` when a same-tick death or relation-topology change made adaptive group refresh due after GPU policy preparation.
- Retains the already computed device resource gradient for the current step and downloads it only at the late CPU group-refresh boundary; the workflow remains `backend=auto` and does not fall back to CPU.
- Adds regression coverage for late prepared-gradient materialization, missing prepared state, D1-R workflow commands, and the unchanged architecture size gate.
- Keeps `runtime/sim.py` below the existing 2500-line architecture limit without relaxing the test.
- Makes no change to D1-R environment parameters, genome, costs, group criteria, seeds, ticks, or scientific authorization.
- Updates project version to 0.98.0.

## 0.97.0

- Retires D1-Q genetic-retention execution after the reported formal panel has no passing seed; preserves only historical config/demographic reproduction and packaging steps.
- Reorders the science program so replicated environment maturity and within-group functional dependence precede any genetic-retention study.
- Adds `structured-province-resource-network-v4` with four separated periodic source provinces and spatially displaced processing provinces.
- Adds `paired-complementary-recipes-v1`; every body-producing recipe consumes at least two raw channels and legacy independent conversion remains the disabled-default path.
- Extends SHARE with bounded raw-resource transfer based only on donor surplus and receiver storage capacity, with closed ledgers, reporting, clone and checkpoint state.
- Adds observational `group-functional-division-diagnostics-v1`, stable-core requirements and member-overlap group-lineage tracking without feedback or role assignment.
- Adds `se-structured-environment-config`, `se-environment-structure-summary` and the D1-R declarative workflow with one parameter-debug probe and one three-seed formal structure panel.
- Freezes exploratory seed 97011 as parameter-debug evidence: viable population, strong physical heterogeneity, real internal exchange and one persistent division-candidate lineage, below the required multiple-structured-group threshold.
- Adds no inherited coordinate, mutation change, maintenance subsidy, reproduction change, role reward, paired experiment or selection claim.
- Updates project version to 0.97.0.


## 0.96.0

- Freezes and verifies the D1-P formal result: all three seeds complete tick 1200 with healthy turnover but active endpoint expansion and uneven founder-lineage breadth.
- Replaces the insensitive absolute all-retained interpretation with `integrated-genetic-retention-audit-v2`, reporting 520 retained, 112 concentrated, 66 moderate-thinning, 6 strong-thinning and 0 lost coordinates while blocking gene-specific action under demographic confounding.
- Adds a role-neutral shared-flux source that changes only four-channel external resource regeneration from 0.027 to 0.00675 and preserves all 704 inherited coordinates, environment geometry, resource effects, costs and reproduction.
- Adds cycle-aware equilibrium qualification whose observation span must cover the longest configured environmental forcing period; short three-window trends remain advisory.
- Freezes formal pilot seed 96032, executed after the cycle-aware gate was fixed, as health- and cycle-qualified through tick 840 and authorizes only three new independent integrated-panel seeds.
- Adds thin-checkpoint and periodic-checkpoint storage controls so retention panels need not serialize the complete world at every analysis checkpoint; explicit replay checkpoints remain opt-in.
- Adds the D1-Q declarative workflow, frozen evidence locks and external result packaging. No paired or per-gene command is declared.
- Updates project version to 0.96.0.

## 0.95.0

- Records D1-O seeds 94101--94103 as complete healthy-turnover passes under the unchanged v2 contract.
- Corrects the iteration unit from one isolated gene plus repeated audit to one integrated plural subject-environment panel.
- Freezes the qualified D1-O source and verifies that it already contains 704 inherited coordinates across morphology, policy, knowledge routing, memory, capacities, functional modules and physiology.
- Adds `se-integrated-baseline`, which rejects missing genome/environment axes and copies the qualified config byte-for-byte rather than attaching another capability.
- Adds `se-gene-persistence`, a checkpoint-based equal-seed screen for retained, concentrated, thinned and lost inherited coordinates; it explicitly authorizes no causal or selection claim.
- Adds the D1-P declarative workflow with bounded panel health, persistence scanning and external result packaging; no paired or candidate-ledger step is declared.
- Updates project version to 0.95.0.

## 0.94.0

- Freezes the supplied D1-N formal qualification: all three seeds complete tick 480, pass the same canonical v2 contract, and show multi-generation founder replacement without warning or hard-stop.
- Adds `capability-affordability-budget-v1`, deriving explicit recurring, immature, development, event-debit, and maturation limits from the weakest qualified source while refusing paired or evolutionary authorization.
- Freezes the exact qualified D1-N source config and compact evidence lock inside the study rather than shipping runtime directories.
- Adds D1-O, activating one existing morphology-gene-6 interface with bounded conservative offspring endowments whose random-population mean remains the qualified fixed 0.9.
- Adds strict config-diff enforcement: only reproduction schema and endowment levels may change; environment, maintenance, resource throughput, event overhead, and parent reserve remain unchanged.
- Adds D1-O workflow steps for budget verification, config preparation, independent source health, and external result packaging; paired commands are intentionally absent until source qualification.
- Adds no new gene, reward, role, population protection, post-hoc threshold change, or long-horizon evolutionary claim.

## 0.93.0

- Adds `source-health-contract-v2`, separating advisory trajectory checks, catastrophic runtime floors, and required final qualification.
- Anchors v2 runtime events to the canonical contract SHA-256 so later threshold or protocol edits cannot reinterpret old trajectories.
- Preserves v1 source-health behavior for historical replay while preventing marginal intermediate misses from prematurely destroying recoverable v2 sources.
- Freezes D1-M as a marginal, non-promoted result: two final passes and one execution-gate false negative.
- Adds D1-N, a no-new-gene tick-480 turnover qualification with uniform maintenance and four-resource throughput calibration.
- Keeps formal seeds disjoint from all implementation-calibration panels and blocks capability attachment until all three formal sources qualify.

## 0.92.0

- Corrects the v0.91 turnover-config sidecar to the canonical
  `source_config.json.manifest.json` path used by workflow preconditions.
- Failed result bundles now include source-health reports/events, panel index,
  executed source config and manifest sidecar.
- Adds fixed conservative, non-heritable offspring investment schema v3.
- Adds D1-M three-stage turnover qualification; no new gene or paired branch.

## v0.91.0

- Terminates D1-K as `source-collapse`; alive 12--19 and founder-dominated sources do not authorize paired-effect or evolutionary interpretation.
- Adds a staged source-health execution contract with early clean termination and panel-level fail-fast behavior.
- Adds JSON workflow preconditions so failed source health blocks paired and longer stages.
- Adds parameterized D1-L substrate config preparation without introducing a new inherited capability.
- Records the development-order rule: healthy substrate, bounded capability cost, combination maturation, then effect measurement.
- Keeps post-run audit expansion paused; the new gate is an execution precondition and has no feedback to the world.

## v0.90.0

- Freezes D1-J as a valid acute storage-allocation calibration and records that its three tick-480 source trajectories are founder-dominated with only 1--8 births.
- Adds same-channel external resource recycling to the fixed storage/conversion ecology and reports explicit founder/descendant turnover metrics.
- Adds inherited conservative offspring investment on morphology gene 6 with explicit event overhead, parent reserve, and four parent-to-newborn energy-transfer levels.
- Adds a cost-, eligibility-, fertility-, genotype-, store-, field-, residue-, checkpoint-, and randomness-preserving offspring-endowment neutralization.
- Adds the parameterized D1-K source, paired, and external result-packaging workflow. The three-seed panel is calibration only and has no ecological or selection gate.


## v0.89.0

- Freezes the D1-I fixed-total conversion pilot as a valid energetic substrate effect without repeated demographic direction.
- Adds physiology `transport-metabolism-messenger-tissue-resource-v9` with inherited fixed-total four-channel storage-volume allocation while retaining D1-I fixed conversion allocation.
- Adds a genotype-, current-store-, conversion-, cost-, total-volume-, and resource-field-preserving storage-allocation neutralization.
- Adds the parameterized D1-J source, paired, and external result-packaging workflow.
- Keeps audit expansion paused and adds no threshold, reward, role label, population protection, or result feedback.

## v0.88.0

- Freezes the D1-H demand-gated sensing pilot as valid but consequence-neutral.
- Adds physiology `transport-metabolism-messenger-tissue-resource-v8` with inherited fixed-total four-channel conversion allocation.
- Adds a genotype-, storage-, cost-, total-capacity-, and resource-field-preserving conversion-allocation neutralization.
- Adds the parameterized D1-I source, paired, and external result-packaging workflow.
- Keeps audit expansion paused and adds no threshold, reward, role label, population protection, or result feedback.

## v0.87.0

- Freezes the D1-G three-seed calibration and records its fixed-budget but demand-blind limitation.
- Adds `inherited-demand-gated-affinity-budgeted-gradient-radius-v4`, which combines inherited channel bias with quantized current conservative storage demand while preserving total observation weight, extra radius, and registered costs.
- Adds the D1-H study using persistent multiscale resources and the existing resource-v5 conservative four-channel storage substrate.
- Extends CPU/GPU semantics, diagnostics, checkpoint branches, and shared-checkpoint calibration outputs for demand-gated sensing.
- Keeps audit expansion paused and updates project version to 0.87.0.

## v0.86.0

- Freezes the supplied D1-F three-seed shared-checkpoint calibration; the strongest-channel branch is mixed rather than uniformly beneficial and remains outside ecological or selection claims.
- Adds `inherited-affinity-budgeted-gradient-radius-v3`, which deterministically apportions exactly `capacity - 1` extra radius units across four resource channels by inherited fixed-budget affinity.
- Preserves the D1-F inherited capacity gene, total extra radius, maintenance/use/development costs, checkpoint state, radius-one neutralization, and CPU/device semantics.
- Adds diagnostics for mean extended-channel count and allocated extra-radius budget.
- Adds project-local ignored `.se-workspace.toml` settings and `se-study config --set-result-dir`; relative result bundle outputs now require an external configured directory and project-internal destinations are rejected.
- Changes workflow result destinations to the typed `result-path` parameter and excludes workspace settings from complete project archives.
- Adds the D1-G study, freezes D1-F evidence, and updates project version to 0.86.0.
- Adds no reward, role label, threshold, population protection, or result feedback into the simulated world.

## v0.85.0

- Freezes the supplied D1-E three-seed calibration and records its consistently negative common-radius branch without an ecological claim.
- Adds affinity-routed per-channel resource-sensing radii while preserving the existing capacity gene, costs, checkpoint contract, and radius-one ablation.
- Replaces executable study shell runbooks with typed `workflow.toml` manifests and the shell-free `se-study` runner.
- Moves iteration notes to `docs/迭代/`; local history is no longer inspected by version consistency or `conda-sync`.
- Adds artifact-only iteration-note pruning for complete project archives.

## 0.84.0

- Freezes the supplied D1-D three-seed calibration as a successful mechanism contract with consistently negative short-window inherited-radius outcomes, while retaining the no-gate interpretation boundary.
- Identifies the active substrate mismatch: D1-D used the archived non-persistent orthogonal v1 environment, so broad sensing was tested after spatial structure could relax rather than under continuously maintained scale diversity.
- Adds `persistent-multiscale-four-resource-renewal-v3`, requiring four distinct primary spatial scales and non-zero secondary modes while retaining the existing four resource channels and moving-target renewal kernel.
- Records configured spatial wavelengths and scale separation in run manifests, with matching CPU and device semantics.
- Adds the D1-E ecosystem-construction study and its ordered source, paired, and result-packaging commands; no reward, role, gate, or ecological claim is introduced.
- Adds deterministic compact result packaging with optional checkpoint inclusion and backfills a packaging command for D1-D.
- Retains only the current iteration documentation directory (`docs/v0.84`) in complete project packages, removes older `docs/v0.*` directories, and moves the remaining test fixture to `tests/fixtures/`.
- Updates project version to 0.84.0.

## 0.83.0

- Pauses new portfolio/candidate audit work and returns the implementation mainline to the charter priorities of effective environment use and inherited carrier capability.
- Adds opt-in inherited discrete resource-gradient sensing radii on morphology coordinate 7, with radius levels selected monotonically from genotype and identical CPU/device semantics.
- Keeps the historical radius-one observation path unchanged when disabled; larger radii bridge broader spatial structure while losing fine local variation.
- Adds separate radius-proportional maintenance, active-use, and newborn-development energy costs; no reward, role label, action, resource, or population protection is introduced.
- Adds `neutralize-resource-sensing-radius`, which fixes only effective observation radius at one while preserving genotype, inherited capacity, all registered costs, resource fields, and keyed randomness across checkpoints and clones.
- Adds a content-locked shared-checkpoint calibration runner and the active D1-D study runbook under `studies/d1d_inherited_resource_sensing_v1/`; the calibration has no pass/fail gate and authorizes no ecological or selection claim.
- Adds `se-multi --skip-post-run-audits` so capability-development runs can retain checkpoints and descriptive long-run output while explicitly pausing automatic selection/readiness audits.
- Updates project version to 0.83.0.

## 0.82.0

- Imports the supplied complete D3-T compact frozen result and records exact-protocol confirmation as terminal `confirmed-acute`: all eight manipulation contracts pass, all eight effects retain the prior direction, and the equal-seed median relative effect is about +2.827%, above the unchanged 2% threshold.
- Extends the immutable release decision baseline with the confirmation assessment and prevents earlier screen/replication promotions from keeping a later terminal candidate falsely open.
- Adds `se-study-result-import`, which safely reads directories or ZIP archives, rejects path traversal and links, verifies content manifests and protocol identity, prohibits existing-stage rewrites, reconstructs the chain in a temporary workspace, and commits frozen evidence plus `RUN_CHAIN.md` atomically.
- Adds deterministic self-describing `se-study-result-export` archives containing study identity, protocol files, frozen evidence, chain summary, and explicit decision-import versus checkpoint-replay capability boundaries.
- Continues to accept legacy frozen-only archives when the receiving project already contains matching content-addressed protocols; missing raw runtime is not reconstructed.
- Marks D3-T terminal as an acute mechanism result only and returns the portfolio to `scientific-revision-required`; another paired plan requires a distinct preregistered estimand and direct manipulation contract.
- Adds ordered result import/export command files without duplicating executable command blocks in README files.
- Sets project version to 0.82.0 without changing rewards, world mechanisms, costs, thresholds, horizons, checkpoints, seeds, or simulation state.

## 0.81.0

- Records the supplied D3-T disjoint-seed replication as promotion-positive: all eight manipulation contracts pass, all eight effects retain the screen direction, and the equal-seed median relative effect is about +2.546%, above the unchanged 2% threshold.
- Advances D3-T to exact-protocol confirmation without changing scale, horizon, checkpoint tick, response window, threshold, cost, or world mechanism.
- Introduces a canonical study workspace separating definitions and frozen evidence (`studies/`), runtime and checkpoints (`runs/`), derived reports (`analyses/`), and mutable overlays (`state/`).
- Moves candidate-specific specifications and D3-T source configs into their owning study while leaving reusable project presets under `configs/`.
- Restores D3-O as a candidate study and freezes D3-O through D3-S as explicit `legacy-decision-only` bundles; unavailable historical plans, assessments, results, and checkpoints are declared rather than reconstructed.
- Adds portable stage and chain locks that bind candidate signature, source-plan content, protocol fingerprint, assessment, decision, evidence hashes, and disjoint seeds across versions.
- Adds preflighted, idempotent `se-study-layout-migrate` and `se-study-runtime-migrate` commands for content-addressed separation or relocation of legacy runtime artifacts.
- Upgrades source and paired plans to v3 with workspace-relative runtime/analysis destinations while continuing to read v1/v2 evidence.
- Standardizes each study runbook as one numerically ordered command file per executable step; README files no longer duplicate mixed command blocks.
- Adds `.vscode/` to `.gitignore`, upgrades the protocol audit to v49, and sets project version to 0.81.0.
- Makes `se-study-verify` strictly read-only and excludes generated `*.egg-info`, bytecode, and build outputs from release freshness fingerprints without excluding source changes.
- Adds no reward, selection pressure, population rescue, sensor, action, or post-hoc threshold change.

## 0.80.0

- Records the supplied D3-T eight-seed screen as promotion-positive: all manipulation checks pass, all effects have the same sign, and neutralization increases cumulative conversion by a median of about 3.03%, above the preregistered 2% threshold.
- Keeps the result bounded to an acute mechanism effect and does not infer reward, benefit, niches or long-horizon selection.
- Upgrades source plans to `tiered-exploration-plan-v2` with a full replication-protocol fingerprint that normalizes only `run.seed`.
- Requires replication to preserve scale, population, horizon, cadence, environment and mechanism configuration while using disjoint seeds.
- Corrects `mvp_d3n_exploration_replication.json` to match the screen protocol and retains the former larger configuration as unregistered scale robustness.
- Rejects paired replication sources that were not protocol-locked to their prior screen.
- Adds source-plan provenance to new paired assessments and candidate-ledger entries.
- Upgrades the protocol audit to v48 and project version to 0.80.0.
- Changes no world mechanism, reward, threshold, response window, checkpoint tick or per-unit processing cost.

## 0.79.0

- Accepts the supplied reconciled portfolio audit as valid and advances from portfolio repair to a preregistered scientific revision.
- Adds D3-T as the aggregate `spatial-processing-support` revision-1 candidate, distinct from closed policy and functional-module families.
- Tests the direct conserved support-to-conversion interface with cumulative converted resource, a fixed 120-tick response window and the unchanged 2% practical-effect threshold.
- Adds a demand-weighted absolute support-deviation accumulator to periodic/final reporting and full checkpoint/clone state.
- Requires spatial-support candidate specifications to preregister positive requested conversion and direct non-neutral support exposure, rather than relying on an intervention flag alone.
- Preserves genotype, stores, resource fields, residue, per-unit processing cost, checkpoints and random streams under neutralization.
- Upgrades the protocol audit to v47 and project version to 0.79.0.
- Adds no reward, sensor, action, population protection, ecological role, threshold relaxation or long-horizon claim.

## 0.78.0

- Diagnoses the supplied `candidate-specs-awaiting-assessment` result as incomplete workspace decision history rather than new empirical evidence.
- Ships the canonical five-entry candidate decision history as both a repository protocol artifact and an installed package resource.
- Merges immutable baseline history with the append-only workspace ledger in candidate recording, portfolio audit and paired-plan validation.
- Rejects candidate identity, same-stage assessment and post-terminal history conflicts across baseline and workspace ledgers.
- Adds `se-exploration-ledger-hydrate` to materialize complete effective history without changing scientific decisions.
- Reconciles the supplied two-entry workspace to `scientific-revision-required`; D3-P and D3-Q remain terminal.
- Records that successful validation need not be described in detail in each delivery, while recommended next commands remain mandatory.
- Upgrades the protocol audit to v46 and project version to 0.78.0.
- Changes no world mechanism, reward, cost, inheritance rule, checkpoint, random stream, candidate threshold or source population.

## 0.77.0

- Records the supplied eight-seed D3-S aggregate functional-module screen as a terminal manipulation-confirmed practical-effect stop: seven effects increase harvest, but the equal-seed median increase is about 0.107%, below the preregistered 2% threshold.
- Closes `functional-modules` revision 1 through the aggregate family gate and does not authorize replication or another bounded child.
- Upgrades the candidate ledger to `paired-exploration-candidate-ledger-v5` while accepting legacy v1-v4 ledgers.
- Publishes deterministic family-revision status summaries and rejects family-closing declarations on non-aggregate candidates.
- Requires a named directly measurable interface, in addition to a higher revision and rationale, before reopening a closed mechanism family.
- Adds `paired-exploration-portfolio-audit-v1` and `se-exploration-portfolio-audit`; it reports candidate/ledger completeness without automatically selecting a new mechanism.
- Stores the recurring lightweight governance check in the repository and records that portfolio exhaustion does not authorize automatic replacement-candidate selection.
- Upgrades the protocol audit to v45 and project version to 0.77.0.
- Changes no world mechanism, reward, cost, inheritance rule, checkpoint, random stream or source population.

## 0.76.0

- Records the supplied eight-seed D3-R functional-regulatory screen as a terminal manipulation-confirmed practical-effect stop: physiology-output neutralization passes in every seed, but the median oxygen-uptake effect is about -0.011%, below the preregistered 2% threshold.
- Upgrades the candidate ledger to `paired-exploration-candidate-ledger-v4`.
- Requires one aggregate family gate after a manipulation-confirmed bounded-path negative before any additional bounded child in the same family revision.
- Regroups D3-R under `functional-modules` revision 1 without changing its inferential specification.
- Adds D3-S as the aggregate functional-module total-harvest gate with direct complete-ablation checks.
- Upgrades the protocol audit to v44 and project version to 0.76.0.
- Changes no world mechanism, reward, cost, inheritance rule, checkpoint, random stream or source population.

## 0.75.0

- Records the supplied eight-seed D3-Q knowledge-policy screen as a terminal manipulation-confirmed practical-effect stop: target engagement passes in every seed and seven effects reduce harvest, but the equal-seed median reduction remains below the preregistered 2% threshold.
- Upgrades the candidate ledger to `paired-exploration-candidate-ledger-v3` while accepting legacy v1/v2 ledgers.
- Adds mechanism-family revision metadata and permits an aggregate manipulation-confirmed terminal negative to close a family revision against silent child-candidate reopening.
- Requires a strictly higher family revision and an explicit scientific rationale before a closed family can be reopened.
- Adds self-contained functional regulatory-output diagnostics to periodic and final summaries without feeding them back into world state.
- Adds the bounded D3-R functional-regulatory oxygen-uptake candidate with direct output-neutralization checks and a 2% practical-effect threshold.
- Upgrades the protocol audit to v43 and project version to 0.75.0.

## 0.74.0

- Records the supplied eight-seed D3-P elastic-capacity screen as a terminal manipulation-confirmed promotion stop: all target checks pass, but effects split four positive/four negative and the median relative effect is below the preregistered threshold.
- Upgrades the deterministic candidate ledger to `paired-exploration-candidate-ledger-v2` while accepting and upgrading v1 ledgers.
- Separates target engagement from downstream promotion evidence and records an explicit evidence class for every candidate decision.
- Adds readable cumulative aliases for knowledge-policy changed and influenced actions.
- Adds the bounded D3-Q knowledge-policy acute-harvest candidate with action-level manipulation checks and a 2% practical-effect threshold.
- Uses the supplied project-root `.gitignore` without normalization or deduplication.
- Upgrades the protocol audit to v42 and project version to 0.74.0.

## 0.73.0

- Records the supplied eight-seed D3-O resource-affinity screen as a terminal promotion stop: all panels are eligible, but direction consistency and the preregistered practical effect both fail; the compact legacy bundle is not reinterpreted as a universal causal null.
- Adds `paired-exploration-candidate-ledger-v1` and `se-exploration-candidate-record`; terminal candidates cannot be silently reopened, relabeled or changed in place.
- Upgrades paired plans, results and assessments to v2 while accepting legacy v1 plans and assessments.
- Adds deterministic candidate signatures over intervention, primary metric, metric mode, direction, practical threshold, response horizon and operational manipulation checks.
- Makes paired result bundles self-contained with intervention records, branch scientific-validity records, scientific warnings and per-seed manipulation-check observations.
- Adds `paired-exploration-candidate-v1` and the bounded D3-P elastic-capacity acute-use candidate specification.
- Adds cumulative aliases for working-memory active dimensions, committed entities and knowledge-capacity rejections.
- Upgrades the protocol audit to v41 and project version to 0.73.0.

## 0.72.0

### Fixed-checkpoint paired exploration

- Re-audits the D3-N eight-seed free-run screen as a common startup transient rather than a candidate-effect test.
- Adds scale-normalized acute checkpoint support while keeping demographic-turnover requirements separate.
- Adds fixed-checkpoint paired plan, result, and assessment schemas.
- Adds matched baseline/intervention execution with checkpoint hash locking and equal seed weighting.
- Adds cumulative and endpoint primary metrics, direction consistency, practical-effect gates, and exact sign-flip reporting.
- Requires passing prior-stage assessments and disjoint seeds for replication and confirmation.
- Reserves large long runs for explicitly promoted confirmation.
- Upgrades the protocol audit to v40 and project version to 0.72.0.
- Changes no world mechanism, survival, reproduction, diversity, reward, or role semantics.

## 0.71.0

### Tiered exploration and sample adequacy

- Audits D3-M as strong within-run demographic evidence but insufficient confirmation-level independent replication.
- Adds `exploration-readiness-audit-v1` and automatic multi-seed readiness reports.
- Adds `tiered-exploration-plan-v1` with bounded smoke, screen and replication stages.
- Requires at least eight independent seeds for screen and replication and forbids seed reuse between stages.
- Reserves large long runs for explicitly authorized confirmation after a promoted disjoint-seed replication.
- Adds exact `se-multi --exploration-plan` validation of config hash, seeds, output, backend and horizon.
- Upgrades the multi-seed plan to v4 and long-run analysis to v18.
- Adds D3-N smoke, screen and replication presets without changing world mechanisms.
- Upgrades protocol audit to v39 and project version to 0.71.0.

## 0.70.0

### Bounded GPU allocator cache for growing long-run batches

- Diagnoses the supplied D3-L failure as device allocator-cache growth rather than persistent biological or knowledge state growth.
- Adds `bounded-cache-v1`, which releases only unused CuPy blocks after completed steps and never changes live arrays or backend semantics.
- Adds live, total, cached, peak, trim, released-byte and pinned-pool telemetry to metrics and summaries.
- Adds `gpu-memory-stability-audit-v1` and the `se-gpu-memory-audit` console entry.
- Adds a fixed D3-M scale-4 memory-stability configuration with the same world and evolutionary mechanisms as D3-L.
- Records the allocator policy in pre-run plans and protocol provenance.
- Upgrades protocol audit to v38 and project version to 0.70.0.
- Adds no population cap, rescue, diversity protection, sensor, reward, role or memory-pressure CPU fallback.

## 0.69.0

### Active-rebound classification and portable release documentation

- Reclassifies monotonic post-bottleneck growth as an active rebound rather than a settled population.
- Adds recent alive-slope and cross-window span-change requirements to source readiness.
- Adds Shannon-effective founder lineages, top-5/top-10 lineage shares and initial-lineage retention diagnostics.
- Reports founder-lineage concentration separately from current canonical, policy and strategy variation.
- Upgrades demographic selection validity to v3, the post-bottleneck regime to v2, multi-seed long-run analysis to v17, the multi-seed plan to v3 and protocol audit to v37.
- Adds the fixed 5,000-tick D3-L scale-4 regime-resolution configuration without changing world mechanisms.
- Adds no population rescue, diversity protection, outcome-based stopping, sensor, reward, role or ecological conclusion.

## 0.68.0

### Post-bottleneck source-readiness audit

- Adds living-descendant and generation-zero cohort metrics.
- Adds unique/effective successful-parent counts and parent-contribution concentration.
- Upgrades demographic selection validity to v2 with a post-bottleneck regime classifier.
- Upgrades multi-seed long-run analysis to v16 so demographic and turnover fields are retained.
- Writes `multi-seed-run-plan-v2` before the first seed and automatically emits selection-validity artifacts.
- Adds the 3,000-tick D3-K scale-4 settled-regime configuration.
- Keeps all thresholds observational: no population rescue, diversity protection or outcome-based seed replacement.
- Upgrades protocol audit to v36 and project version to 0.68.0.


## 0.67.0

### Demographic bottleneck and selection-validity boundary

- Adds canonical per-step and cumulative death-cause signature accounting for energy depletion, integrity depletion, maximum age and their overlaps.
- Checkpoints and experiment branches preserve the new death-cause totals; legacy checkpoints default to zero.
- Evolution windows now report initial population, alive fraction, cumulative births/deaths per initial entity, replacement fraction and death-cause composition.
- Adds `demographic-selection-validity-audit-v1` and `se-selection-validity-audit`.
- Separates demographic support from generation turnover and marks collapse-before-turnover runs as bottleneck dominated.
- Treats seed/run as the independent unit; windows remain repeated observations and failed runs are never replaced.
- Adds a fixed 1,200-tick, 100-tick-cadence scale-4 demographic audit preset and three-seed plan.
- Upgrades protocol audit to v35 and project version to 0.67.0.
- Changes no world mechanism, demographic pressure, population support, diversity protection, reward or ecological role.

## 0.66.0

### Authoritative reporting snapshots and pre-run plans

- Applies every file from `staged_files_20260729.zip` over the v0.65 baseline.
- Retains 100-tick scale-4/scale-8 checkpoints, optional dense knowledge audit logs, batched deterministic GPU latent-root hashes and their transfer telemetry.
- Audits the two supplied 3,000-tick scale-4 summaries: both report tick 3000/alive 7506, while residue and its roundoff fields reflect the prior host materialization (user-reported tick 2000 with 1,000-tick checkpoints and tick 2900 with 100-tick checkpoints).
- Adds `authoritative-reporting-snapshot-v1`; every periodic/final report materializes current hybrid device state before assembling the row.
- Adds `reporting_state_tick` and `reporting_state_source`, requiring the summary state tick to equal the reported tick.
- Decouples summary freshness from checkpoint cadence; checkpoint frequency remains a recovery/storage decision only.
- Writes `simulation-run-plan-v1` to `run_plan.json` before the first authoritative step for normal, resumed and experiment branch runs.
- Records fixed target, metrics/checkpoint schedules, exact ticks, resolved backend, config hash and non-adaptive schedule semantics.
- Upgrades protocol audit to v34 and project version to 0.66.0.
- Adds no sensor, reward, controller, population support, diversity protection, role label or world mechanism.

## 0.65.0

### Large-population device-resident preprocessing and deferred-sync correctness

- Advances the actual large-population hybrid GPU path instead of using late 100–300 entity windows as a performance gate.
- Computes fixed-budget resource affinity, fixed-budget danger evidence, the affinity/storage-conditioned policy resource view and oxygen gradients on persistent device state.
- Avoids materializing full information observations on ordinary production ticks; only detection summaries cross the host boundary unless parity/evaluation diagnostics are due.
- Adds explicit `gpu_device_preprocess_rows` and `gpu_device_resident_host_bytes_avoided` telemetry while retaining actual H2D/D2H byte counters.
- Extends stage parity with the device policy-preprocessing boundary and with oxygen, terrain and wear fields.
- Fixes deferred GPU field synchronization in long `run()` execution: local physiology, terrain cost, metrics and checkpoint physiology now read current device-owned fields instead of stale host mirrors.
- Adds density-preserving 8,000-entity and 32,000-entity GPU long-run presets with per-tick invariant validation disabled and semantic validation delegated to `make parity-gpu`.
- Makes dense routing-cost, working-memory and sparse-selection CSV publication independently configurable, and disables all dense per-entity knowledge audit streams in the two large-population presets while retaining aggregate counters, costs, transfer events and checkpoints.
- Records the target RTX 4070 scale-4 bottleneck probe: dense audit output accounted for about 674 MiB over 100 ticks; disabling the five dense streams reduced mean tick time from 0.737 s to 0.421 s while retaining transfer events and leaving the authoritative world mechanisms enabled.
- Changes both large-population base presets from sparse 750/1,000-tick checkpoint periods to a 100-tick period; a real scale-4 tick-100 run produced a readable 36 MiB `.sechk`, resumed exactly at tick 100 and advanced on the GPU to tick 101.
- Defers independent latent-root materialization until the end of the canonical outcome commit and batches exact SplitMix64 root, action, context and outcome-projection hashes on the GPU. CPU-ordered floating accumulation and int16 quantization remain unchanged, and `gpu_device_latent_root_rows` plus transfer bytes expose the work.
- Records 22/22 real-CUDA parity tests after the migration. A matched 20-tick cProfile fell from 22.9 s to 14.0 s, while the less intrusive 100-tick scale-4 window moved from 0.4211 to 0.4098 s/tick; the smaller end-to-end change is the operative throughput result.
- Upgrades protocol audit to v33 and project version to 0.65.0.
- Adds no sensor, reward, controller, population support, diversity protection, role label or world mechanism.
- Complete packages retain only `docs/v0.65` as a version-specific directory.

## 0.64.0

### Integrated target-GPU parity fixes and auditable execution provenance

- Applies the user-supplied GPU parity fixes over the v0.63 baseline without changing world mechanisms.
- Moves oxygen-gradient augmentation into the GPU prepared-observation boundary so policy decisions are produced from the same semantic input as the CPU path.
- Carries exact working-memory state features from GPU preparation into the later learning boundary.
- Excludes device mirror sequence numbers and backend diagnostic observation snapshots from checkpoint continuation semantics while retaining dedicated parity stages.
- Reports both reference and candidate entity IDs at the first entity-state divergence.
- Audits the supplied 1.5× rerun and confirms all 128 branches use `gpu-hybrid-accelerated`, with no fallback, strict-reference execution or CPU-authoritative world.
- Records that 31/32 panels are acute eligible, zero are evolutionarily eligible and the directional matched-response gate remains false.
- Adds `gpu-execution-audit-v1` and the `se-gpu-execution-audit` console entry for reusable backend-provenance and timing/transfer audits.
- Adds target-device parity report emission from `tests/test_parity.py` and `gpu-parity-certificate-v1`, which requires stage parity plus every registered semantic-family world report.
- Changes `make parity-gpu` to clear stale reports, run the required-device test suite and create the certificate only after all reports pass.
- Separates real GPU execution, semantic parity and speedup claims. The supplied low-population GPU windows are observationally slower than the earlier strict-reference CPU windows, so no performance gain is claimed.
- Upgrades protocol audit to v32 and project version to 0.64.0.
- Adds no sensor, reward, controller, population support, diversity protection, role label or world mechanism.
- Complete packages retain only `docs/v0.64` as a version-specific directory.

## 0.63.0

### GPU-first runtime execution and complete semantic parity boundary

- Audits the supplied D3-I replication artifacts and confirms that all 256 requested-GPU branch runs actually used `gpu-strict-reference` with CPU-authoritative execution and no acceleration.
- Changes the runtime and experiment default backend from `cpu` to `auto`.
- Changes the configuration default GPU semantics from `strict-reference` to `hybrid-accelerated`.
- Uses the real hybrid GPU runtime whenever CUDA/CuPy is available; otherwise records an explicit `cpu-fallback-no-gpu` execution backend and fallback reason.
- Retains `strict-reference` only as an explicit historical diagnostic mode rather than a production default or scientific-validation gate.
- Moves semantic validation to `tests/test_parity.py` and upgrades the parity report to `cpu-gpu-parity-v2`.
- Adds a recursive comparison of every checkpoint-authoritative semantic leaf, so newly checkpointed world state enters parity unless explicitly classified as backend cache state.
- Adds persistent device-mirror parity for entity, social, environment and information state.
- Adds a real-GPU semantic-family matrix covering baseline, knowledge/culture, mortality/adaptive groups, D3 spatial processing, subject/multi-environment and plugin semantics.
- Adds `make parity-gpu`, which sets a required-device contract so a target-GPU validation cannot pass by skipping CUDA tests.
- Keeps the low-level explicit GPU backend resolver strict, while high-level simulations follow the requested no-device CPU fallback contract.
- Fixes a clean-import cycle between `se.runtime` and `se.gpu_runtime` through lazy runtime exports.
- Upgrades protocol audit to v31 and project version to 0.63.0.
- Adds no sensor, reward, controller, population support, diversity protection, role label or world mechanism.
- Complete packages retain only `docs/v0.63` as a version-specific directory.

## 0.62.0

### Nested seed-level matched-response inference

- Audits the supplied 1.5× D3-H v2 result with 12 acute-eligible four-arm panels and zero evolutionarily eligible checkpoints.
- Reconstructs fixed 30-tick matched effects from cumulative response trajectories.
- Validates stored matched contrasts against branch summaries and excludes branches with invalid interval ledgers.
- Aggregates checkpoints equally within each seed and seeds equally within each scale.
- Reports checkpoint/window sign fractions, leave-one-checkpoint and leave-one-seed sensitivity, and exact seed sign-flip diagnostics.
- Uses exact sign-flip values descriptively rather than as a sole mechanism gate.
- Adds explicit replication requirements: at least eight independent seeds per scale and 75% positive seed means in each and both orientations.
- Finds the supplied original effect unstable around zero and the reversed effect negative in all three seed means; zero seeds are positive in both orientations.
- Upgrades `se-d3-response-scale-audit` to `d3-response-scale-audit-v2`.
- Fixes the audit Markdown table column mismatch present in v0.61.
- Upgrades protocol audit to v30 and project version to 0.62.0.
- Adds no sensor, reward, controller, population rescue, diversity protection, role label, or world mechanism.
- Complete packages retain only `docs/v0.62` as a version-specific directory.

## 0.61.0

### Matched-orientation controls and residue settlement accounting

- Audits the supplied base, 1.5×, and 2× D3-G panels without treating checkpoints or movement events as independent seeds.
- Confirms 0 acute-eligible base panels and 12 each at 1.5× and 2×, with no evolutionarily eligible checkpoint.
- Detects that v1 three-arm panels lack a reversed-orientation neutral control, so the reversed active effect is not identified.
- Adds `reversed-neutral-support` and upgrades the acute panel to four matched branches.
- Reports original and reversed active-minus-neutral contrasts under matching observation orientations.
- Adds `se-d3-response-scale-audit` for cross-scale seed-level auditing and legacy v1 detection.
- Records float32 residue-field diffusion/release settlement and sparse-deposit settlement separately from physical fluxes.
- Corrects checkpoint-relative recycling ledgers without modifying resource or residue state.
- Preserves pre-v0.61 checkpoint compatibility by backfilling absent numerical counters with zero.
- Upgrades protocol audit to v29 and project version to 0.61.0.
- Adds no sensor, reward, migration controller, population rescue, diversity protection, role label, or ecological claim.
- Complete packages retain only `docs/v0.61` as a version-specific directory.

## 0.60.0

### Preregistered acute response panels and sample-support accounting

- Reanalyzes the supplied D3-F 1500-tick panel in fixed 300-tick blocks.
- Shows that the first 300 ticks contribute 43.7%–53.7% of eligible entity-ticks and 52.8%–61.3% of resource movements.
- Records that every branch first falls below 100 alive between observed ticks 330 and 420; the mechanism audit remains valid but long-run population support does not.
- Adds `se-d3-response-adequacy` for fixed-block historical result auditing without treating movement events as independent replicates.
- Adds `se-d3-processing-response-panel`, which runs all predeclared source checkpoints through original, reversed and neutral acute branches.
- Retains unavailable and sampling-insufficient checkpoints instead of replacing or filtering them by outcomes.
- Reports exact alive and eligible entity-ticks, unique entities, effective lineage entity-ticks, largest-lineage contribution, births, deaths, age and generation depth.
- Separates acute-response eligibility from evolutionary-sampling eligibility.
- Adds checkpoint-relative external-resource and recycling ledgers for every acute branch.
- Adds density-preserving 1.5× and 2× linear map-scale configurations without population, lineage or diversity protection.
- Adds protocol audit v28, two console entries, tests, supplied-result audit, and a base checkpoint-300 pilot.
- Adds no sensor, reward, migration controller, ecological role, population rescue or causal ecological claim.
- Complete packages retain only `docs/v0.60` as a version-specific directory.

## 0.59.0

### Inventory-conditioned spatial-processing response audit

- Interprets the supplied three-seed D3-E panel as a retained costed substrate with negative active-minus-neutral conversion in every pair but mixed survival signs.
- Adds `reverse-spatial-processing-support`, a checkpointed 180-degree reversal of only the non-material support surface.
- Preserves resource fields, renewal, residue, genotype, inheritance, random state, processing cost, sensors and policy under the reversal.
- Adds `se-d3-processing-response`, which restores one tick-0 checkpoint into original-support, reversed-support and neutral-support branches.
- Adds a read-only inventory-conditioned observer for support exposure, destination-versus-stay gain, local-gradient alignment and store-support correlations.
- Publishes support orientation in run manifests, scientific-validity metadata and metric rows.
- Adds protocol audit v27, checkpoint compatibility, tests and a reduced two-seed 120-tick validation.
- Records the short validation as negative response evidence: no branch shows positive mean support gain or gradient alignment.
- Adds no support sensor, movement reward, migration controller, diversity protection, ecological role or causal ecological claim.
- Complete packages retain only `docs/v0.59` as a version-specific directory.

## 0.58.0

### Costed spatial collection-processing substrate

- Interprets the supplied D3-D v2 three-seed rerun as a closed external-resource and recycling substrate with final effective resource dimensions of about `2.86`–`2.98`.
- Adds opt-in `transport-metabolism-messenger-tissue-resource-v7` and `phase-shifted-channel-processing-support-v1`.
- Reuses unnamed persistent-renewal wave parameters with a quarter-cycle phase shift; adds no matter, entity feedback, resource role, or diversity protection.
- Applies support only to conversion of material already held in internal stores.
- Charges per-channel execution energy before body outcomes and scales all channel conversions proportionally when energy is insufficient.
- Records requested, supported, limited, accelerated, energy-rejected, exposure-weighted, and energy-cost diagnostics.
- Adds cost-preserving `neutralize-spatial-processing-support` without modifying genes, resource fields, inheritance, or random state.
- Adds `se-d3-spatial-processing`, which restores active and neutral branches from the same tick-0 full-world checkpoint and verifies the source state hash.
- Upgrades protocol audit to v26 and adds D3-E configuration, checkpoint persistence, reporting, tests, and documentation.
- Makes no migration, specialization, coexistence, trophic, or ecotype claim from finite-seed outcomes.
- Complete packages retain only `docs/v0.58` as a version-specific directory.

## 0.57.0

### Authoritative D3-D float32 inventory settlement

- Reassesses the supplied three-seed D3-D long run: source and sink are active, external recycling closes, and resource fields remain multidimensional, while the v1 open-resource ledger fails in every seed.
- Locates the discrepancy at the numerical measurement boundary: float32 field update and segmented harvest commit change global inventory by small signed amounts not represented in the v0.56 physical-flux ledger.
- Records field-update and harvest-commit settlement independently for CPU, simulated-device, checkpoint and GPU synchronization paths.
- Upgrades D3-D plan/results to v2 and reports unadjusted residual, both settlement terms, corrected residual and scale-aware relative errors.
- Upgrades protocol audit to v25 and states the authoritative ledger with numerical settlement separate from physical source, sink, release and harvest.
- Adds CPU/device parity, non-zero settlement, backward-compatible v1 result assessment and near-machine-precision corrected-ledger tests.
- Confirms on a same-seed 300-tick run that the maximum relative residual falls from about `7.5e-6` to about `2.7e-16` without changing the trajectory or physical fluxes.
- Does not add a new ecological mechanism; D3-E remains gated on a rerun of the supplied long-horizon panel under the v2 report schema.
- Adds no named resource role, diversity reward, population rescue, lineage protection, ecological role, or causal claim from observational correlation.
- Complete packages retain only `docs/v0.57` as a version-specific directory.

## 0.56.0

### Persistent resource opportunity and bytecode-safe editable verification

- Interprets the supplied D3-C run as a closed identity-preserving raw-material cycle in all three seeds.
- Identifies long-run resource-field convergence: about `1.11`–`1.19` effective dimensions and `0.88`–`0.92` mean absolute channel correlation.
- Adds opt-in `orthogonal-four-resource-renewal-v2` and `moving-target-source-sink-v2`.
- Reuses the existing unnamed channel wave vectors, amplitudes, periods and phases as a continuously moving external target rather than adding resource roles.
- Records abiotic renewal source and sink separately and closes an open external-resource ledger together with D3-C residue release and harvest.
- Adds `se-d3-resource-renewal`, D3-D config, protocol audit v24, CPU/simulated-device parity, checkpoint/GPU synchronization and tests.
- Reproduces the repeated `conda-sync` mismatch as a timestamp-based stale `.pyc` collision for same-length version edits with preserved second-level mtime.
- Clears project bytecode before editable installation and verification, and compares pyproject, static source AST, installed metadata, imported package value and editable root.
- Preserves v1 environment and resource-v6 recycling behavior exactly when persistent renewal is disabled.
- Adds no named resource role, population feedback, diversity reward, lineage protection or ecological claim.
- Complete packages retain only `docs/v0.56` as a version-specific directory.

## 0.55.0

### Scale-aware intake assessment and external raw-material recycling

- Reassesses the supplied D3-B run and shows that post-assimilation overflow is only about `6e-9`–`9e-9` of per-channel harvested mass.
- Replaces exact/absolute-zero interpretation with a scale-aware floating-point tolerance and adds `se-d3-conservative-intake-assess`.
- Adds opt-in `transport-metabolism-messenger-tissue-resource-v6`.
- Adds a four-channel identity-preserving spatial residual-material field.
- Deposits internal-store decay and death-carried raw stores locally without renaming resource channels.
- Enforces at least one tick of external residence, same-channel diffusion, capacity-limited same-channel release and a closed external residue ledger.
- Adds `se-d3-external-recycling`, D3-C config, protocol audit v23, checkpoint/GPU synchronization, tests and reporting.
- Adds a pre-install version-consistency check to prevent pyproject/package/Makefile drift during `conda-sync`.
- Preserves resource-v5 state and outputs exactly when D3-C is disabled.
- Adds no decomposer, scavenger, trophic role, ecological label, diversity reward or module topology change.
- Complete packages retain only `docs/v0.55` as a version-specific directory.

## 0.54.0

### Conservative pre-harvest intake

- Interprets the supplied D3-A run as persistent delayed buffering with a world-boundary artifact: post-harvest overflow equals roughly 59%–62% of successfully stored material.
- Adds opt-in `transport-metabolism-messenger-tissue-resource-v5`, whose inherited free store room caps raw environmental requests before commit.
- Converts assimilated room into raw request units through the existing inherited affinity multiplier.
- Leaves capacity-rejected raw resource in the external cell and makes policy resource utility respect channel-specific free room.
- Forbids post-assimilation overflow in v5 apart from floating-point tolerance and records unconstrained/admitted/rejected intake separately.
- Retains resource-v4 unchanged for exact v0.53 checkpoint and result replay.
- Adds `se-d3-conservative-intake`, D3-B config, protocol audit v22, tests and reporting.
- Splits harvest commit from the main simulation coordinator to retain the project architecture boundary.
- Adds no resource role, detritus, trophic actor, diversity reward, or module-topology change.
- Complete packages retain only `docs/v0.54` as a version-specific directory.

## 0.53.0

### Inherited resource buffering and delayed conversion

- Interprets the completed conservative D2-L v3 run as a closed physiology ledger in all three supplied 1500-tick seeds.
- Stops further physiology repair and identifies immediate harvest-to-body settlement as the next structural bottleneck.
- Adds opt-in `transport-metabolism-messenger-tissue-resource-v4` with four inherited raw-resource store capacities and four inherited conversion capacities.
- Adds `expression-gated-regulatory-resource-metabolism-v6` with normalized four-channel store occupancy in the operator input pool.
- Makes current harvest enter bounded stores; conversion begins only on later ticks and still uses the existing resource-effect matrix.
- Adds explicit overflow, decay, conversion, death-loss, final-store, and realized-body accounting with a closed raw-store ledger.
- Keeps equal base storage, conversion, and decay parameters across channels and adds no named metabolism, role, diversity reward, or trophic actor.
- Adds `se-d3-resource-metabolism`, D3-A configs, protocol audit v21, checkpoint persistence, reporting, tests, and GPU mirror synchronization after delayed conversion.
- Preserves v1-v5 and conservative-v3 authoritative behavior when D3-A is disabled.
- Complete packages retain only `docs/v0.53` as a version-specific directory.

## 0.52.0

### Conservative regulatory-physiology settlement

- Detects that the supplied v0.51 D2-L run contains negative messenger synthesis, precursor-use, and messenger-energy totals in every seed.
- Identifies the cause as a negative energy balance entering the proportional synthesis limiter and later zero-clamping erasing the debt.
- Adds `transport-metabolism-messenger-tissue-v3` with non-negative substrate limits, per-tick finite/non-negative flow-ledger validation, and energy-debt preservation until world starvation settlement.
- Retains `transport-metabolism-messenger-tissue-v2` unchanged for exact checkpoint and result replay.
- Promotes the canonical D2-L configs to v3 and adds explicit legacy-v2 replay configs.
- Upgrades D2-L plan/results to v2 and adds `se-d2-regulatory-physiology-assess`.
- Adds protocol audit v20 without adding named organs, hormones, roles, diversity rewards, modules, or world actors.
- Complete packages retain only `docs/v0.52` as a version-specific directory.

## 0.51.0

### Inherited regulatory physiology

- Reassesses the unrun v0.50 coarse-drive substrate and retains it only as an archived compatibility schema.
- Adds opt-in v5 functional operators that publish oxygen-uptake, mobilization, maintenance and sensory-attention regulatory requests rather than direct body abilities.
- Adds fifteen inherited transport, reserve, conversion, mechanical, information, fatigue, repair and messenger-path parameters.
- Adds independently evolvable mobilization and maintenance messenger synthesis, decay and receptor gains sharing one finite precursor pool.
- Defines zero regulatory output as basal physiology with no stimulated messenger synthesis.
- Adds explicit module-computation energy and oxygen costs, fatigue generation/clearance and conserved messenger/repair fluxes.
- Adds messenger-receptor blockade and bounded physiology-state clamps with checkpoint and clone persistence.
- Adds `se-d2-regulatory-physiology`, two v5 configs and protocol audit v19.
- Preserves v1-v4 authoritative paths when v5 is disabled.
- Complete packages retain only `docs/v0.51` as a version-specific directory.

## 0.50.0

### Physiological composition and abiotic demand fields

- Treats the completed D2-J run as sufficient evidence that the direct embodied ports are usable; no additional module-expression gate is introduced.
- Adds opt-in v4 modules that emit perfusion, contractile, sensory and repair drives instead of direct locomotion/signal/repair commands.
- Adds dynamic oxygenation, tissue condition and structural condition.
- Adds independent non-biological oxygen, terrain-resistance and mechanical-wear fields.
- Derives movement, sensor/signal performance, damage and repair from body state and local environment.
- Makes repair debit material, energy and oxygen before restoring tissue, structure and integrity.
- Adds `neutralize-functional-module-physiology-output` and `se-d2-physiology`.
- Preserves v1-v3 authoritative behavior when v4 is disabled.
- Complete packages retain only `docs/v0.50` as a version-specific directory.

## 0.49.0

### Compositional embodied output basis

- Interprets the completed three-seed D2-I run as evidence that feed-forward composition is used but compressed inside the four-harvest-port vocabulary.
- Adds opt-in `expression-gated-compositional-embodied-v3` and `harvest-locomotion-signal-repair-v1`.
- Adds inherited, mutable, explicitly costed locomotion-power, field-signal-power, and repair-drive routers to each fixed module.
- Adds conserved movement, signal, and material/energy repair semantics without action selection or preset ecological roles.
- Adds output-only `neutralize-functional-module-embodied-output`, checkpoint persistence, cumulative accounting, combined output-basis diagnostics, and `se-d2-embody`.
- Preserves v1/v2 authoritative behavior when v3 is disabled.
- Complete packages retain only `docs/v0.49` as a version-specific directory.

## 0.48.0

### Functional substrate reassessment and compositional modules

- Reassesses the supplied D4-A result as a repeated generic factorial interaction without exposure-aligned differentiation; the 300-tick confirmation is no longer eligible.
- Records that the v1 four-module architecture supported independent parameterized additive outputs only and could not represent inherited module dependencies, joint-only functions, weak-upstream/strong-downstream carriage or hierarchy among same-port modules.
- Adds opt-in `expression-gated-compositional-harvest-v2` with six active inherited lower-to-higher slot coupling genes and a fixed acyclic four-level hierarchy.
- Upstream signed signals multiplicatively modulate downstream contextual activation while every module retains direct harvest routing.
- Adds explicit maintenance and development costs for coupling structure.
- Adds `neutralize-functional-module-coupling-output`, preserving genes, mutation, direct output and coupling cost while removing only mediated output.
- Upgrades functional diagnostics to `functional-module-contribution-audit-v2` with coupling dimensions, mediated signal, modulation and per-level amplification/suppression.
- Adds `d2-compositional-capability-plan-v1`, `d2-compositional-capability-results-v1` and `se-d2-compose`.
- The paired D2-I experiment is descriptive generative-capability analysis, not a module-copy or ecological-niche gate.
- Preserves the v1 authoritative path and keeps module copy number, arbitrary routing and new world physics unchanged.
- Upgrades D4 assessment to v2 and protocol audit to v16.

### Packaging

- Complete packages retain only `docs/v0.48` as a version-specific directory.

## 0.47.0

### D2 stop decision and D4-A environment matching audit

- Records the supplied D2-H result: module 3 does not replicate across the two qualified redesigned-source peak checkpoints and no 300-tick module confirmation is generated.
- Closes the module-copy route while retaining the existing fixed modules as part of the background world.
- Adds a persistent resource-only `reverse-resource-geography` intervention; it rotates current resource fields and future seasonal regeneration while leaving hazard, mortality trace, resource identities and resource effects unchanged.
- Adds `d4-niche-reversal-plan-v1`, `d4-niche-reversal-results-v1` and `d4-niche-reversal-assessment-v1`.
- Adds `se-d4-niche-reversal` and `se-d4-niche-assess`.
- Implements a shared-checkpoint 2×2 resource-geography × affinity-expression factorial and a closed difference-in-differences decomposition.
- Retains all preregistered lineages from both qualified peak checkpoints and uses panel seeds, not lineages, as independent replicates.
- Adds pre-intervention affinity-specific exposure diagnostics without treating them as independent causal evidence.
- Generates a longer confirmation plan only after repeated practical interaction effects; stable ecological-niche claims remain blocked pending coexistence, removal and map-scale tests.
- Upgrades protocol audit to v15 and adds the fifteenth and sixteenth console entries.

### Packaging

- Complete packages retain only `docs/v0.47` as a version-specific directory.

## 0.46.0

### D2-H phase-specific source-population causal re-audit

- Clarifies that the charter's ten-seed floor applies to major conclusions, not every exploratory audit.
- Upgrades D2-G assessment to `d2-source-population-assessment-v2` with explicit evidence scope, Wilson intervals and separate exploratory/generalization gates.
- Reassesses the supplied result as peak 2/3 versus natural 0/3, trough 1/3 versus natural 0/3; only peak may continue.
- Adds `d2-source-population-causal-plan-v1`, `d2-source-population-causal-results-v1` and `d2-source-population-causal-assessment-v1`.
- Adds `se-d2-source-causal` and `se-d2-source-causal-assess`.
- Generates a 120-tick module-3 screen from the two qualified peak checkpoints and retains all six eligible lineages in each checkpoint.
- Reuses baseline/output-neutral/expression-neutral branches and preserves output/cost decomposition.
- Generates a 300-tick confirmation plan only after a repeated routed-output screen effect.
- Keeps general source-population claims and module copy number blocked.
- Upgrades protocol audit to v14 and adds the thirteenth and fourteenth console entries.

### Packaging

- Complete packages retain only `docs/v0.46` as a version-specific directory.

## 0.45.0

### D2-G source-population reconstitution

- Records the supplied D2-F result as a transient flow–energy–demography chain whose original 300-tick mean-energy endpoint is not reproduced at the final mediation offset.
- Adds `d2-source-population-plan-v1`, `d2-source-population-results-v1` and `d2-source-population-assessment-v1`.
- Adds `se-d2-source-population` and `se-d2-source-population-assess`.
- Builds peak/trough founder panels from the two largest pre-intervention lineages in each of three independent source runs; lineage-specific responses are never used for donor selection.
- Transfers genotype only from unique living donors without replacement and resets physiology, age, knowledge, social state and spatial placement in a fresh world.
- Pairs a natural-abundance control with an equal-lineage reconstitution using the same total founder count and fresh-world seed.
- Adds no ongoing diversity reward, protection, spatial reservation or lineage-aware reproduction rule.
- Requires unprotected burn-in qualification across at least two fresh seeds in both donor phases, while keeping module copy number blocked.
- Upgrades protocol audit to v13 and adds the eleventh and twelfth console entries.

### Packaging

- Complete packages retain only the current version-specific documentation directory (`docs/v0.45`).


## 0.44.0

### D2-F temporal mediation audit

- Records the supplied 120/300-tick decision: module 2 does not persist across horizons; module 3 retains positive `target_lineage.mean_energy`, while no positive ecological routed-output outcome is confirmed.
- Adds `d2-lineage-mediation-plan-v1`, `d2-lineage-mediation-results-v1` and `d2-lineage-mediation-assessment-v1`.
- Adds `se-d2-lineage-mediate` and `se-d2-lineage-mediate-assess`.
- Generates a module-level plan for module 3 that preserves all six checkpoints and all 24 preselected lineage pairs.
- Samples 30/60/120/180/240/300-tick trajectories within one branch execution and treats offsets as repeated observations rather than replicates.
- Adds a read-only `Simulation.run` tick observer whose default-disabled path preserves authoritative trajectories.
- Separates mean energy from total energy, source survivors, descendants, births, deaths by cause, fertility, reproduction readiness, harvested energy and shared-energy receipts.
- Keeps routed-output, retained-cost and total-expression effects separate and keeps all copy-number/routing expansion blocked.
- Upgrades protocol audit to v12 and adds the ninth and tenth console entries.

### Packaging

- Complete packages retain only the current version-specific documentation directory (`docs/v0.44`).

## 0.43.0

### D2-E lineage-pair qualification

- Adds `d2-lineage-paired-assessment-v1` and `se-d2-lineage-assess`.
- Separates routed-output, retained-cost and total-expression evidence under practical thresholds.
- Requires same-direction routed-output effects in at least two seeds and two non-dominant lineage identities before a 300-tick continuation.
- Generates `d2-lineage-paired-plan-v2` confirmation plans that select modules but preserve all preselected checkpoint-lineage pairs, preventing responsive-pair cherry-picking.
- Emits `d2-lineage-paired-results-v2` while accepting v1 plans/results for assessment and execution.
- Records the supplied 120-tick decision: modules 2 and 3 continue to 300 ticks, but no positive ecological output effect or copy-number readiness is established.
- Upgrades protocol audit to v11 and adds the eighth console entry.

### Packaging

- Complete packages retain only the current version-specific documentation directory (`docs/v0.43`); durable release history remains in this changelog.

## 0.42.0

### D2-D lineage-balanced paired audit

- Routes the supplied D2-C result to a multi-lineage paired design because immediate cross-lineage footprint is present while the dominant-lineage guard still fails.
- Adds experiment-only lineage-targeted neutralization of one fixed module's routed output, with an independent option to neutralize its expression-energy cost.
- Adds `d2-lineage-paired-plan-v1`, `d2-lineage-paired-results-v1` and `se-d2-lineage-pairs`.
- Uses pre-intervention lineage membership for selection, keeps natural abundance inside the world and applies equal weight only to offline paired contrasts.
- Persists targeted treatments across checkpoints and same-lineage descendants without editing genotype, lineage IDs, copy number or routing vocabulary.
- Upgrades D2 effect assessment to v2 and protocol audit to v10; duplication remains blocked.

### Validation and workflow

- Editable validation now checks seven console entries.
- Upgrading from v0.41 requires one `make conda-sync`; ordinary source edits remain editable.
- New-feature-disabled compatibility is validated against the uploaded v0.41 baseline.

## 0.41.0

### D2-C effect qualification

- Adds explicit numerical, practical, replication, immediate-footprint and cross-lineage evidence levels.
- Adds `d2-module-leave-one-out-results-v2` with pre-step conditional-HARVEST footprint and top-lineage summaries.
- Adds `se-d2-assess` for automatic 120-tick continuation decisions and combined 120/300-tick qualification.
- Accepts v0.40 result JSON and can refresh footprints from referenced checkpoints without rerunning branches.
- Adds a dominant-lineage guard and keeps module duplication/new ports blocked for the supplied audit.

### Workflow

- Conda editable validation now checks six console entries.
- Upgrading from v0.40 requires one `make conda-sync`; ordinary source edits still require no wheel install.

## 0.40.0

### D2-B module contribution audit

- Adds observation-only per-module gate, activation, isolated residual, silence, contribution-share, dominance and cancellation diagnostics while preserving the D2-A authoritative sum/rounding path.
- Adds per-module expression-neutralization interventions and checkpoint persistence.
- Adds `se-d2-audit` for shared-checkpoint baseline, all-neutral and four leave-one-module-out branches with non-additivity contrasts.
- Upgrades long-run analysis to v15 and protocol audit to v8.
- Blocks module duplication/new ports after the supplied 3000-tick runs show small residuals and strong lineage/strategy collapse.

### Conda editable workflow

- Makes `make conda-sync` / `make conda-check` the preferred local workflow.
- Verifies exact checkout, editable `direct_url.json`, metadata/version, all modules, five console scripts and source-tree-external smoke.
- Uses `--no-build-isolation` for restricted/offline conda environments; wheel/sdist validation remains optional release auditing.

### Validation

- Full tests and compatibility results are recorded under `docs/v0.40/`.

## 0.39.0

### Workflow and artifact execution

- Adds `se --seed` and exact comma-separated `--checkpoint-ticks` to single and multi-seed runs.
- Adds persistent `make release-env`; disposable `release-check` now explicitly states that it does not modify the caller PATH.
- Extends installed-artifact validation with single/multi-seed exact-checkpoint smoke tests.
- Adds `se-d1-factorial --plan` and corrects phase terminology to an observed population cycle.

### D2-A contextual functional modules

- Adds four fixed-layout inherited expression/input/bias/output modules.
- Modules publish only a zero-sum residual over existing harvest request ports; they do not choose actions, modify assimilation or add world physics.
- Adds expression maintenance/development costs, module neutralization, checkpoint persistence and topology/residual diagnostics.
- Long-run analysis upgrades to v14 and protocol audit to v7.

### Evidence boundary

- Records the supplied six-checkpoint D1 factorial result: affinity expression has consistent survival/resource/cultural effects despite lower immediate extraction efficiency; capacity and interaction effects remain path-dependent.
- D2-A enters as a bounded exploratory mechanism; structural module mutation remains blocked.


## 0.37.0

### D1-B phenotype-routed resource demand

- Added `affinity-sampled-exclusive-harvest-v1`: each HARVEST action spends the historical total request budget on one channel sampled from inherited resource affinity.
- Added a state-free keyed harvest-channel random stream shared by CPU and GPU planners.
- Left unselected channels at zero and did not reassign locally unavailable budget, creating an explicit extraction-efficiency cost.
- Corrected partial-harvest outcome classification for exclusive requests.
- Added D1-B smoke and 1500-tick long-run configs.
- Upgraded protocol audit to v5 and long-run analysis to v12.
- Added analyzer/runtime provenance, strict D1 field validation, capacity-use diagnostics, realized demand dimensions/correlations and extraction efficiency.

### Evidence boundary

- The uploaded v10 aggregate omitted D1 capacity fields and therefore cannot support capacity-selection conclusions.
- Its three seeds showed final resource dimensions of 1.265–1.309 with channel correlations of 0.812–0.834, triggering the D0 common-demand stop condition.
- A 300-tick same-seed smoke improved resource and demand dimensions but reduced extraction efficiency and population; no adaptive claim is made.

## 0.36.0

### D1-A inherited elastic capacities

- Added `inherited-elastic-capacities-v1` with four independent inherited effective capacities: working-memory dimensions, knowledge bytes, relationship slots and incoming knowledge-attention slots.
- Kept fixed physical array maxima and appended four capacity genes after all existing genome regions.
- Enforced per-entity masks in working memory, knowledge storage, social relations and transfer attention.
- Added per-tick structural maintenance and birth development energy costs while retaining existing use costs.
- Added capacity diagnostics, provenance, long-run trends/correlations, protocol audit v4 and long-run analysis v11.
- Added `neutralize-elastic-capacities`, which fixes midpoint expression without editing genotype and persists for future offspring and checkpoints.
- Added D1 smoke and 1500-tick multi-seed configurations.

### Validation

- Full suite: 167 passed.
- D1-disabled v0.35 comparison: 1268 common non-timing metric cells, selected logs and common authoritative state are unchanged.
- D1 paired tick-30→60 smoke verified immediate mechanism reach; no adaptive or ecological conclusion is claimed.

## v0.35.0

- 包导入根从 `subject_evolution` 改为 `se`。
- 移除 `domains` 与 `interfaces` 两层无信息目录；环境、GUI 和命令分别使用 `se.env`、`se.gui`、`se.cmd`。
- 高频文件使用 `cfg.py` 和 `runtime/sim.py`；其余易歧义领域名保留全称。
- console scripts 改为 `se`、`se-multi`、`se-gui`，不提供旧别名。
- 删除历史 checkpoint import bridge；旧 namespace checkpoint 采用重跑策略。
- 当前源码包不重复携带旧版本详细报告。


## 0.34.0

### Canonical imports

- 删除 35 个顶层 compatibility facade、通用 `_compat.py`、旧 `cli.py`、`multi_seed.py` 和 `gui_interface` package。
- 批量迁移 source、tests、scripts 和当前文档到 `runtime`、`domains`、`analysis`、`experiments`、`commands`、`interfaces` 规范路径。
- 只保留 `se.simulation` 作为历史 trusted-checkpoint pickle module bridge；不再支持通过旧模块 monkey-patch 规范实现。
- 将环境多样性原语移动到 `domains.environment.diversity`，消除 domain 对 analysis 的反向依赖。
- knowledge 子模块改为直接包内导入。

### Configs and scripts

- 69 个 JSON configs 批量加载和 schema 校验通过；配置为纯数据，不含需迁移的 Python module path，因此保持科学内容不变。
- 5 个 shell scripts 批量改用 `python -m se` 或 `python -m se.analysis.parity`。


## 0.33.0

### Entrypoints and compatibility facades

- 将规范单次运行和 multi-seed 命令迁入 `se.cmd`。
- `cli.py`、`multi_seed.py`、`simulation.py` 与 35 个历史模块进一步缩为薄 facade。
- 新增统一 `_compat.install_facade()`，保留旧 import、module execution、trusted checkpoint identity 和 monkey-patch 语义。
- 新增 `subject-evolution-multi-seed` console script；`subject-evolution` 直接指向规范 command implementation。

### Native GUI interface

- 将用户提供的 triple-buffer mmap bridge 整合到 `se.gui`。
- 保留 `se.gui_interface`、`eco_shm_bridge.py` 和 `run_simulation.py` 兼容路径。
- 新增原子 sidecar manifest、reference reader、稳定帧 double-check、attachment context manager、重复挂载防护和 checkpoint-aware GUI runner。
- 新增 `subject-evolution-gui` console script。
- GUI 明确为 Python-authoritative、one-way、observation-only 接口。

### Compatibility

- v0.32→v0.33 30-tick 非计时 metrics、核心日志、环境输出和完整权威状态零差异。
- v0.32 tick-15 checkpoint 可由 v0.33 精确续跑到 tick 30。
- GUI attached 与无 GUI 条件的权威状态和非计时输出一致。
- 全量测试 161 passed。

## 0.32.0

### Runtime and package refactor

- 将 5034 行 `simulation.py` 拆分为 `runtime/state.py`、`runtime/simulation.py`、`runtime/checkpointing.py`、`runtime/experiments.py` 和 `runtime/reporting.py`。
- 将 3118 行 `knowledge.py` 拆分为 types、storage、system、logging、diagnostics 以及 policy/latent/working-memory/routing 子模块。
- 将环境、演化、主体、知识、分析/审计和自然事件实验移动到分层 package。
- 历史顶层模块继续作为兼容 facade，保留旧导入、CLI、trusted checkpoint 和 monkey-patch 语义。
- 项目立项文档稳定命名为 `docs/PROJECT_CHARTER.md`。

### Performance baseline

- 缓存 CuPy 可用性检测，消除低层数组路径中重复 optional-import discovery。
- 共同 120-tick CPU 基准的三次 wall-time 中位数从 9.02 秒降至 7.10 秒。
- cProfile 总时间从 17.597 秒降至 11.794 秒；当前首要热点是 knowledge contribution 日志、CSV 写入、outcome 更新和 latent 路由。
- 明确迁移路线：Python reference/orchestration 保留；先优化日志与批处理，再以 CuPy custom kernels/C++ CUDA 迁移已证明热点；compute shader 只用于非权威预览。

### Compatibility

- 不改变世界规则、默认配置、随机键、提交顺序或日志字段。
- 新增 package architecture、facade identity、charter path 和 CuPy import cache 测试。
- v0.31→v0.32 默认世界、日志与 trusted checkpoint 兼容结果见 `docs/v0.32/`。

## 0.31.0

### D0 orthogonal environment

- 新增 `orthogonal-four-resource-niche-v1`，为四个既有资源通道配置独立空间主/次波、时间周期、相位、振幅和扩散率。
- 新增 D0 smoke 与 1500-tick long-run 配置；作用矩阵将资源连接到不同生命用途，但不预设生态角色。
- 环境场不读取实体、谱系、群组、策略或死亡反馈，不自动保护多样性。

### Audits and diagnostics

- 新增 `resource-environment-diversity-audit-v1`，报告空间/时间有效维度和通道相关矩阵。
- environment atlas 升级为 `multiscale-subject-environment-atlas-v2`，增加资源自身 effective dimensions 与 correlation。
- protocol audit 升级 v3；long-run analysis 升级 v10；structure–environment analysis 升级 v2。
- run manifest、metrics 和 evolution progress 只在新 schema 下发布资源动态 provenance。

### Validation and compatibility

- 外生 600-tick 审计空间有效维度均值 3.8670、最低 3.6497。
- 全量测试 150 passed。
- v0.30/v0.31 旧配置 20-tick 的 1974 个共同非计时 metrics 单元零差异，8 类知识日志 byte-identical。
- v0.30 trusted checkpoint 可由 v0.31 精确续跑；D0 未启用时新增字段和数学路径均保持惰性。

## 0.30.0

### Candidate-subject succession

- 新增 `stable-membership-subject-succession-v1`，在每次实际 group refresh 后按 stable entity ID 比较候选群组成员集合。
- 记录 formation、dissolution、split、merge、reactivation、same-token、exact-membership、member-weighted Jaccard 与 inheritance。
- 槽位复用不产生伪继承；succession edge 保持在诊断层，不写入世界主体图。
- 诊断 accounting state 支持 full checkpoint、trusted replay 与 branch clone。

### Multiscale subject–environment atlas

- 新增 `multiscale-subject-environment-atlas-v1`，使用四资源容量归一化均值、hazard 和 mortality trace 构造区域 signature。
- 支持任意多个 `normalized-fixed-count-grid-v1` scale；新主线配置使用 2×2、4×4、8×8。
- 新增 signature effective dimensions、区域距离、资源空间 CV、时间周转、实体区域有效数。
- 新增 lineage/social exposure association、covered fraction 与 region span；association 排除 singleton labels 和 social token 0。

### Offline synthesis and provenance

- 新增 `multi-seed-subject-environment-analysis-v1`，把 atlas evaluation 对齐到此前最近 group refresh，并报告跨 seed 方向。
- long-run analysis 升级为 `multi-seed-long-run-analysis-v9`。
- protocol audit 升级为 `structural-measurement-protocol-audit-v2`。
- run manifest、run metadata、resolved config 和科学解释文档发布 succession/atlas schema、scales 和 partition hashes。

### Compatibility and packaging

- 新诊断默认关闭，不改变旧配置的默认世界轨迹。
- 新增 6 个定向测试，覆盖 split/merge、stable-ID 槽位复用、多尺度异质性、association、checkpoint 和离线综合。
- `pyproject.toml` 继续显式依赖 `wheel`；发行包继续排除 `docs/archive`、缓存、Git 与构建临时目录。

## 0.29.0

### Completed event-timed matrix audit

- 审计用户提供的三批 v0.28 结果：18 个 anchors、108/108 eligible pairs、全部 stable-ID pairing 通过。
- transfer-off 对局部 active transferred roots 的负向方向在 crowding、mortality、scarcity 中重复；只解释为短期文化状态维持。
- group refresh 的 current-label cohesion 方向被 common-boundary 结果判定为评价边界主导；其余知识机制和人口结果按事件类型变化，不修改默认世界机制。

### Versioned group-label protocol

- 新增 `trusted-directed-fixed-round-min-label-v1`；配置显式发布 `group_label_schema` 和 `group_label_propagation_rounds`。
- 移除 planner 内硬编码 8 轮，仍以 8 作为旧配置兼容默认值。
- run manifest、metadata 和 scientific-validity provenance 发布 label schema、rounds、trust threshold、minimum members 与 adaptive refresh 参数。
- 新测试证明有限传播轮数会改变候选群组可达范围，协议不宣称精确无向连通分量。

### Versioned spatial-region protocol

- 新增共享 `SpatialRegionPartition` 和 `normalized-fixed-count-grid-v1`。
- local stress、event cohort、manifest 与 protocol audit 使用同一坐标映射。
- 发布 normalized topology、物理区域宽高、world-cell coverage、grid alignment 与 partition SHA-256。
- manifest 默认拒绝跨 run 混合不同 topology 或物理 region geometry；可显式 `--allow-mixed-region-partitions` 覆盖。

### Anchor selection v2

- natural-event manifest 升级为 v2，selection 升级为 `exposure-only-local-peak-selection-v2`。
- 显式记录 per-region quantile/local-peak/gap、within-region z-score ranking、distinct-region preference、candidate ranks、region bounds 与 partition hash。
- 保持旧 v1 manifest 可读；缺失几何字段标记为 legacy/inferred，不伪造 provenance。
- long-run analysis 升级为 `multi-seed-long-run-analysis-v8`。

### Protocol audit, compatibility and packaging

- 新增 `se.protocol_audit`，一份报告说明 group label、refresh、region partition 和 anchor selection。
- `pyproject.toml` build-system 显式依赖 `wheel`。
- 默认世界动力学不变；v0.28→v0.29 compatibility、trusted checkpoint resume 与完整测试报告见 `docs/v0.29/`。
- 发行包继续排除 `docs/archive`、缓存、Git 与构建临时目录。

## 0.28.0

### Intervention timing audit

- 审计用户提供的 v0.27 cohort 结果：72/72 pairs 的干预均早于名义 event tick，42 pairs 提前 30 ticks、30 pairs 提前 60 ticks。
- 48/72 pairs 在 event tick 的区域 alive 已与 baseline 不同；旧 cohort 没有 identity hashes，其余 pairs 也不能证明实体集合相同。
- 旧结果保留为 `checkpoint-immediate-v1` 估计量，不再解释为共同事件 cohort 的 post-event 效应。

### Event-timed execution

- 新增 `se.natural_event_timed_execution` 和 `natural-event-timed-execution-plan-v1`。
- 每个 source checkpoint/event tick 只重放一次 shared prefix，并保存 event checkpoint file/state SHA-256。
- baseline/interventions 从同一个 event checkpoint 开始，common boundary 与 cohort 在干预前捕获。
- 不同 event tick 不再因 source checkpoint 相同而错误共享已干预 trajectory。
- 新增 prefix/trajectory markers、hash preflight、断点续跑和 signed plan 模式。

### Cohort identity and synthesis

- event cohort 升级为 `event-region-endpoint-cohort-decomposition-v2`，新增 global/region stable-ID SHA-256。
- 每个 pair 输出 `shared-event-checkpoint-pairing-v1`，要求 alive count 与两个 identity hash 全部一致。
- result synthesis 升级为 v2，拒绝混合 checkpoint-immediate 与 event-timed 估计量。
- 自动生成 18/6/12 shared prefixes 与 72/24/48 post-event trajectories 的三份 event-timed plans。
- checkpoint-immediate execution 升级为 plan v4、marker v4、results v5，并显式写入 timing mode。

### Compatibility and packaging

- 默认世界动力学不变；v0.27→v0.28 CPU/reference 与 checkpoint 恢复兼容报告见 `docs/v0.28/`。
- 全量测试 `133 passed`；新增真实 CPU event-timed smoke pairing 验证。
- `pyproject.toml` 继续无显式 `wheel`；发行包继续排除 `docs/archive`。

## 0.27.0

### Stable-ID event cohort diagnostics

- 新增 `event-region-endpoint-cohort-decomposition-v1`，在每个自然事件 tick 冻结全局与目标区域 alive stable entity IDs。
- 终点区域人口精确拆分为 cohort retained、cohort survived outside、cohort absent、existing in-migrants 与 post-event-born-at-final。
- 每个 anchor/branch 验证人口恒等式，`endpoint_population_balance_residual` 必须为 0。
- cohort 状态仅存在于执行期诊断层，不进入 checkpoint 或世界提交；实体身份按 stable ID 而非可复用 slot 判定。

### Natural-event execution v3/v4

- execution plan 升级为 v3，默认同时启用 common-boundary 与 event-cohort audit；兼容读取 v1/v2。
- trajectory marker 升级为 v3，旧 marker 不会被静默复用为含 cohort 的轨迹。
- paired results 升级为 v4，aggregation 升级为 v3，人口 delta 增加 cohort component 与 balance audit。
- 共享 checkpoint 的多个 anchor 可共用最长世界轨迹，但各自 cohort 在自己的 event tick 冻结、在自己的 horizon 截断。

### Cross-result synthesis

- 新增 `se.natural_event_result_synthesis`，合并多个同 manifest 结果集并验证重复分支的核心世界结果。
- 优先采用 cohort/common-boundary 更完整的重复分支，重新执行 seed-first aggregation，并报告 72/108 pair coverage。
- 用户提供的四份结果确认 transfer-off 对 active transferred roots 的负向作用在 crowding、mortality、scarcity 三类事件中重复。
- common-boundary 结果表明 freeze-group-refresh 的 current-label cohesion 下降主要由评价边界改变产生。
- 自动生成 64、16、48 条轨迹的三份 signed cohort follow-up plans。

### Compatibility and packaging

- 默认世界动力学不变；v0.26→v0.27 CPU 20 tick 的 1573 个非计时 metrics 单元零差异，progress byte-identical。
- v0.26 tick-10 checkpoint 可由 v0.27 恢复到 tick 20，semantic state 与连续 v0.27 一致。
- `pyproject.toml` 继续使用无显式 `wheel` 的用户版本；发行包继续排除 `docs/archive`。

## 0.26.0

### Common-boundary paired diagnostics

- 新增 `checkpoint-frozen-stable-entity-boundary-v1`，在应用干预前冻结稳定实体 ID 与群组 token。
- 局部分享流同时按分支当前标签和 checkpoint-common 标签记账；槽位复用后的新实体不会继承旧群组。
- 新增 reference internal/cross/unbounded、reference cohesion 与 boundary-definition gap。
- common boundary 只存在于诊断层，不进入策略、关系、群组、知识、环境或生命周期提交。
- checkpoint 若未与 local diagnostic window 对齐，拒绝启用共同边界。

### Natural-event results and audit

- execution plan 升级为 v2，默认启用 common-boundary audit；兼容读取 v1。
- trajectory marker 升级为 v2，防止旧轨迹被误当作含共同边界的新轨迹。
- paired results 升级为 v3，增加累计 current/reference cohesion 与 outcome audit。
- 新增 `se.natural_event_result_audit`，支持审计 v0.25 results v2 和 v0.26 results v3。
- 审计器区分操作检验、文化机制近端指标、边界定义指标和下游区域状态，并生成共同边界复跑、剩余事件复制及剩余机制消融计划。

### Input result assessment

- crowding 结果完整覆盖 6 anchors、3 seeds、3 interventions、16 trajectories。
- transfer-off 后 active transferred roots 三 seed 均下降，seed-level 平均 `-84.33`；支持短期局部文化状态维持，不支持人口收益结论。
- freeze-group-refresh 的 current-label cohesion 三 seed 均下降 `-0.2103`，但标记为 measurement-entangled，需 8-trajectory common-boundary rerun。
- neutralize-resource-affinity 的 crowded-region alive 三 seed均增加 `+7.33`，列为跨事件复制优先，不解释为固定 cohort 生存效应。

### Validation

- `126 passed`。
- v0.25→v0.26 默认 CPU 20 tick：1570 个共同非计时 metrics 单元零差异。
- `evolution_progress.jsonl` 与 7 类知识日志 byte-identical。
- v0.25 tick-10 checkpoint 由 v0.26 恢复至 tick 20，内部 simulation state 与连续 v0.26 一致。

## 0.25.0

### Manifest execution

- 新增 `se.natural_event_execution`，从已签名 v0.24 manifest 构造独立执行计划。
- 支持跨机器 `OLD=NEW` 路径前缀映射，同时保留原始 manifest 不变。
- 执行前分别校验 checkpoint、progress 和 resolved config SHA-256。
- 相同 checkpoint hash 与 intervention 的多个锚点共享最长轨迹；用户 manifest 从 126 条 naive branches 降为 112 条 trajectories。
- 每条完成轨迹写入可审计 marker，支持安全断点续跑；不完整目录默认拒绝覆盖。
- paired results 升级为 v2，增加先 seed 内平均、再跨 seed 汇总的方向统计，避免 anchor 伪重复。

### Packaging and documentation

- `pyproject.toml` 采用用户提供的 project metadata、console script、dev dependency 和 pytest 配置。
- build-system 移除显式 `wheel`，当前环境仍可成功生成 wheel。
- 新发行压缩包不包含 `docs/archive`；根目录只保留稳定入口和运行脚本。
- v0.25 实现、manifest、执行计划与验证报告集中在 `docs/v0.25/`。

### Validation

- `123 passed`。
- v0.24→v0.25 默认 CPU 20 tick：1606 个共同非计时 metrics 单元零差异，`evolution_progress.jsonl` byte-identical。
- v0.25 从 v0.24 tick-10 `.sechk` 恢复到 tick 20，内部 simulation state 与连续 v0.25 逐字段一致。

## 0.24.0

### Scientific workflow

- 新增 `se.natural_event_matrix`，支持跨 seed 的 scarcity、crowding、mortality 自然事件锚点规划与可选执行。
- 新增 `exposure-only-local-peak-selection-v1`：锚点选择只读取暴露、区域 alive、tick 和 checkpoint 可用性；明确排除凝聚度、传播、文化根、谱系和动作结果字段。
- manifest 记录 progress、resolved config、checkpoint 和完整计划 SHA-256；可检测执行前静默修改。
- 可选 long-run analysis JSON 只保存为 rationale/audit，`used_for_anchor_selection=false`。
- 每个 anchor 逐项记录 intervention eligibility；当前旗舰配置会正确将 danger-evidence neutralization 标记为不可识别。

### Interventions

- 新增 `freeze-group-refresh`（aliases: `group-refresh-off`, `freeze-groups`）。
- 干预保持已有群组标签，不再执行周期或 adaptive refresh；死亡成员正常清除，新生体保持未分组。
- 新状态进入完整 checkpoint、恢复、内存 clone、metrics、evolution progress 和 intervention history。

### Documentation

- 重写根 `README.md`，移除 v0.4 实现状态叙述。
- 将旧 `IMPLEMENTATION_STATUS.md` 与后续状态文档整合为 `docs/PROJECT_STATUS.md`。
- 重写 `docs/SCIENTIFIC_ISSUES.md`，按当前知识层、局部文化、mortality trace、adaptive groups、环境插件和 GPU 边界更新。
- 根目录的历史报告和旧文档原样移入 `docs/archive/pre-v0.24/`。
- v0.24 的输入分析、实现说明、兼容报告和测试报告集中于 `docs/v0.24/`。

### Validation

- `120 passed`。
- v0.23→v0.24 默认路径 20 tick：341 个共同 metrics 字段中，排除 13 个计时字段后零差异；knowledge event log byte-identical。
- v0.24 成功恢复 v0.23 `.sechk`，共同非计时终点与连续 v0.24 一致。

## 0.23.0

- 增加 `additive-environment-field-process-v1` 的低耦合标量场插件边界。
- 将 moving Gaussian hazard 从核心逻辑降级为默认关闭的 synthetic observation/entertainment 兼容插件。
- 长期分析升级为 v7，记录环境过程 provenance。

## 0.22.0

- 增加 moving-hazard 兼容机制、遗传 direct/trace danger evidence mixture 与中和干预。
- 长期分析 v6 增加证据权重、mortality trace 和 group refresh audit。

## 0.21.0

- 增加 local decaying mortality trace 与 adaptive topology group refresh。
- 完成 checkpoint/replay 与 NumPy/simulated-device 验证。

## 0.20 及更早

详细历史材料保存在旧版本发行包中。当前发行包不再复制 `docs/archive`。
## 0.38.0

### D1-C request composition

- Separates requested HARVEST resources from realized extraction at the authoritative resolution/commit boundary.
- Evolution progress and metrics publish requested channel totals, shares and extraction efficiency.
- Long-run analysis upgrades to v13 and separates common volume scale from per-window channel composition.
- Legacy selective runs without explicit request fields are marked unavailable rather than reconstructed from realized output.

### D1 paired factorial experiment

- Adds shared-checkpoint baseline, affinity-neutral, capacity-neutral and combined-neutral branches.
- Reports affinity-expression, capacity-expression and interaction contrasts over fixed phase/horizon windows.
- Adds the `se-d1-factorial` console script and protocol audit v6.

### Distribution validation

- Adds disposable-venv release validation that builds an sdist, builds the wheel from the sdist, force-reinstalls over an optional prior wheel, excludes source/user paths, imports all installed modules, runs `pip check`, validates all CLI entry points and executes an external-config smoke.
- Adds `make test`, `make verify-dist` and `make release-check`.
