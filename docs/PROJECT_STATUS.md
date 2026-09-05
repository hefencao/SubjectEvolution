# SubjectEvolution 当前项目状态
版本：**0.286.0**

当前机器状态唯一入口是 `state/governance_manifest.json` 与 canonical registries；本文件只保留当前执行摘要。稳定治理锚点：`SG-11G4 / 12b18282`。

## 1. 当前主任务
`REVIEW_POST_86D_EPISTEMIC_HERITABLE_INPUT_ADDRESSABILITY_SHARED_IMPLEMENTATION_ADMISSION` 已完成：v0.624的111D descriptor资格被准入为**descriptor-only shared engineering**。review **9/9 source facts + 10/10 contracts PASS**；下一工程只改existing input-address descriptor semantics，project version将 **0.286.0→0.287.0**，runtime schema保持v29，最终必须bounded FULL。

## 2. 当前 shared capability 边界
- `dynamic-knowledge-epistemic-v1` 复用唯一 `InformationSystem` physical delivery transaction，不建立第二 packet queue。
- `KnowledgeArena` 继续拥有 logical copy/capacity/lifecycle；receiver-local `ThoughtTokenPayloadStore` 只拥有 bytes 与 provenance。
- SubjectVM 的25D `present + 24D token` epistemic suffix在runtime上可读；v0.624已机械证明结构化descriptor在111D上bijective/reachable且width-local，但shared `input_address_mutation.py` **仍未实现该路径并继续fail-close**。
- persistent packet copy 会跨tick保存，但当前没有 production `epistemic_payload_store.payload(...)` readback caller；**persistent storage ≠ queryable long-term reservoir**。
- production unified fact base现已切到86D；active epistemic组合仍exact **111D = 86D + 25D**。packet transport/storage/ingress实现未修改。
- ObjectiveItem source event address只作为ID+tick structural sidecar进入existing Shared Recall；exact address命中时绕过cosine，任何miss/tick/owner/intersection错误均fail-close且不fallback。
- explicit legacy462 schema继续可构造/validate；old dirty WIP 永久不直接resume/rebase/merge。
- fresh Knowledge-ON science、variable-length packet、held-copy forwarding、multi-packet scheduler、source reputation/truth、Selection/V7 继续 HOLD。

## 3. 类型化任务进度树
- `[MAIN-EXP]`：v0.623 design、v0.624 preflight、v0.625 implementation admission均已完成；下一P0为0.287.0 shared engineering。
- `[BRANCH-EXP]`：无当前 promoted exploration；旧86D dirty implementation仅保留历史参考，禁止直接resume/merge。
- `[PARAM-EXP]`：当前无参数探索。
- `[EVOLVE-ENV]`：当前无环境语义变更。
- `[EVOLVE-SUBJECT]`：0.286.0已接受86D fact ABI、5-coordinate SHARE与exact item-source recall。
- `[ENGINEERING]`：SubjectVM runtime v29已实现，v28 missing exact-address fields按zero/-1兼容恢复。
- `[DOC-GOV]`：旧dirty implementation节点继续hard block；当前active authority为v0.625 shared implementation admission review。

## 4. 当前验收状态
0.285.0 packet substrate与0.286.0 86D迁移均已shared accepted。v0.624机械资格关闭descriptor几何不确定性；v0.625进一步确认实现不需要新config、ports、lifecycle、storage或checkpoint field，只需扩 `src/se/subject_vm/input_address_mutation.py` 的canonical parser。由于enabled factorized heredity从fail-close变为可达111D，这是shared heritable semantics变更，所以工程版本必须升0.287.0并完成bounded FULL；runtime-v29不升版。

## 5. 下一动作
唯一P0是 `IMPLEMENT_POST_86D_EPISTEMIC_HERITABLE_INPUT_ADDRESSABILITY`：只实现已准入descriptor mapping，推进0.287.0，保持runtime-v29与disabled86 identity，focused后按impact guard执行bounded FULL。stored packet reservoir readback、fresh Knowledge-ON、Selection/V7继续HOLD；Knowledge-OFF long-horizon baseline可独立并行。
