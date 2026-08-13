# SubjectEvolution 当前项目状态

版本：**0.193.0**

## 当前迭代身份

- 本轮文档整理以 durable authority `12b18282fa5f4a5a83487db404a063f1758a998e` 为基线；`[DOC-GOV]` 文档职责去重已完成，科学线仍暂停在 SG-11G4。
- 统一 Subject Graph 是当前被验证对象：observation / retained node state / Thought recall / ordinary feedback 进入同一 graph，graph 同时产生 Thought/Action，并由现有 policy eligibility + feedback plasticity 形成 lifetime learned deltas。
- 探针/select 只能 observer-side 或用于“select 已知后的 downstream component”；不得参与 autonomous attribution / value / learning 本身。
- `mean(expressed graph state)` modulation 暂保留为 fixed baseline；single-latest/single-coordinate Thought recall 仍是当前有界 bootstrap，不等同 multi-head。
- G0～G4 的完整数值、source count、SHA 和正式资格只在 `docs/results/THOUGHT_EVENT_RESULTS.md` 维护；本页只记录当前状态。

## 类型化任务进度树

```text
SubjectEvolution
├── [MAIN-EXP]
│   └── D1-Z 统一 Subject Graph VM
│       ├── [DONE] Stage 3C / SG-03 / SG-04 等既有主线机制与冻结证据（详见 results）
│       └── [ACTIVE-BOUNDARY] SG-11 unified capability route
│           ├── [DONE-QUALIFIED] G0 post-value graph-native delayed learning prerequisite
│           ├── [DONE-QUALIFIED] G1 heritable bidirectional value-interpretation locus
│           ├── [DONE-QUALIFIED] G2 controlled value→lifecycle selection bridge
│           ├── [DONE-QUALIFIED] G3 de-novo static value selection
│           └── [DONE-BOUNDARY] G4 static Action recoding qualified；mapping reversal not qualified
├── [BRANCH-EXP]
│   └── [FROZEN/HISTORY] T2～T29 等既有分支实验；完整结论只查 results ledger
├── [PARAM-EXP]
│   └── [FROZEN/HISTORY] 已冻结的成本/剂量/边界参数；不从本页复制数值
├── [EVOLVE-ENV]
│   ├── [DONE-SUBSTRATE] ENV-A～F multi-axis objects / process / observation / niche substrate
│   └── [PARKED] 更完整环境多元性资格；等待主体能力与 opportunity network 阶段门
├── [EVOLVE-SUBJECT]
│   ├── [DONE-SUBSTRATE] SUBJ-OI1 / OM1 / OA1 ordinary interaction/action owners
│   ├── [DONE] ThoughtEvent T1～T13、communication substrate、feedback ingress/plasticity 基础能力
│   ├── [BLOCKED] multi-history / multi-head recall 与更一般 temporal memory
│   └── [NEXT] 从 G4 reversal negative 重新审查 graph-native temporal policy-eligibility 几何；禁止 terminal/latest selector、decay/episode/threshold rescue
├── [ENGINEERING]
│   ├── [DONE] test tier：FULL=core；research/hardware 分离
│   ├── [DONE] shared-runtime impact guard：不能用 scoped/integration 代替 FULL
│   └── [DONE] bounded FULL + resume；具体 batch/deadline 合同只见 docs/TESTING.md
└── [DOC-GOV]
    └── [DONE] 文档职责去重：一个事实一个 owner；AGENTS 退回入口；历史阶段文档迁入 history；结果/流程/测试各回唯一 owner
```

## 当前科学边界

### SG-11G4 之后

G4 已经排除“G3 只会强化 HARVEST”的最简单 shortcut：同一 positive resource-delta value 可在两套互不相交 Action recoding 上形成 static learning；但 mapping reversal 未资格。当前下一问题不是追加 G4 参数，而是判断现有 policy eligibility 在高置信旧策略下是否具有足够的可撤销 credit geometry。

下一实现不得预先假定 terminal Action、latest ThoughtEvent、正确 causal locus 或 response window。若提出新 eligibility 表达，必须是 Subject Graph/ordinary Action owner 的通用机制，并用 observer-only probe 验证，不得把 probe 输出写回主体。

### 当前不继续的路线

- R14～R16 distributed candidate/current-field 不再作为 autonomous attribution 主线；可保留为历史诊断或“已知 attribution 后”的 component fixture。
- F1-v16/v17 selection/context reversal negative 保持冻结，不再通过 seed/density/horizon/credit/time-basis rescue。
- G4 reversal 不通过延长 episode、调 decay、提高学习率或 terminal-only reset/select 救援。

## 当前工程边界

shared runtime / checkpoint / config / Subject VM activation/storage/feedback-plasticity/policy eligibility 发生变化时，最终验证必须使用 `se-validate --profile full --baseline-ref <BASELINE>`。FULL 由 `docs/TESTING.md` 定义为 bounded core resume；focused pytest 只用于快速定位。

本地日常源码同步只使用 `se-workspace patch replay`；操作命令只在 `docs/WORKFLOW_PROFILES.md` 维护。

## 文档与证据索引

| 需求 | 权威位置 |
|---|---|
| 项目使命 | `docs/PROJECT_CHARTER.md` |
| 科学/推断/探针治理 + 文档 ownership | `docs/PROJECT_GOVERNANCE.md` |
| 当前系统架构 | `docs/ARCHITECTURE.md` |
| 当前 Subject Graph VM 机制 | `docs/PARTITIONED_SUBJECT_GRAPH_VM.md` |
| ThoughtEvent / 思维链 / 语言研究合同 | `docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md` |
| 当前 unresolved scientific issues | `docs/SCIENTIFIC_ISSUES.md` |
| 冻结结果 | `docs/results/` |
| 分支/验证/promotion/replay 操作 | `docs/WORKFLOW_PROFILES.md` |
| test tier / bounded FULL | `docs/TESTING.md` |
| 当前迭代设计记录 | `docs/迭代/` |
