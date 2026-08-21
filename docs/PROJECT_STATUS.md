# SubjectEvolution 当前项目状态

版本：**0.200.0**

当前状态的机器入口是 `state/governance_manifest.json` 及 capability / experiment / hypothesis / decision / evidence 五个 registry；本页只保留当前能力边界、活动任务与下一合法动作。冻结数字与历史叙事只查 `docs/results/`，长期规则只查 manifest 指向的 `docs/alignment/` owner。

## 1. 当前活动任务

- active experiment：`SUBJECT-NN-R1`。
- machine status：`COMPLETE_COMPONENT_SUPPORTED`。
- global `next_experiment_ids=[]`；R2 尚需单独 source-first 准入，不能把后续完整方案一次预装。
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

## 2. R1 已关闭的能力切片

`SUBJECT-NN-R1` 已实现 default-off ordered cognition operation carrier 与匹配 scheduler：

- 每次 activation 最多产生一条 row-aligned operation；successive graph emission 的实际因果顺序由 checked `cognition_ordinal` 保存；
- carrier 没有 `requested`、priority、stop、Goal、value 或 completion 字段；不增加 `priority_token_ports`、adapter `argmax` 或 winner；
- Shared Recall 只在 consumer boundary 把 emitted operation 适配到既有 request ABI；首个 consumer 仍只有 Shared Recall；
- 每个 active entity 固定执行完整 `max_microsteps`，operation silence 不做 row-gating，也不表示 Goal 完成；
- trace 正常记录 `cognition_budget_exhausted` / world-boundary yield 与 `stopped_no_request=false`；新 schema 不复用 legacy `requested_rows_by_step` 解释；
- ordered/legacy config schema 隔离，legacy carry 只接受 legacy request emission；QE0/QC0/MS0/MR0/IT0 行为保持原路径；
- ordinal 原值在 `uint8` 物化前检查，拒绝整数回绕。

组件结论与逐步例子见 `docs/results/SUBJECT_NN_R1_ORDERED_COGNITION_OPERATION_COMPONENT.md`。

## 3. 仍然开放的真实神经能力缺口

R1 不会让 X/Y→A→B 自动成立。当前仍缺：

1. ordinary observation 已有 `partner_energy/partner_mask`，固定 SubjectVM ingress 尚未消费；
2. stable entity/relation identity 没有进入 bounded graph working set，generic target binding 不存在；
3. operation 还没有通用 route/address，只能在 Shared Recall consumer seam 使用；
4. policy feasibility mask 在 sample 前删除资源不足的 `REPRODUCE`，未满足 intent/residual 不回图；
5. candidate prediction 只含 feasibility 已允许的 canonical Action，不含 target/resource arguments；
6. Shared Recall 一次仍只返回一个 selected event，A transfer 与 A—B relation 不能作为多个结构引用共同保持；
7. 配置允许的 `node_state_width > 1` 执行仍只使用 coordinate 0；
8. production runtime 尚无完整 multi-operation trajectory → shallow mapping 的可验证学习闭环。

R1 关闭的是 B 类 owner gap 中的 carrier/order 子项；A exposure、其余 B owner、C value/relevance、D learning/selection 与 E identifiability 仍开放。

## 4. 下一合法动作

下一步是 `R2 bounded entity/relation working set 与 neutral ingress` 的 source-first review/准入，而不是继续 assessor audit：

- 先审查 ordinary `InformationObservation`、interaction/ThoughtEvent provenance、relationship state、stable entity/subject identity 与现有 target-binding owner 哪些可直接复用；
- 最小 seam 只保存 bounded objective reference/address/provenance，不命名 friend/enemy/valuable/correct target；
- current partner energy/mask 的进入必须是中立 transduction，不把 B 或“energy 有价值”写进图；
- 需要 entity permutation、relation permutation、missing/stale identity、owner remap 与 B availability reversal 控制；
- 只有现有 owner 不能解释具体断点时才新增 working-set route；R3 pre-mask candidate/residual、R4 multi-evidence、R5 compression 继续分别准入。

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
│   ├── [NEXT REVIEW] R2 bounded entity/relation working set
│   ├── [HOLD] PRED-OA0 objective assessor preregistration
│   └── [BLOCKED] TOPO-T0
├── [ENGINEERING] state-first governance / bounded FULL impact guard retained
└── [DOC-GOV] machine registry owns active/next；Markdown owner 不复制历史台账
```

## 7. 交付与验证边界

- shared runtime/config 变化形成工程版本 `0.200.0`，相对基线 `eddb90ac` 必须完成 bounded `FULL`，不能用 focused pytest 替代；
- 实质进度与本页、machine registries、alignment、active iteration source 与 R1 result 必须同 commit；
- R1 的 claim 只在 governance/docs/version/focused regression 与 bounded FULL 同时通过后成立；
- `.codegraph/` 是本地未跟踪索引，不进入提交。
