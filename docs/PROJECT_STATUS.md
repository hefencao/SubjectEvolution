# SubjectEvolution 当前项目状态

版本：**0.214.0**

当前状态的机器入口是 `state/governance_manifest.json` 及 capability / experiment / hypothesis / decision / evidence 五个 registry；本页只保留当前能力边界、活动任务与下一合法动作。冻结数字与历史叙事只查 `docs/results/`，长期规则只查 manifest 指向的 `docs/alignment/` owner。

## 1. 当前活动任务

- active experiment：`SUBJECT-NN-R3`。
- machine status：`COMPLETE_COMPONENT_SUPPORTED`。
- global `next_experiment_ids=[]`；R3 组件（candidate ABI + pre-mask residual 回流）已实现并通过 bounded FULL；graph 自发 candidate emission、Goal 持久性与 R4/R5 维持各自准入门槛。
- Git work type：`[EVOLVE-SUBJECT]`。
- `PRED-OA0` 保持 `HOLD_USER_REPRIORITIZED`：pre-freeze diagnostic 保留，canonical target 未冻结，fresh `74501..74508` 继续禁止。

R0 已冻结的生产验收锚点不变：

```text
persistent reproduction Goal(X,Y)
-> X.energy feasibility residual（Goal 不删除）
-> recall/address A 与 A—B evidence
-> parameterized candidate(target=A) predicted insufficient
-> recall/address candidate(target=B) predicted viable
-> ordinary Action/world feedback
-> repeated learning compresses deep chain into a shallower mapping
```

这些名称是 observer 可读描述；Subject Graph 不接收 correct A/B、Goal/satisfied、correct query/Action 或 fixed energy value。

## 2. R1 / R2 已关闭的能力切片

`SUBJECT-NN-R1` 已实现 default-off ordered cognition operation carrier 与匹配 scheduler：

- 每次 activation 最多产生一条 row-aligned operation；successive graph emission 的实际因果顺序由 checked `cognition_ordinal` 保存；
- carrier 没有 `requested`、priority、stop、Goal、value 或 completion 字段；不增加 `priority_token_ports`、adapter `argmax` 或 winner；
- Shared Recall 只在 consumer boundary 把 emitted operation 适配到既有 request ABI；首个 consumer 仍只有 Shared Recall；
- 每个 active entity 固定执行完整 `max_microsteps`，operation silence 不做 row-gating，也不表示 Goal 完成；
- trace 正常记录 `cognition_budget_exhausted` / world-boundary yield 与 `stopped_no_request=false`；新 schema 不复用 legacy `requested_rows_by_step` 解释；
- ordered/legacy config schema 隔离，legacy carry 只接受 legacy request emission；QE0/QC0/MS0/MR0/IT0 行为保持原路径；
- ordinal 原值在 `uint8` 物化前检查，拒绝整数回绕。

组件结论与逐步例子见 `docs/results/SUBJECT_NN_R1_ORDERED_COGNITION_OPERATION_COMPONENT.md`。

`SUBJECT-NN-R2` 进一步实现 default-off bounded entity/relation working set 与 neutral ingress：

- current partner stable identity 与 energy 按最终 perception mask 在 CPU/GPU 一致产生；masked slot 的 identity/fact 同时归零；
- slot 0 固定 self；其它 slot 可保存 current observation 或 provenance-resolved identity-only reference，二者通过 `observed-current` / `objective-fact-present` 明确区分；
- stable entity/subject/event identity 只在 uint64 sidecar/lifecycle/provenance 中存在，graph float input 只有 mask、normalized energy、staleness 与 relation endpoint one-hot；
- explicit ordinary provenance 可写 A—B relation，即使 B 不是 current partner；identity-only B 不伪造 B.energy；
- graph operation 只在 exactly-one positive structural port 时解析 entity/relation，多激活 fail closed，不做 adapter ranking/`argmax`；
- initial activation 与同 world tick 的所有 ordered microstep 复用同一个 immutable view，先后仍只由 graph emission / `cognition_ordinal` 给出；
- bounded capacity/retention/eviction、death/remap、birth/compaction、checkpoint/restore/clone 与 dynamic input width 已接入；legacy 16D input 与 ThoughtEvent address key 保持不变。

组件结论与 A—B identity-only 示例见 `docs/results/SUBJECT_NN_R2_ENTITY_RELATION_WORKING_SET_COMPONENT.md`。

## 3. 仍然开放的真实神经能力缺口

R1/R2 不会让 X/Y→A→B 自动成立。当前仍缺：

1. selected ThoughtEvent/relation evidence 尚未自动写入 working set；当前 production route 只有 explicit provenance API，R2 view 在本 world tick 内 immutable；
2. operation 还没有通用 consumer route，只能在 Shared Recall seam 使用；entity reference 尚未成为 ordinary Action target binding；
3. policy feasibility mask 在 sample 前删除资源不足的 `REPRODUCE`，未满足 intent/residual 不回图；
4. candidate prediction 只含 feasibility 已允许的 canonical Action，不含 target/resource arguments；
5. Shared Recall 一次仍只返回一个 selected event，缺 bounded multi-evidence/visited-set update；
6. persistent Goal、candidate residual 与 entity/relation evidence 尚无通用 multi-item 并存合同；
7. 配置允许的 `node_state_width > 1` 执行仍只使用 coordinate 0；
8. production runtime 尚无完整 multi-operation trajectory → shallow mapping 的可验证学习闭环。

