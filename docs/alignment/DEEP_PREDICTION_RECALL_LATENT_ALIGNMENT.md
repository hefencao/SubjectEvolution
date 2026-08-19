# Deep prediction shared-recall / latent-state alignment

> **LINE-SCOPED ALIGNMENT AUTHORITY.** Required when the active research line enters deep-prediction / recall work. Legacy target-bound source remains immutable at its old iteration path.

状态：**POST-PRED-CTX0 ARCHITECTURE ALIGNMENT / SOURCE-DRIVEN IMPLEMENTATION**。本文修正此前把 Goal/desired-state 过度独立化的讨论。当前不新增 Goal owner、不预授权 planner/Q/rollout，也不把某个 ThoughtEvent token 坐标人工命名为 goal/desire。

## 1. 核心修正：goal/desire 属于已有 latent ThoughtEvent state

ThoughtEvent token 是同一次 Subject Graph activation 产生的连续 latent readout。若当前思考结果中形成了 goal、desire、中间解、约束或候选状态，它们应作为 graph-produced latent state 的一部分随 ThoughtEvent 保存，而不是复制到新的 Goal 数据结构。

因此当前问题不是“有没有 Goal owner”，而是：

1. 历史 token 是否保存了足够的 latent thought state；
2. 当前 branch 能否在正确时序查询到相关 ThoughtEvent；
3. recall 后是否能从同一个 token 中读取足够多的坐标，而不是单个固定 coordinate；
4. predictor / solver / future branch 是否能共享同一个 recall owner，并各自产生 query，而不是各自拥有 memory network。

不得把“token 中可能形成 goal/desire latent”外推成“固定第 N 维就是 goal”。语义仍由 graph/learning/selection 形成。

## 2. 快速路径与深度路径都需要 recall

PRED-CTX0 已资格化 fast same-tick route：

```text
current fact
-> current-fact address
-> strict-prior ThoughtEvent
-> recalled token + current fact
-> one live graph activation
```

这条路径继续作为快速反应 / shallow mapping substrate。

深度预测不能只依赖这一次 fact-address。目标形态是 branch-neutral 的共享 recall service：

```text
current fact -> R0 fact-addressed recall -> live graph state
                                  |
                                  v
                         predictor / solver state
                                  |
                                  v
                       shared recall request ABI
                                  |
                                  v
                         same ThoughtEvent arena
                                  |
                                  v
                     selected prior token / evidence
```

branch 只产生 query / request / optional coordinate mask 或 latent summary；memory selection 与历史 token ownership 仍归 ThoughtEvent arena。不得让 predictor、solver、relation branch 各自维护独立 memory 网络。

## 3. 深度的第一处真实瓶颈：读取带宽而不是保存

源码审查确认：ThoughtEvent 已保存完整 continuous token，但当前 T3/PRED-CTX0 forward recall 在 config、storage、runtime 三层都冻结为 **single ingress path**。因此即使历史 token 中多个 latent coordinates 共同表示一个 desired-state / constraint / intermediate solution，同一次 live activation 也只能通过一个固定 `node_recall_port/node_recall_gate` 读取一个 coordinate。

下一最小实现应先解决：

```text
one selected ThoughtEvent token
-> bounded multiple declared recall ports/gates
-> same single live graph activation
```

要求：

- 旧 `single-latest-prior...` 与 `single-fact-addressed...` schema 继续严格 single-path，不修改其冻结语义；
- 新 schema opt-in、bounded、默认关闭；
- 仍只选择一个 ThoughtEvent，不在本门引入 multi-history merge；
- 多坐标 ingress 仍使用 `node_recall_port/node_recall_gate`，不引入 goal/desire semantic port；
- cost/accounting 按实际 active paths 计数；
- checkpoint/clone/branch identity 保持显式。

## 4. branch-conditioned query：复用已有 token-similarity primitive

项目已有 `bounded-delayed-token-similarity-candidate-v1`：它能从 graph-produced current token 的部分坐标形成 query，并在历史 token 上做 bounded deterministic similarity selection，同时排除 request/control coordinates。

该能力当前位于 post-activation delayed association，不等于 live ThoughtEvent recall；但其 query 数学与治理边界可以复用。

后续 Shared Recall Request 应允许至少两种 query schema：

1. `current-fact-address`：PRED-CTX0 已资格化的 fast R0；
2. `latent-token-address`：predictor / solver / future branch 使用当前 graph token 的部分或完整坐标形成 query。

`request_source` 只能用于 provenance / audit，不得改变 selection semantics。相同 query 在不同 branch source 下必须得到相同 selection。

## 5. prediction failure evidence 与 recall

深度求解需要知道“为什么某个预测在过去失败”，否则 solver 只能无信息地换候选。但不新建 prediction memory。

首选 owner composition：

```text
ThoughtEvent / trace event identity
+ historical prediction snapshot
+ realized Objective-Fact
+ prediction error / physical failure evidence
```

Shared Recall 负责选择历史 event；predictor/solver 按同一 event identity 读取历史 prediction evidence。failure evidence 必须保持 value-neutral，不能硬编码 `ENERGY_TOO_LOW=bad`、`PARTNER_GOOD` 等 ontology。

