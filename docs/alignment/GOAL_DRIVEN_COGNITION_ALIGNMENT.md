# Goal 驱动认知对齐

> **研究线长期对齐 owner。** 本文件规定 Goal-like cognition、request/operation 和 process-credit 的稳定解释边界；不记录版本、单轮 panel、临时假设或下一轮实施计划。

当前任务与 capability 判定以 machine registries、`docs/PROJECT_STATUS.md` 和 `docs/results/` 为准；process-credit 的协议边界由 `PROCESS_CREDIT_TEACHER_ALIGNMENT.md` 统一维护。

## 1. Goal 不是语义标签

Goal 应被解释为 graph-produced、可持续影响后续 cognition/action 的 latent state。它不能由 `goal=true`、固定坐标、答案字段、completion bit 或 middleware 直接写入。

Goal-like 状态至少要通过 persistence/re-entry、任务后果、ordinary graph path 和相应 cut/recoding 体现因果作用。一个 token 被 observer 命名为 Goal，或一个 carrier 保存了跨 activation 的 identity，都不构成 Goal 资格。

## 2. Request 是 operation ABI

request/operation 表达一次有序认知操作的结构输出，不是 `continue/stop` 或 Goal satisfaction bit：

- operation 的 emission order/`cognition_ordinal` 是因果顺序，不是 priority scalar；
- fixed internal budget 或 world boundary 的 yield 不是 semantic stop；
- `requested=false` 最多表示 adapter 没有在该 consumer seam 发出操作，不能表示已经完成、无用或应该停止思考；
- adapter 不得通过 latest、argmax、winner、top-k 或 threshold 替主体决定要保留的认知内容。

## 3. Goal、prediction 与 solving 的关系

Goal、prediction、constraint、candidate 和 relation 可以共享 latent graph state，但不能因此合并成一个 semantic owner。Prediction error、feasibility residual、candidate result 和 world success 都是 ordinary evidence，不是自动的 Goal reward。

复杂求解要求持续约束能够改变后续 operation，并能通过 entity/relation provenance 连接到普通 candidate 与 world consequence。只有 context 暴露、target/argument transport、relation sidecar 或 controlled candidate materialization，不能证明主体比较 candidate、理解 relation 或形成 Goal。

## 4. Process credit 的位置

远端 terminal consequence 不应无差别地成为所有历史 request/prediction/ThoughtEvent 的 teacher。优先评价真正获得 objective/social/knowledge/self evidence 的步骤，并保留 target cognition identity、assessor source、confidence、delay 和 provenance。

terminal outcome 用于 trajectory calibration、assessor reliability calibration 和无法局部评价的残余后果；它不能单独证明哪一个 Goal/request step 有用。详细 assessor 禁止项见 `PROCESS_CREDIT_TEACHER_ALIGNMENT.md`。

## 5. 可接受的 Goal 资格问题

Goal-driven experiment 必须让 early cue/constraint 在关键行动前不再直接可见，排除 current-observation shortcut，并区分：

- terminal-only 与 identity-bound process evidence；
- intact 与 process/memory/Goal-reentry cut；
- 正确 identity 与 shuffled identity；
- fixed token/edge/action recoding 与真正的 task-dependent state；
- 主体 learning/behavior change 与 observer/teacher 回流。

不满足这些条件时，结果最多是 transport、exposure 或可识别性证据，不能命名为 Goal learning、usefulness learning 或 autonomous cognition control。

## 6. Desire

Desire 是待验证的跨任务偏好假设，不得被当作现有能力或实现先验。不得新增 dedicated Desire owner、semantic port、memory 或 qualification panel 来替代 Goal/solving 的证据。只有在 Goal-driven competence 已成立且出现无法由 task/Goal state 解释的稳定跨任务 preference residual 时，才重新审查其解释地位。

## 7. 长期硬边界

- 不新增 semantic Goal/stop/controller/Q/planner/value owner；
- 不将 request、silence、ordinal、slot、target、Action、residual sign 或 carrier support 预先赋予 Goal/priority/usefulness；
- 不把 external teacher/assessor、recording-only observer 或 controlled world context 当作主体 Goal；
- 不把局部 producer/exposure 缺口、受控 transport、普通 feedback update 或单次 candidate success 外推为 Goal persistence、lifetime learning 或催化筛选。

具体当前状态、未解决问题、迭代设计和冻结结果分别回到各自 owner；本文不随每次迭代追加章节。
