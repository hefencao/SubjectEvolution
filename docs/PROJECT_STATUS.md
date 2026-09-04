# SubjectEvolution 当前项目状态
版本：**0.280.0**

当前机器状态唯一入口是 `state/governance_manifest.json` 与 canonical registries；本文件只保留当前执行摘要。

## 1. 当前主任务

active experiment：`REVIEW_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_REQUEST_FORMATION_ATTRIBUTION_SOURCE_FIRST`，状态为 **source-first complete / upstream recorder preflight next**。

v0.537 zero-Simulation source review 已把 v0.536 的 dominant `all_sources→requested` loss拆回真实production owner链。结论不是立即改graph/policy，而是：**requested本身是 candidate production + stable target binding + ordinary sampled Action exact-match + candidate-route 的组合stage；frozen420没有持久化这些上游子stage。**

## 2. 已确认的 source owner chain

production顺序：SubjectVM emitted cognition operation → reference binding → `derive_action_candidates()` → ordinary policy sampled Action → `merge_parameterized_candidates()` exact Action match / slot-id fail-closed → movement `requested = candidate_route & MOVE_SOCIAL & target_id!=0`。

runtime已有同tick observer surface：`last_candidate_route_accounting`、`last_emitted_action_candidates`、`last_intents.candidate_action_id/candidate_route/action/target_entity_id`。无operation tick会显式清空candidate accounting/batch；旧 natural trajectory observer 已证明这些字段可post-step只读记录。因此**没有shared-runtime observer缺口**。

## 3. frozen420 identifiability boundary

420 external artifacts 对 `candidate_route_accounting / emitted_candidates / candidate_action_id / last_emitted_action_candidates` 搜索均无持久化记录。故 formal `32→7 requested` 能定位到 request formation，却不能合法区分：

- operation/candidate未产生；
- silent/ambiguous Action/argument或ObjectiveItem continuation drop；
- candidate Action不是MOVE_SOCIAL；
- MOVE_SOCIAL candidate没有stable target；
- candidate MOVE_SOCIAL与ordinary sampled Action不匹配；
- slot/id contract fail-closed。

结果后不能挑其中任一项当根因。

## 4. 下一唯一 P0

`PREFLIGHT_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_REQUEST_FORMATION_FUNNEL_RECORDER`。

只允许 nonfresh/mechanical、study-local、post-step read-only recorder，至少拆：`operation_seen → candidate_emitted_any → move_social_candidate → move_social_target_bound_candidate → ordinary_move_social_match → candidate_route_target_bound → requested`，并保存既有 candidate-route fail-closed accounting。必须证明observer对world/checkpoint/RNG/intents/resolutions exact-neutral；fresh science=0，420 rerun=0。

preflight前不选fresh family；通过后也必须另立prospective preregistration。

## 5. frozen science boundary

v0.536仍是：source=`32→7→5→5→5→5`，row=`2112→125→125→125→125`；request source coverage是主瓶颈，current-observation duty cycle是次级问题，mediator downstream无新增漏损。v0.531 `D_contact256` formal negative保持冻结。

不授权policy bias/exploration、exact-match放宽、locality、movement/reproduction参数或hidden structural/mate selector。Selection/V7继续HOLD。

## 6. 类型化任务进度树

- **[MAIN-EXP] complete**：v0.536 fresh420 assessment；v0.537 request-formation source-first attribution。
- **[MAIN-EXP] next**：study-local upstream request-formation recorder mechanical preflight。
- **[ENGINEERING] no shared change admitted**；**[DOC-GOV] active**：G016持续生效。
- **[EVOLVE-SUBJECT] no new implementation**；**[EVOLVE-ENV] none active**；**[BRANCH-EXP] none active**；**[PARAM-EXP] none active**；Selection/V7 HOLD。

## 7. 行数治理与稳定回归锚点

中央 `scripts/line_budget_policy.json` + G016 + `.agents/skills/subjectevolution-size-governance/SKILL.md` 持续生效；历史稳定索引 `SG-11G4` 与 commit `12b18282` 仅作文档治理回归锚点。

## 8. Git 收口

本单元固定标题：`[MAIN-EXP] cognition: attribute entity-targeted movement request formation bottleneck`。验证后只允许 `ff-only` 推进 canonical `main`；recorder preflight必须另开独立unit。
