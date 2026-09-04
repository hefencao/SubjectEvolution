# SubjectEvolution 当前项目状态
版本：**0.280.0**

当前机器状态唯一入口是 `state/governance_manifest.json` 与 canonical registries；本文件只保留当前执行摘要。

## 1. 当前主任务

active experiment：`REVIEW_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_TARGET_REFERENCE_SUPPLY_LIFETIME_ATTRIBUTION_SOURCE_FIRST`，状态为 **source-first complete / pre-bind reference-currentness recorder preflight next**。

v0.542 zero-Simulation review确认：fresh421 的 dominant `30 MOVE_SOCIAL candidate→12 target-bound` 已定位到 `working-set reference supply × graph entity-port exact-one binding` seam，但421没有持久化 pre-bind working-set view/token pattern，无法合法把18-source loss再分给其中任一侧。

## 2. 已确认的 owner chain

formal config 的 entity working set capacity=5（self+4 external），retention=24 ticks；每tick从 ordinary `partner_entity_id/partner_mask` refresh，dead/remapped/expired fail closed，也可由既有 candidate/ThoughtEvent provenance补充stable reference。

`bind_operation_references()` 只有在entity-reference ports exact-one positive且对应slot非空时绑定stable ID；`derive_action_candidates()`只复制该sidecar，不自行创造target。fresh421 `objective_item_continuation_rows=0`，所以本轮 target-bound path不是ObjectiveItem continuation。

## 3. currentness 与 exact-match 必须分开

fresh421：`2,189 requested→119 current_observed→119 valid`，invalid=2,070。由于valid是current_observed子集且计数exact相等，所有current-observed rows都进一步通过identity/alive/not-self；**2,070 invalid全部直接来自本tick未current-observed**，不是“观察后target死亡”。12个request-capable source中9个曾current-valid，3个全窗为0。

exact-match另是row-frequency问题：`31,469 target-bound→2,189 ordinary match`（约6.96%），但source support保持12→12，不能解释formal source-primary 30→12。

## 4. 下一唯一 P0

`PREFLIGHT_CURRENT_OBSERVED_ENTITY_TARGETED_MOVE_SOCIAL_TARGET_REFERENCE_BINDING_CURRENTNESS_RECORDER`。

只做nonfresh/mechanical study-local wrapper，记录pre-bind external/current reference supply、entity-port zero/single/multi、selected slot present/current/age，并与MOVE_SOCIAL candidate/request/current-observed按stable row+cognition identity对齐；证明observer exact-neutral。preflight前不选fresh family，不重跑421，不修改shared runtime/config。

## 5. frozen science boundary

v0.531 `D_contact256` negative、v0.536 natural funnel和v0.541 fresh421 assessment均保持冻结。当前没有证据授权target/mate selector、retention/channel-loss/partner-sample/locality调整、exact-match放宽或Selection/V7。

## 6. 类型化任务进度树

- **[MAIN-EXP] complete**：v0.541 formal assessment；v0.542 target-reference source-first attribution。
- **[MAIN-EXP] next**：study-local pre-bind reference/currentness recorder mechanical preflight。
- **[ENGINEERING] no shared change**；**[DOC-GOV] active**：G016持续生效。
- **[EVOLVE-SUBJECT] no new implementation**；**[EVOLVE-ENV] none active**；**[BRANCH-EXP] none active**；**[PARAM-EXP] none active**；Selection/V7 HOLD。

## 7. 行数治理与稳定回归锚点

中央 `scripts/line_budget_policy.json` + G016 + `.agents/skills/subjectevolution-size-governance/SKILL.md` 持续生效；历史稳定索引 `SG-11G4` 与 commit `12b18282` 仅作文档治理回归锚点。

## 8. Git 收口

本单元固定标题：`[MAIN-EXP] cognition: attribute entity-targeted movement target reference lifecycle`。验证后只允许 `ff-only` 推进 canonical `main`；recorder preflight必须另开独立unit。