## 6. feasibility residual 的正确位置

ordinary ParametricPolicy 已拥有 feasibility 物理语义。若为 solver 暴露 `observed / required / signed residual / satisfied`，它只能作为客观约束证据：

```text
candidate currently infeasible
-> objective residual evidence
-> latent thought / recall / solver may react
```

它不是 Goal 存储，不定义 desired state，也不能直接产生 utility。

## 7. cognitive depth 与 world tick 必须分离

未来若 source evidence 证明单次 activation + recall bandwidth 仍不足，再考虑 bounded cognitive microsteps：

```text
world tick t:
  internal step 0 -> predict / recall
  internal step 1 -> revise / recall
  ...
  final executable action commit
world mutation
```

纯内部已有信息的推理不应天然消耗一个完整 world tick；需要新外部事实时才推进世界。当前阶段不实现该循环，避免同时引入 solver scheduling、planning 与 prediction recursion。

## 8. 当前实现顺序

1. **PRED-RBW0 / recall-read-bandwidth**：新增 opt-in bounded multi-coordinate ThoughtEvent ingress，保持 one selected history + one live activation；
2. **shared latent-token query audit/implementation**：复用既有 token-similarity query 语义到 Shared ThoughtEvent recall；
3. **prediction evidence sidecar / branch read**：优先复用 existing trace/event identity；
4. 再审查 candidate target/arguments、relational Objective Facts、21D Fact Adapter；
5. 输入/state 足够后才做 long-tick / deep prediction；
6. 只有具体失败证明需要时，才准入 bounded cognitive microsteps 或新的 relation substrate。

## 9. 非目标

当前不授权：

- 新 Goal/desire owner；
- hand-named goal token coordinate；
- planner/Q/action-value/rollout network；
- multi-history oracle merge；
- 每 branch 独立 recall network；
- friend/enemy/trust ontology；
- 把 feasibility residual / prediction error 直接定义为 value；
- `TOPO-T0`。

## 10. PRED-RBW0 后 source review：Shared latent-token query

PRED-RBW0 已关闭 selected-token 读取带宽问题；下一真实断点是 branch 如何请求 memory。源码审查确认无需新的 recall network：Stage-3B-2 已有 token cosine / control-coordinate exclusion / deterministic tie-break，ThoughtEvent arena 已有 strict-prior token owner。当前实现把 token-similarity 数学抽为共享 value-neutral primitive，并增加 opt-in branch-neutral request：`requested + partial/full query token + coordinate mask + request_source provenance`。

重要边界：`request_source` 不进入 selection；coordinate mask 不是语义标签；R0 fact-addressed recall 继续独立；Goal/desire 若存在仍属于 graph-produced latent ThoughtEvent state，不新增 Goal owner。PRED-LRQ0 尚未资格化 predictor 自动 query、prediction-failure recursion 或 cognitive microsteps。

## 11. PRED-PFE0 source review：prediction failure evidence 不新增 memory owner

PRED-LRQ0 后的 owner audit 确认 ThoughtEvent / trace / ObjectiveEvent 已共享 action-event identity。prediction settlement 已生成 exact predicted / realized / error，但 prediction owner 只保留 latest error。当前实现因此把 settlement 作为 existing trace event 的 value-neutral sidecar：仅存 commitment identity、predicted 21D 与 clipped error 21D；realized facts 与 physical failure 继续从 trace 既有 raw fields 重建/读取。Shared Recall selection 不变，branch 只按 selected event id 读取 evidence。

这仍不定义 fixed failure/goal coordinate。`failure_reason` 是 ordinary physical execution fact，error coordinate 是 neutral prediction residual；二者都不等于 utility。旧 trace v10 checkpoint 恢复时 sidecar invalid/zero，不伪造历史预测。

## 12. PRED-FEI0 后时序审查：先补 query emission，再谈 microstep

PRED-FEI0 已证明 historical prediction-error residual 能进入同一次当前 graph activation。源码审查确认 zero-delay/phase-ordered fixed-topology computation 可以继续变换该 evidence，最终 ThoughtEvent token 又是在全部 node 执行结束后才投影。因此“单 activation 能不能形成新的 latent query representation”在结构上并未被排除。

真正更前置的 wiring gap 是：LRQ0 Shared Recall selection 在 `execute_activation()` 之前发生，而 `thought_event_recall_request` 当前来自 caller；activation 末尾新形成的 graph token 没有 production-neutral route 自动生成下一 Shared Recall Request。Stage-3B-2 已有 graph-token request-control + token-similarity 先例，但 owner/timing 是 post-world delayed association，不能直接替代 pre-action ThoughtEvent recall。

PRED-QE0 因此只准入 default-off ephemeral `graph token -> Shared Recall Request` adapter；request 作为 activation output 留给未来 consumer，本门不自行消费、不第二次 activation。只有该 emission route 资格化后，如果 same-world-tick deep cognition 的明确 assay 仍需要消费刚生成的 request，才有结构依据审查 bounded cognitive microstep scheduler。
