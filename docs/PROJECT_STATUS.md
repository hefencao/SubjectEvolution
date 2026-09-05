# SubjectEvolution 当前项目状态
版本：**0.285.0**

当前机器状态唯一入口是 `state/governance_manifest.json` 与 canonical registries；本文件只保留当前执行摘要。稳定治理锚点：`SG-11G4 / 12b18282`。

## 1. 当前主任务
`REVIEW_POST_PACKET_KNOWLEDGE_INTEGRATION_ORDER_SOURCE_FIRST` 已完成 zero-Simulation source-first 审查：14/14 source facts、7/7 focused contracts PASS。结论是先从 canonical 0.285.0 main 重构并机械验证 post-packet 86D composition；packet/epistemic substrate 继续保持 default-off accepted，不解释 Knowledge usefulness。

## 2. 当前 shared capability 边界
- `dynamic-knowledge-epistemic-v1` 复用唯一 `InformationSystem` physical delivery transaction，不建立第二 packet queue。
- `KnowledgeArena` 继续拥有 logical copy/capacity/lifecycle；receiver-local `ThoughtTokenPayloadStore` 只拥有 bytes 与 provenance。
- SubjectVM 的25D `present + 24D token` epistemic suffix在runtime上可读，但 **`schema-factorized-operations-v1` 目前不能为 `epistemic-*` ports 生成heritable input address**；这是下一Knowledge-ON lane必须解决的 evolvability gap。
- persistent packet copy 会跨tick保存，但当前没有 production `epistemic_payload_store.payload(...)` readback caller；**persistent storage ≠ queryable long-term reservoir**。
- existing fact-only candidate仍是86D，叠加epistemic后为111D；462D与86D的factorized top-level family结构相同，因此先迁移到86D不会丢失未来独立epistemic family的设计自由。
- old 86D dirty WIP 永久不直接resume/rebase/merge；只允许从canonical main复用已资格化的fact-only、item-source exact recall与5-coordinate SHARE语义。
- fresh Knowledge-ON science、variable-length packet、held-copy forwarding、multi-packet scheduler、source reputation/truth、Selection/V7 继续 HOLD。

## 3. 类型化任务进度树
- `[MAIN-EXP]`：v0.619 post-packet integration-order review 已完成；下一节点是 `PREFLIGHT_POST_PACKET_FACT_ONLY_ITEM_SOURCE_MIGRATION_COMPOSITION`。
- `[BRANCH-EXP]`：无当前 promoted exploration；旧86D dirty implementation只保留为历史WIP，禁止直接resume/merge。
- `[PARAM-EXP]`：当前无参数探索。
- `[EVOLVE-ENV]`：当前无环境语义变更。
- `[EVOLVE-SUBJECT]`：0.285.0 packet/epistemic substrate 已完成 bounded FULL acceptance；86D shared migration尚未重新实现。
- `[ENGINEERING]`：当前不改shared runtime；下一preflight仍是study-local / zero-Simulation。
- `[DOC-GOV]`：实验树 current-route 继续branch-aware；旧86D implementation节点保持hard block，由post-packet新路径替代。

## 4. 当前验收状态
0.285.0 packet substrate的最终 bounded FULL 保持：runtime fingerprint `341ff4c556fd2c32eeb604b9dc56c1fab45f2247bf55aec23f1c4859147f27e9`，**63/63 batches、295 core files、5 shards，complete=true、passed=true**。v0.619新增的是source-level readiness审查：462D→487D与86D→111D宽度关系、epistemic descriptor fail-close、persistent-copy/no-readback边界均已机器化，未运行fresh Simulation，也未改shared source。

## 5. 下一动作
唯一P0：`PREFLIGHT_POST_PACKET_FACT_ONLY_ITEM_SOURCE_MIGRATION_COMPOSITION`。从当前canonical 0.285.0 main study-local重构86D fact-only + item-source exact addressed recall + 5-coordinate SHARE候选，验证它与已接受packet substrate的default-off/active 111D组合；不读取旧dirty implementation bytes作为authority。该preflight通过后才允许fresh-from-main 86D shared implementation与bounded FULL。86D接受后，Knowledge-OFF长程genetic baseline可独立推进；Knowledge-ON lane再依次处理epistemic heritable addressability、immediate causal qualification、stored reservoir readback与integrated evolution。