R1 关闭 carrier/order 子项，R2 关闭 current partner fact 与 bounded neutral entity/relation reference 子项；其余 A exposure、B candidate/residual owner、C value/relevance、D learning/selection 与完整链 E identifiability 仍开放。

### 3.1 X/Y→A→B 当前可执行位置

以 R0 验收锚点为坐标，逐段给出今天真正可执行的位置（防止从组件数量误推系统能力）：

| 链路步骤 | 当前位置 | 关闭切片 |
|---|---|---|
| persistent Goal 与 `X.energy insufficient` residual 并存 | **断裂**：feasibility mask 在 sample 前删除不可行 intent，residual 不回图 | R3 |
| recall/address A 与 A—B evidence 进入 working set | **部分**：R2 显式 provenance seam 可保留 identity/relation；selected ThoughtEvent 尚不自动 ingest，Shared Recall 仍单事件 | R4 |
| `candidate(target=A)` prediction → insufficient residual | **断裂**：candidate 无 `Action+target+arguments` consumer，prediction 只覆盖 feasibility 已允许的 canonical Action | R3 |
| 排除 A 后 address B、viable candidate 进 policy | **断裂**：依赖前一步 residual 回流与多证据召回 | R3/R4 |
| ordinary world feedback 更新 prediction/relation/credit | **已通（bounded）**：PRED-OW0/OE0 一步结算与 Action-conditioned binding、PRED-PC0 过程信用 transport 已支持 | — |
| 重复训练后深链压缩为浅映射 | **未开始** | R5 |

整体判读：链路尚未越过 ordinal 0。R1/R2 保证的是"若图形成 operation 与结构引用，可按 causal order 跨 activation 保持并被消费"，而形成 residual 与 parameterized candidate 的 owner 全部在 R3 之后。

## 4. 下一合法动作

R3 组件已交付（v0.204.0，`DEC-SUBJECT-NN-R3-CANDIDATE-RESIDUAL-COMPONENT`）。当前开放问题按序：

1. **E2 已准入**（`DEC-SUBJECT-NN-E2-CANDIDATE-ROUTE-ADMISSION`，v0.206 contract）：实现 default-off token→candidate 生产 route——三组结构端口（8×action / argument 枚举 / 复用 R2 entity refs）、exactly-one-or-zero 解析、fail-closed 计数、只读 `last_emitted_action_candidates`；disabled 时 R1/R2/R3 trace 逐字节不变；
2. **E3 已准入**（`DEC-SUBJECT-NN-E3-CREDIT-CARRIER-ADMISSION`）：实现 emission 键控 `(tick, ordinal, row)` 资格快照捕获，复用 PC0 exact-binding 回写；学习策略不在本切片；
3. **emission-learning 学习切片**：载体已就位，何时/如何给分的学习策略需新准入提案；
4. **R4 multi-evidence recall / visited set** 与 automatic recall→working-set ingestion：entity/relation 身份接入 ThoughtEvent 寻址一并设计；
5. **R5 已准入**（`DEC-SUBJECT-NN-R5-TRAJECTORY-COMPRESSION-ADMISSION`）：stage-a 轨迹记录先行（深链可执行为前置），stage-b 压缩资格按预注册 cut 组与干预性 depth observer 执行；

5. `SUBSTRATE-01` 已关闭：`node_state_width>1` 属冻结遗留声明容量（stage1/stage3c5 身份），非可遗传变异；多坐标执行留待独立准入切片（GOVERNANCE §4.5 legacy-pin 规则）。

## 5. 当前可复用能力与冻结边界

- PRED-CTX0 / RBW0 / LRQ0 / PFE0 / FEI0 / QE0 / QC0 / MS0 / MR0 / IT0：Shared ThoughtEvent addressing/read/query/evidence/request/microstep/persistence 的 bounded substrate保留；不自动构成 entity solver。
- PRED-PC0：exact cognition-identity process-credit transport 已 supported；真实 trajectory/assessor validity 仍未自动成立。
- PRED-GOAL-PC1：bounded Goal-like re-entry × process-credit composition 已 supported；不支持 Goal 与真实 infeasible candidate residual 的生产闭环。
- P1 / PRED-G0 / BIND-G0 / PRED-ERR-I0：neutral prediction、fixed-topology generalization、sampled-Action binding 与 settled-error consumption 已 bounded-supported；parameterized pre-mask candidate 仍缺失。
- SG-11G4：static recoding qualification 与 reversal boundary 保留；不得把 oracle/correct-Action exposure 当成 A/B entity selection 或当前 cognition owner。
- `12b18282` 引入的 bounded-FULL impact guard 继续管理 shared runtime/config/checkpoint 影响；focused pytest 不能替代 impact-required FULL。
- `TOPO-T0` 继续 hard-blocked；Objective-Fact 是事实，不是 designer reward。

