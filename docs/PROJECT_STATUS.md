# SubjectEvolution 当前项目状态

版本：**0.199.0**

当前状态的机器入口是 `state/governance_manifest.json` 及 capability / experiment / hypothesis / decision / evidence 五个 registry；本页只保留当前能力边界、活动任务与下一合法动作。冻结数字与历史叙事只查 `docs/results/`，长期规则只查 manifest 指向的 `docs/alignment/` owner。

## 1. 当前活动任务

- active experiment：`PRED-OA0`。
- machine status：`DIAGNOSTIC_SUPPORTED_PREREGISTRATION_REVIEW`。
- global `next_experiment_ids=[]`；没有已授权 successor。
- `PRED-GOAL-PC1` 已是 bounded development-supported：已有 ThoughtEvent persistence/re-entry、Shared Recall request、prediction 与 PRED-PC0 identity-bound process credit 可以组成最小 deferred-cue Goal-like 闭环；这不等于已有自主 teacher 或开放 Goal 语义。
- `PRED-OA0` 当前只审查 prediction aspect 的第一类 endogenous evidence：prior prediction cognition identity → later realized Objective-Fact settlement → provenance-bearing process assessment。

## 2. 本轮 source-first 审查结论

现有 owner 足以完成最小 objective assessor composition，不新增 shared runtime 机制：

- PRED-PC0 snapshot 已有 row、target cognition `event_id`、`cognition_ordinal` 与 exact step-local eligibility delta；
- P1 settlement 已有 `commitment_serial`、later world `event_id` 与 predicted/realized/error Objective-Fact vector；
- study training middleware 可以在 commit 时保留 snapshot + serial，settlement 后严格核对 row、serial、later tick 与 world provenance；
- same-tick self-score、serial mismatch 与 provenance cut 均 fail closed；native prediction write 关闭，只观察 PC0 process write。

pre-freeze `74491..74500` diagnostic 已支持该 fixture 可识别。它只属于 DIAGNOSTIC，不是 development qualification；精确结果见 `docs/results/PRED_OA0_OBJECTIVE_ASSESSOR_DIAGNOSTIC.md`。

knowledge/social 与 self source 仍保持边界：

- `KnowledgeVerificationCreditAudit` 已有 source subject、signed quality、evidence、delay，并通过 social relation route 执行 self/orphan exclusion；但它没有 target cognition identity 或 provenance world/content event，尚不能直接写 process credit；
- prediction settlement 提供的是 time/evidence-separated objective supervision；不能外推为同一次 activation 中 graph 自评并自我强化的一般 self-teacher。

## 3. 下一允许动作

1. 只允许从当前 source commit 冻结 `PRED-OA0` canonical target；target 必须绑定 contract、runner、independent assessor、owner audit、tests 与本中文设计源。
2. canonical target 冻结前，代码继续硬拒绝 `74501..74508`；不得先运行 fresh 再补 target。
3. target freeze 后才可首次运行 fresh development；必须保持两个 reciprocal recoding、`objective-assessment / manual-reference / shuffled-objective / settlement-cut` 四臂、12 pairs、冻结 gates 与 independent raw-only assessor。
4. OA0 未完成前，不启动 knowledge/social direct authority、一般 self-teacher、Goal schema 扩展、Q/planner/value、Desire 或 topology 工作。
5. `TOPO-T0` 继续 hard-blocked；Objective-Fact 仍是事实而非固定价值。

## 4. 当前可复用能力与冻结边界

- P1 / PRED-G0 / BIND-G0 / PRED-ERR-I0：neutral prediction、fixed-topology generalization、sampled-Action binding 与 settled-error consumption 已 bounded-supported。
- PRED-CTX0 / RBW0 / LRQ0 / PFE0 / FEI0 / QE0 / QC0 / MS0 / MR0 / IT0：Shared ThoughtEvent addressing/read/query/evidence/request/microstep/persistence substrate 已分层资格化；不自动构成 planner 或 general solver correctness。
- PRED-PC0：exact cognition-identity process-credit transport 已 supported；assessor semantic validity 仍须逐来源资格化。
- PRED-GOAL-PC1：bounded Goal-like re-entry × process-credit composition 已 supported；manual scorer 仍只是 middleware。
- SG-57：resource0 hereditary sign composition → SG-44 physical ThoughtEvent interface 已 bounded formal-qualified；不外推 general value。
- ATTR-LQ1F：formal 未支持并冻结为 retained-context temporal-identifiability boundary；禁止 selector/decay/horizon rescue。
- SG-11G4 保留 static recoding qualification 与 reversal boundary；后续不能以 frozen result 反推当前 assessor authority。
- shared runtime/config/checkpoint 影响边界继续由 `12b18282` 引入的 bounded-FULL impact guard 执行；focused pytest 不能替代 impact-required FULL。

## 5. 类型化任务进度树

```text
SubjectEvolution
├── [MAIN-EXP] SG-57 / PRED-GOAL-PC1 已冻结 bounded 结论
├── [BRANCH-EXP] 历史竞争分支保留为 HOLD/ARCHIVE evidence
├── [PARAM-EXP] 冻结参数证据；不得用扫描救既有 negative
├── [EVOLVE-ENV] multi-axis substrate retained；当前不以扩环境替代主体门
├── [EVOLVE-SUBJECT]
│   ├── [DONE] PRED-PC0 identity-bound process-credit transport
│   ├── [DONE] PRED-GOAL-PC1 bounded Goal-like composition
│   ├── [ACTIVE] PRED-OA0 objective prediction assessor preregistration review
│   └── [BLOCKED] TOPO-T0
├── [ENGINEERING] state-first governance / validation impact guard retained
└── [DOC-GOV] machine registry owns active/next；Markdown owner 不复制历史台账
```

## 6. 交付与验证边界

- 本轮仅增加 study-local contract/diagnostic、tests、state 与 authority 文档，没有修改 `src/` 或 `scripts/`，因此项目版本保持 `0.199.0`。
- 实质进度与本页、machine registries、alignment、iteration source、owner/diagnostic evidence 必须同 commit。
- 最终至少运行 PRED-OA0 focused tests、documentation/state governance、`se-workspace governance check` 与 `se-validate --baseline-ref 72a7fa21`；若 impact guard 要求更高 profile，按其结果升级。
