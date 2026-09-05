# SubjectEvolution 当前项目状态
版本：**0.285.0**

当前机器状态唯一入口是 `state/governance_manifest.json` 与 canonical registries；本文件只保留当前执行摘要。稳定治理锚点：`SG-11G4 / 12b18282`。

## 1. 当前主任务
`REVIEW_POST_PACKET_FACT_ONLY_ITEM_SOURCE_MIGRATION_SHARED_IMPLEMENTATION_ADMISSION` 已完成 source-first admission：**16/16 source facts、7/7 contracts PASS**。fresh-from-main 86D shared reimplementation 已准入；工程版本冻结为 **0.286.0**，SubjectVM runtime schema **v28→v29**，最终必须 bounded FULL。旧dirty 86D WIP继续禁止resume/rebase/merge。

## 2. 当前 shared capability 边界
- `dynamic-knowledge-epistemic-v1` 复用唯一 `InformationSystem` physical delivery transaction，不建立第二 packet queue。
- `KnowledgeArena` 继续拥有 logical copy/capacity/lifecycle；receiver-local `ThoughtTokenPayloadStore` 只拥有 bytes 与 provenance。
- SubjectVM 的25D `present + 24D token` epistemic suffix在runtime上可读，但 **`schema-factorized-operations-v1` 目前不能为 `epistemic-*` ports 生成heritable input address**；这是下一Knowledge-ON lane必须解决的 evolvability gap。
- persistent packet copy 会跨tick保存，但当前没有 production `epistemic_payload_store.payload(...)` readback caller；**persistent storage ≠ queryable long-term reservoir**。
- existing fact-only candidate仍是86D，叠加epistemic后为111D；462D与86D的factorized top-level family结构相同，因此先迁移到86D不会丢失未来独立epistemic family的设计自由。
- old 86D dirty WIP 永久不直接resume/rebase/merge；只允许从canonical main复用已资格化的fact-only、item-source exact recall与5-coordinate SHARE语义。
- fresh Knowledge-ON science、variable-length packet、held-copy forwarding、multi-packet scheduler、source reputation/truth、Selection/V7 继续 HOLD。

## 3. 类型化任务进度树
- `[MAIN-EXP]`：v0.621 shared implementation admission 已完成；下一节点是 `IMPLEMENT_POST_PACKET_FACT_ONLY_ITEM_SOURCE_MIGRATION_FRESH_FROM_MAIN`。
- `[BRANCH-EXP]`：无当前 promoted exploration；旧86D dirty implementation仅保留历史参考，禁止直接resume/merge。
- `[PARAM-EXP]`：当前无参数探索。
- `[EVOLVE-ENV]`：当前无环境语义变更。
- `[EVOLVE-SUBJECT]`：下一工程epoch将把production unified fact ABI从462D迁移到86D，并把SHARE argument ports从3补到5；packet 25D suffix保持独立。
- `[ENGINEERING]`：工程版本将0.285.0→0.286.0；SubjectVM runtime schema将v28→v29，以显式拥有carried exact source-event address的checkpoint payload。
- `[DOC-GOV]`：旧dirty implementation节点继续hard block；machine route只走fresh-from-main reimplementation path。

## 4. 当前验收状态
0.285.0 packet substrate的最终 bounded FULL 保持：runtime fingerprint `341ff4c556fd2c32eeb604b9dc56c1fab45f2247bf55aec23f1c4859147f27e9`，**63/63 batches、295 core files、5 shards，complete=true、passed=true**。v0.621 admission本身为zero-Simulation/source-first：**16/16 source facts、7/7 contracts PASS**；只授权fresh 0.286.0 shared implementation，不构成实现或科学结果。

## 5. 下一动作
唯一P0：`IMPLEMENT_POST_PACKET_FACT_ONLY_ITEM_SOURCE_MIGRATION_FRESH_FROM_MAIN`。从canonical main重新实现：production unified profile 462D→86D；SHARE argument ports 3→5；ObjectiveItem source event ID/tick沿structural sidecar进入Shared Recall exact-event strict-prior路径；carried recall checkpoint使runtime schema v28→v29，并保持旧v28 restore兼容。packet实现不改，active组合保持111D。本epoch不修epistemic factorized addressability、不做stored reservoir readback、不跑fresh Knowledge-ON science；focused/scoped通过后必须完成bounded FULL才能接受0.286.0。
