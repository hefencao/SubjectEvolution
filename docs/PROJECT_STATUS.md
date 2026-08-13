# SubjectEvolution 当前项目状态

版本：**0.193.0**

## 当前迭代身份

- 当前科学链已推进到 SG-11G8 oracle exposure causal-isolation component bridge；工程验证链继续包含 `12b18282` bounded-FULL impact guard；`[DOC-GOV]` 文档职责边界保持冻结。SG-11G4 static recoding 资格 / reversal negative、G5 因果边界校正与 G6 mixed diagnosis 均保持冻结；G7 graph-owned slow policy-gain 候选只在 exploration development 中 HOLD，未进入 main shared runtime。
- 统一 Subject Graph 是当前被验证对象：observation / retained node state / Thought recall / ordinary feedback 进入同一 graph，graph 同时产生 Thought/Action，并由现有 policy eligibility + feedback plasticity 形成 lifetime learned deltas。
- 探针/select 只能 observer-side 或用于“select 已知后的 downstream component”；不得参与 autonomous attribution / value / learning 本身。
- `mean(expressed graph state)` modulation 暂保留为 fixed baseline；single-latest/single-coordinate Thought recall 仍是当前有界 bootstrap，不等同 multi-head。
- G0～G6、G8 的完整数值、source count、SHA 和正式资格只在 `docs/results/THOUGHT_EVENT_RESULTS.md` 维护；G7 仅为 development HOLD，不是正式资格；本页只记录当前状态。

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
│           ├── [DONE-DIAGNOSTIC] G5 corrected eligibility geometry：history-dominance single-cause not qualified；existing dual recency separation 7/8
│           ├── [DONE-QUALIFIED-DIAGNOSTIC] G6 mixed reversal bottleneck：exposure/confidence 7/8；history interference 8/8；downstream clean 8/8
│           ├── [HOLD-DEVELOPMENT] G7 graph-owned slow policy-gain：4/4 development scheme 未过冻结 reversal gate；shared candidate 未晋升 main
│           └── [DONE-QUALIFIED-COMPONENT] G8 oracle exposure sufficiency：7/8 source；16/16 oracle scheme 过 reversal gate；不资格 autonomous exposure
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
│   └── [NEXT] G8 已证明有效 alternative-Action exposure 对现有 downstream loop 因果充分；下一门寻找 endogenous/general exposure generation，先盘点现有随机/图状态/演化 substrate，不复活 G7 slow gain，也不与 temporal-mix 同轮混合
├── [ENGINEERING]
│   ├── [DONE] test tier：FULL=core；research/hardware 分离
│   ├── [DONE] shared-runtime impact guard：不能用 scoped/integration 代替 FULL
│   └── [DONE] bounded FULL + resume；具体 batch/deadline 合同只见 docs/TESTING.md
└── [DOC-GOV]
    └── [DONE] 文档职责去重：一个事实一个 owner；AGENTS 退回入口；历史阶段文档迁入 history；结果/流程/测试各回唯一 owner
```

## 当前科学边界

### SG-11G8 之后

G4 的 static Action recoding 资格与 reversal `0/8` negative 保持不变；G5/G6 的 corrected geometry / mixed bottleneck 也保持。G7 曾在独立 exploration 上测试一个通用 graph-owned slow policy-gain control：它不读 phase/correct Action，并通过同一 lifetime learning loop 学习；但在预定 development `2 seeds × 2 recoding` 上，post-reversal probability 仅约 `0.047～0.127`、gain `0.035～0.115`，四个 scheme 全部未过冻结 G4 reversal 门。因此 G7 状态为 **development HOLD**，没有 formal target、没有 promotion，也没有把第九 policy-control port 带入 main shared runtime。

G8 随后从未污染的 G6 main 重新开始，只做 downstream component oracle causal isolation：forward 与 natural reversal 精确复现冻结 G4；oracle arm 仅在 terminal policy logits 已产生以后，把实际 world Action 干预为已知 reversed-correct Action，并提交该 Action 在同一 logits 下的既有 categorical-score eligibility。hidden Thought Action、eligibility geometry、feedback modulation、temperature、learning rate 和 `24 episodes × hidden8` 全部不变，post-reversal evaluation 完全没有 oracle。

正式结果：**natural-vs-G4 max abs diff=`0.0`；qualified source=`7/8`；oracle scheme gate=`16/16`。** oracle post-reversal probability=`0.824～0.924`，reversal gain=`0.693～0.915`；更关键的是 oracle phase 中、每次 intervention 之前的 ordinary policy terminal correct fraction 已自然回升到 `0.410～0.628`。唯一未通过完整 source qualification 的 seed `279780215` 是其 `MOVE_RESOURCE↔MOVE_SOCIAL` forward source health 原本就低于 G4 门，而该 scheme 的 oracle reversal 本身仍强通过。正式状态为 `QUALIFIED-ORACLE-EXPOSURE-SUFFICIENCY-COMPONENT-BRIDGE-NOT-AUTONOMOUS-EXPOSURE`。

因此当前可以把 **effective alternative-Action exposure** 从 G6 的相关/混合瓶颈进一步定位为：在 unchanged hidden-history interference 下，它对现有 graph-native downstream lifetime-learning loop 是**因果充分的 component 条件**。这仍不证明主体会自主发现/强制正确替代 Action，也不授权 oracle、固定 epsilon、固定高 temperature 或 forced exploration 作为生产机制。下一门应重新审查已有 graph/policy/evolution substrate 能否产生**内生、任务无关、非 oracle 的 alternative-Action exposure**；G7 已排除“仅让同一个慢 lifetime loop 学一个 policy-gain control”作为当前可行候选。hidden-history interference 仍是独立次级问题，不因 G8 而消失。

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
