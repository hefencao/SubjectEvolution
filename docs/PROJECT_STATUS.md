# SubjectEvolution 当前项目状态

版本：**0.199.0**

当前状态的机器入口是 `state/governance_manifest.json` 及 capability / experiment / hypothesis / decision / evidence 五个 registry；本页只保留当前能力边界、活动任务与下一合法动作。冻结数字与历史叙事只查 `docs/results/`，长期规则只查 manifest 指向的 `docs/alignment/` owner。

## 1. 当前活动任务

- active experiment：`SUBJECT-NN-R0`。
- machine status：`ARCHITECTURE_REVIEW_ACTIVE`。
- global `next_experiment_ids=[]`；没有预授权 successor experiment。
- Git work type：`[EVOLVE-SUBJECT]`。
- `PRED-OA0` 已置为 `HOLD_USER_REPRIORITIZED`：pre-freeze diagnostic 保留，canonical target 未冻结，fresh `74501..74508` 继续禁止。

当前不再用更多 assessor 审计替代实体生产能力。活动验收锚点是：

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

## 2. 架构恢复结论

source review 已定位八类生产断点：

1. policy feasibility mask 在 sample 前删除资源不足的 `REPRODUCE`，未满足 intent/residual 不回图；
2. ordinary observation 已有 `partner_energy/partner_mask`，固定 SubjectVM ingress 不消费；
3. stable entity/relation identity 没有进入 bounded graph working set，generic target projection 不存在；
4. candidate prediction 只含 feasibility 已允许的 canonical Action，不含 target/resource arguments；
5. Shared Recall 每实体只有一个 bool/query、一次一个 event、一个 excluded event ID；
6. MS0/MR0 以 `requested=false` early-stop，旧 trace 的 `stopped_no_request` 没有 Goal completion 语义；
7. output contribution 聚合丢失 causal emission order，声明的多宽 `node_state_width` 实际只用 coordinate 0；
8. production runtime 尚无 multi-operation trajectory → shallow mapping 的可验证学习闭环。

详细事实与 claim boundary 见 `docs/results/SUBJECT_NN_R0_ENTITY_LOCAL_COGNITION_ARCHITECTURE_REVIEW.md`。

## 3. 当前冻结的神经认知合同

- Goal、feasibility/prediction residual、candidate 与 relation evidence 必须能并存；candidate failure 不覆盖 Goal。
- 每次 activation 第一版最多输出一条 `CognitionOperation`；graph causal emission order / `cognition_ordinal` 就是优先顺序。
- 不增加 `priority_token_ports`、adapter `argmax` 或 winner selector。
- 低成本 cognition 的 request/operation 通常持续；fixed cognition budget、world boundary 与普通成本负责截断，不新增 semantic stop。
- prediction 在最终 feasibility mask 前接收 `Action + target reference + bounded arguments` 并返回 value-neutral residual；最终 sampling/world authority仍属于 ordinary policy。
- entity/relation working set 必须复用 ThoughtEvent/trace/ordinary relation owners，不新建第二 semantic memory。
- 深链先可执行，后资格 depth compression；probe/oracle 只能事后验证，不能替图选择 A/B。

## 4. 下一合法实现顺序

1. `R1 ordered cognition operation carrier`：先冻结 default-off ABI 与 legacy compatibility，逐 activation 一条 operation、ordinal 顺序、budget/world-boundary yield；它只修 carrier/order。
2. `R2 entity/relation working set`：中立暴露 partner energy/mask、stable entity/relation references 与 generic target binding；做 permutation/owner-remap controls。
3. `R3 candidate/residual loop`：支持 pre-mask `Action + target + arguments` prediction，保留 infeasible intent/Goal 并返回 residual。
4. `R4 multi-evidence recall`：bounded ordered results/visited set，使 A transfer 与 A—B relation 可共同参与下一 operation。
5. `R5 trajectory compression`：在完整链上比较 cognition depth，并做 credit/memory/relation/availability cuts。

每个切片必须单独回答 existing mechanism 为何不足；`MECH-SUBJECT-NN-R1-ORDERED-COGNITION-OPERATION` 当前仍为 `HYPOTHESIS_ONLY`。不得一次性预装 R1～R5 后再用 audit 解释。

## 5. 当前可复用能力与冻结边界

- PRED-CTX0 / RBW0 / LRQ0 / PFE0 / FEI0 / QE0 / QC0 / MS0 / MR0 / IT0：Shared ThoughtEvent addressing/read/query/evidence/request/microstep/persistence 的 bounded component substrate 保留；不自动构成 ordered general solver。
- PRED-PC0：exact cognition-identity process-credit transport 已 supported；真实 trajectory/assessor validity 仍未自动成立。
- PRED-GOAL-PC1：bounded Goal-like re-entry × process-credit composition 已 supported；不支持 Goal 与真实 infeasible candidate residual 的生产闭环。
- PRED-OA0：diagnostic/guards 保留在 HOLD；不支持 development-qualified objective assessor。
- P1 / PRED-G0 / BIND-G0 / PRED-ERR-I0：neutral prediction、fixed-topology generalization、sampled-Action binding 与 settled-error consumption 已 bounded-supported；当前 parameterized pre-mask candidate 仍缺失。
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
│   ├── [DONE] PRED-PC0 identity-bound process-credit transport
│   ├── [DONE] PRED-GOAL-PC1 bounded Goal-like composition
│   ├── [HOLD] PRED-OA0 objective assessor preregistration
│   ├── [ACTIVE] SUBJECT-NN-R0 entity-local cognition architecture recovery
│   └── [BLOCKED] TOPO-T0
├── [ENGINEERING] state-first governance / validation impact guard retained
└── [DOC-GOV] machine registry owns active/next；Markdown owner 不复制历史台账
```

## 7. 交付与验证边界

- 本轮架构恢复只修改 docs/state，没有改变 `src/` 或 `scripts/`，因此版本保持 `0.199.0`。
- 实质进度与本页、machine registries、alignment、iteration source 与 architecture-review evidence 必须同 commit。
- 至少运行 JSON/docs governance、中文 authority gate、版本一致性、`se-workspace governance check` 与 `se-validate --profile docs --baseline-ref b3eb60a1`。