## 6. 类型化任务进度树

```text
SubjectEvolution
├── [MAIN-EXP] SG-57 / PRED-GOAL-PC1 已冻结 bounded 结论
├── [BRANCH-EXP] 历史竞争分支保留为 HOLD/ARCHIVE evidence
├── [PARAM-EXP] 冻结参数证据；不得用扫描救既有 negative
├── [EVOLVE-ENV] multi-axis substrate retained；当前不以扩环境替代主体门
├── [EVOLVE-SUBJECT]
│   ├── [DONE] SUBJECT-NN-R0 entity-local cognition architecture boundary
│   ├── [DONE] SUBJECT-NN-R1 ordered operation carrier / fixed-budget scheduler
│   ├── [DONE] SUBJECT-NN-R2 bounded entity/relation working set / neutral ingress
│   ├── [DONE] SUBJECT-NN-E1 read-only emission observer (v0.206.0, 4/4 supported)
│   ├── [ADMITTED] SUBJECT-NN-E2 candidate production route
│   │   └── [DONE] v0.207.0 组件实现：三组结构端口 exactly-one 解析 + fail-closed 计数 + 只读 last_emitted_action_candidates（bounded FULL 通过）
│   ├── [ADMITTED] SUBJECT-NN-E3 emission-local credit carrier
│   │   └── [DONE] v0.208.0 组件实现：emission 键控快照捕获 + apply_emission_credit exact-binding（bounded FULL 通过）
│   ├── [ADMITTED] SUBJECT-NN-E4 settlement→emission credit binding
│   │   └── [DONE] v0.209.0 组件实现：join key 绑定 + 二元符号一致性证据 + 三重 cut（bounded FULL 通过）
│   ├── [ADMITTED] SUBJECT-NN-E5 carrier→delayed-feedback consumption gate
│   │   └── [DONE] v0.210.0 组件实现：plasticity owner 支持集掩码 + 一次性 staging（bounded FULL 通过）；E 线机制底座完成
│   ├── [ADMITTED] R3 pre-mask candidate / feasibility residual
│   │   └── [DONE] v0.204.0 组件实现：candidate ABI + evaluate_action_candidates + gated residual ingress + 6 项 mechanism tests（bounded FULL 55/55 通过）
│   ├── [ADMITTED] SUBJECT-NN-R4 multi-evidence recall + entity addressing
│   │   └── [SUBSLICE 1 DONE] v0.211.0 visited set / arena 实体标签 / 有序多证据选择；子切片 1/2/3 已交付（v0.211–v0.213）；R4 组件面完成 ✅
│   ├── [ADMITTED] SUBJECT-NN-R5 trajectory credit / 深链压缩
│   │   └── [STAGE A DONE] v0.214.0 轨迹记录组件（carrier 键/指纹/端口/残差补录；bounded FULL 通过）；stage-b 压缩资格待深链端到端验证
│   ├── [HOLD] PRED-OA0 objective assessor preregistration
│   └── [BLOCKED] TOPO-T0
├── [ENGINEERING] state-first governance / bounded FULL impact guard retained
│   ├── [DONE] t1 integrity checksum 与 project_version 解耦并刷新 pin（v0.202.0；canonical 载荷剔除版本字段，pin 不再随升版失效）
│   ├── [DONE] cognition 观测性守卫（v0.203.0）：working-set 歧义遥测聚合、microstep 每 tick 激活成本汇总、`scripts/check_cognition_budget.py` ingress/token 静态预算报告
│   ├── [DONE] v0.205.0 working-set 热路径向量化：normalized()/neural_input_values 视图内 memoization、bind_operation_references 2D 化、refresh slot 扫描掩码化（插入循环语义逐字节不变）
│   └── [DONE] SUBSTRATE-01 关闭：node_state_width>1 为冻结遗留声明容量（非可遗传变异），GOVERNANCE §4.5 增补 legacy-pin 规则；多坐标执行留待独立准入切片
└── [DOC-GOV] machine registry owns active/next；Markdown owner 不复制历史台账
    └── [DONE] 入口文档稳定化与治理清单入册：README 去版本化并改为使命/成果索引，PROJECT_GOVERNANCE 新增声明容量、legacy 退役判据、冻结校验和易变元数据与入口稳定规则，SCIENTIFIC_ISSUES 登记 TOPO-T0 解锁判据与 SUBSTRATE-01 并补 ENV-01/SG-10，ThoughtEvent 合同同步 recall 底座表述
```

## 7. 交付与验证边界

- shared runtime/config 变化形成工程版本 `0.201.0`，相对基线 `9460b58b` 必须完成 bounded `FULL`，不能用 focused pytest 替代；
- 实质进度与本页、machine registries、alignment、active iteration source 与 R1 result 必须同 commit；
- R2 的 claim 只在 governance/docs/version/focused regression 与 bounded FULL 同时通过后成立；
- `.codegraph/` 是本地未跟踪索引，不进入提交。
