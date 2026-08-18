# PRED-QE0 graph-token Shared Recall request emission owner / source audit

## Observation

PRED-FEI0 已把 LRQ0/PFE0 选中的 historical prediction-error residual 送入同一次当前 Subject Graph activation。源码时序审查进一步确认：该 residual 可以沿既有 zero-delay、phase-ordered graph edges 在本次 `execute_activation()` 内继续传播，并在 activation 结束时形成新的 graph-produced ThoughtEvent token / Action output。

但 live Shared Recall selection 发生在 `execute_activation()` **之前**。`SubjectVMRuntime.activate(... thought_event_recall_request=...)` 当前只能从 caller 接收一个已经构造好的 request；ordinary production adapter 不会从刚生成的 graph token 自动构造下一条 Shared Recall request。因此当前链路停在：

`external LRQ0 request -> historical error ingress -> current graph -> new latent token`

缺少：

`current graph-produced token -> next Shared Recall Request`。

此时不能把“没有发生第二次 recall”解释成 one-activation computation 不够深，因为 graph 尚无合法的 request-emission route。

## Existing owners

1. `SubjectVMActivationResult.thought_tokens` 已拥有 activation-end graph-produced continuous latent token；
2. PRED-LRQ0 已拥有 branch-neutral `SubjectVMThoughtEventRecallRequest`，其中 `request_source` 只作 provenance，query coordinate mask 不命名 goal/failure/value 语义；
3. PRED-RBW0 已拥有 selected-token bounded multi-coordinate read；
4. Stage-3B-2 `bounded-delayed-token-similarity-candidate-v1` 已证明 graph token 中一个 control coordinate 可以 gating request，其余 token coordinates 可用于 value-neutral similarity，并且 control coordinate 必须从 query 中排除；
5. Shared token cosine / deterministic tie-break mathematics 已存在，不能再造 query network；
6. Stage-3B-2 的 request owner 属于 **post-world delayed association**，不能直接冒充 pre-action Shared ThoughtEvent Recall request。

## Timing boundary

必须把两个能力严格分开：

- **one-activation transformation**：historical error -> fixed-topology graph -> new latent token/query representation；现有 activation 时序允许；
- **same-world-tick recursive recall**：new request -> another Shared Recall selection -> another graph activation；当前没有 internal-cycle consumer，本门不实现。

PRED-QE0 只资格化前者末端的 **request emission**。阳性不能证明 cognitive microsteps；阴性也必须先区分 graph connectivity/training/exposure 与 activation depth。

## Smallest missing route

新增 default-off、ephemeral adapter：

`graph-produced ThoughtEvent token`
-> declared request-control token port / threshold
-> declared partial latent query token ports
-> ordinary `SubjectVMThoughtEventRecallRequest`
-> **stored only as current runtime/result output for a later consumer**。

约束：

- adapter 不执行 memory selection；
- 不执行第二次 graph activation；
- 不创建 memory/event；
- 不新增 Goal/failure/value semantic ports；
- control port 必须排除出 query coordinates；
- identical emitted graph token/config must produce identical request independent of upstream branch provenance；
- disabled config must be exact-default compatible and legacy recall schemas remain unchanged。

## Admission boundary

- mechanism kind: `route`;
- unexplained observation: PRED-FEI0 historical error 已进入 current graph，但 LRQ0 request 仍只能由外部 caller 构造，ordinary graph-produced token 无 route 生成下一 Shared Recall request；
- existing mechanisms inadequate reason: Stage-3B-2 能从 graph token gating token-similarity association，但时序/owner 是 post-world delayed association；LRQ0 能消费 request 但不生成 request。缺的是二者之间一个 pre-action/shared-recall、ephemeral adapter，而不是新 memory/query network；
- 不准入 request consumption、second activation、cognitive microsteps、planner/Q/rollout、semantic failure ontology、Goal owner、candidate target/argument、relation network 或 topology mutation。
