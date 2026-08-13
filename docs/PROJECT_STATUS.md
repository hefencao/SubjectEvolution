# SubjectEvolution 当前项目状态

版本：**0.193.0**

## 当前迭代身份

- 当前科学 authority 从 `3ebe4aed1dcbf517da9f6ee0e94cd5a0c00c4f1b` 继续；工程验证链继续包含 `12b18282` bounded-FULL impact guard；`[DOC-GOV]` 文档职责边界保持冻结。SG-11G6 已完成冻结 G4 reversal trajectory 的 exposure / realized-credit 拆分；SG-11G4 static recoding 资格 / reversal negative 与 G5 边界保持冻结。
- 统一 Subject Graph 是当前被验证对象：observation / retained node state / Thought recall / ordinary feedback 进入同一 graph，graph 同时产生 Thought/Action，并由现有 policy eligibility + feedback plasticity 形成 lifetime learned deltas。
- 探针/select 只能 observer-side 或用于“select 已知后的 downstream component”；不得参与 autonomous attribution / value / learning 本身。
- `mean(expressed graph state)` modulation 暂保留为 fixed baseline；single-latest/single-coordinate Thought recall 仍是当前有界 bootstrap，不等同 multi-head。
- G0～G6 的完整数值、source count、SHA 和正式资格只在 `docs/results/THOUGHT_EVENT_RESULTS.md` 维护；本页只记录当前状态。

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
│           ├── [DONE-BOUNDARY] G4 static Action recoding qualified；mapping reversal not qualified
│           └── [DONE-DIAGNOSTIC] G5 corrected eligibility geometry：history-dominance single-cause not qualified；existing dual recency separation 7/8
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
│   └── [NEXT] 在 G6 mixed diagnosis 后一次只测试一个通用 graph-owned 候选；优先 exposure/confidence，不与 temporal-mix rescue 同轮混合
├── [ENGINEERING]
│   ├── [DONE] test tier：FULL=core；research/hardware 分离
│   ├── [DONE] shared-runtime impact guard：不能用 scoped/integration 代替 FULL
│   └── [DONE] bounded FULL + resume；具体 batch/deadline 合同只见 docs/TESTING.md
└── [DOC-GOV]
    └── [DONE] 文档职责去重：一个事实一个 owner；AGENTS 退回入口；历史阶段文档迁入 history；结果/流程/测试各回唯一 owner
```

## 当前科学边界

### SG-11G6 之后

G4 的 static Action recoding 资格与 reversal `0/8` negative 保持不变；G5 的 corrected geometry negative 也保持。G6 使用冻结 G4 formal 8-source panel 与相同 intact RNG namespace 精确重放完整 forward→reversal trajectory，`max G4 trajectory abs diff = 0.0`，主体路径没有任何机制变化。

正式 mixed diagnosis：**exposure/confidence=`7/8` source；hidden-history interference=`8/8`；downstream realization clean=`8/8`**。16 个 scheme 的 pre-reversal reversed-correct probability 均值约 `0.0488`，phase-2 terminal correct exposure 均值约 `0.0916`，old-mapping probability 均值约 `0.7432`。与此同时 terminal-only linear reversal signal 有 `0.819～0.906` 的 row 朝正确 reversal 方向，但加入 hidden accumulated eligibility 后只剩 `0.667～0.778`；history 使 positive terminal signal 翻为 non-positive 的比例为 `0.146～0.188`。actual learned update 与 combined signal 符号一致率 `0.993～1.0`，parameter-bound fraction 全为 `0`。

因此当前不能再把问题压成单一 temporal geometry，也不能把它说成单纯“没有探索”。合法结论是：**高置信旧 policy 导致 reversed Action 暴露稀疏是已资格瓶颈，同时 thought-period ordinary Action accumulation 是稳定的次级 credit 干扰；combined credit 之后的写入/参数边界不是当前主要故障点。** 下一候选一次只处理一个 root-cause class。优先研究通用、graph-owned 的 exposure/confidence 调节；不得使用 reversal phase label、correct Action、terminal/latest selector，也不得把 temperature 常数调高当作能力机制。temporal-mix 候选留作独立后续门，不能同轮叠加。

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
