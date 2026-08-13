# SubjectEvolution 当前项目状态

版本：**0.193.0**

## 当前迭代身份

- 当前科学 authority 从 `3ebe4aed1dcbf517da9f6ee0e94cd5a0c00c4f1b` 继续；`[DOC-GOV]` 文档职责边界保持冻结。SG-11G5 已完成 G4 eligibility observer 因果边界校正与现有 dual temporal basis 审计。
- 统一 Subject Graph 是当前被验证对象：observation / retained node state / Thought recall / ordinary feedback 进入同一 graph，graph 同时产生 Thought/Action，并由现有 policy eligibility + feedback plasticity 形成 lifetime learned deltas。
- 探针/select 只能 observer-side 或用于“select 已知后的 downstream component”；不得参与 autonomous attribution / value / learning 本身。
- `mean(expressed graph state)` modulation 暂保留为 fixed baseline；single-latest/single-coordinate Thought recall 仍是当前有界 bootstrap，不等同 multi-head。
- G0～G5 的完整数值、source count、SHA 和正式资格只在 `docs/results/THOUGHT_EVENT_RESULTS.md` 维护；本页只记录当前状态。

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
│   └── [NEXT] 区分 reversed-Action exposure / policy confidence 与 thought-period ordinary Action accumulation；G5 不授权直接晋升 fixed temporal mix
├── [ENGINEERING]
│   ├── [DONE] test tier：FULL=core；research/hardware 分离
│   ├── [DONE] shared-runtime impact guard：不能用 scoped/integration 代替 FULL
│   └── [DONE] bounded FULL + resume；具体 batch/deadline 合同只见 docs/TESTING.md
└── [DOC-GOV]
    └── [DONE] 文档职责去重：一个事实一个 owner；AGENTS 退回入口；历史阶段文档迁入 history；结果/流程/测试各回唯一 owner
```

## 当前科学边界

### SG-11G5 之后

G4 的 static Action recoding 资格与 reversal `0/8` negative 保持不变。G5 发现旧 G4 observer probe 把 terminal `activate()` 造成的旧 eligibility decay 混入了 `after-before`，因此旧 `mean-abs ratio 1.10～4.66` 不能继续作为当前因果分解。G5 用同一 G4 formal seed panel、同一 intact RNG namespace 精确重放 forward trajectory；未校正的 legacy ratio 与 G4 逐项完全一致，证明校正只改变 observer 分解而非主体轨迹。

校正后，“两套 recoding 都由累计历史平均幅度压过 terminal 增量”的预注册 source gate 只有 `4/8`，所以 **history dominance 作为单一 G4 根因未资格**。但全部 `16/16` scheme 的 coordinate-level dominance fraction 仍为 `0.75～1.00`，并且仓库既有 dual slow/fast basis 的 recency-separation gate 为 `7/8` source；这说明 temporal geometry 仍是候选因素，但不能据此直接把 observer `+1` mix 或其他 fixed mix 晋升为主体规则。

当前下一步先区分 **reversed-Action 有效暴露 / 已固化 policy confidence** 与 **thought-period ordinary Action eligibility accumulation**。trajectory-matched observer comparison 中，reversal-phase correct-action exposure 与 reversal gain 的描述性 Pearson 关联为 `+0.829`，pre-reversal reversed-action probability 为 `+0.654`；这些只是 root-cause triage，不是因果资格。下一实验必须保持 ordinary Subject Graph/Action owner，不得预先假定 terminal/latest、正确 causal locus、response window，也不得通过延长 horizon、调 decay/learning rate/threshold 救援 G4。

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
