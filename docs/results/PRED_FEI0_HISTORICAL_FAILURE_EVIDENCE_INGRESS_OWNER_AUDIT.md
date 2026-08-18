# PRED-FEI0 historical failure-evidence ingress owner / source audit

## Observation

PRED-PFE0 已证明 PRED-LRQ0 选中的 strict-prior ThoughtEvent 可以按同一 trace event identity 只读历史 predicted / reconstructed realized / clipped prediction error / physical success-failure evidence。但这些 historical evidence 仍停留在 observer/API 层；当前 live Subject Graph 的 prediction-error feedback ingress 只接收 **latest settled ObjectiveEvent** 且要求 event id/tick 与当前 feedback 完全匹配，因此 deliberately 拒绝 stale historical prediction error。

这意味着 predictor / solver 虽能 recall 到“过去哪里预测失败”，当前图却还不能在同一次 activation 中消费该 historical residual；继续添加 prediction-specific memory 或 semantic failure ontology 都不是最小缺口。

## Existing owners

1. `SubjectVMTraceStorage` 已按 PFE0 把 historical prediction settlement sidecar 挂在 existing event id 上，并能从同一 event 重建 realized facts / physical failure；
2. `SubjectVMThoughtEventArena` + PRED-LRQ0 已拥有 strict-prior historical event selection；
3. `SubjectVMFeedbackIngress` 已拥有 value-neutral 21D prediction-error graph ingress，但语义冻结为 latest-settled current error；
4. `node_feedback_port/node_feedback_gate` 与 existing feedback plasticity 已能消费 prediction-error fact coordinates；
5. 因此缺口是 **historical selected-event error → existing feedback ingress** 的独立接线，而不是新的 error owner、memory owner 或 node family。

## Smallest missing route

新增 default-off、与 latest prediction-error segment 地址分离的 historical segment：

`Shared Recall selected historical event`
→ `existing trace sidecar clipped error[21]`
→ `existing SubjectVMFeedbackIngress independent historical-error segment`
→ `existing node_feedback_port/node_feedback_gate`
→ `same current live graph activation`。

latest current-error segment 原样保留；historical segment 不覆盖、伪装或回写 latest PredictionOwner。`failure_reason` 不新增 one-hot/语义端口，predicted/realized facts不重复注入。本门只资格化 raw/clipped prediction residual 的 graph ingress。

## Admission boundary

- mechanism kind: `route`;
- unexplained observation: PFE0 historical evidence 可读但不能由 existing latest-only prediction-error ingress进入当前 graph；
- existing mechanisms inadequate reason: current feedback owner的 stale rejection 是正确的 latest-error合同，但缺少一个 opt-in、event-identity-auditable historical segment；
- 不准入 semantic failure ontology、Goal owner、branch-local memory、automatic next-query generation、deep solver/cognitive microsteps、Q/value/planner、rollout 或 topology mutation。
