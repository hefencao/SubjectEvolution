# SubjectEvolution 当前项目状态
版本：**0.286.0**

当前机器状态唯一入口是 `state/governance_manifest.json` 与 canonical registries；本文件只保留当前执行摘要。稳定治理锚点：`SG-11G4 / 12b18282`。

## 1. 当前主任务
`IMPLEMENT_POST_PACKET_FACT_ONLY_ITEM_SOURCE_MIGRATION_FRESH_FROM_MAIN` 已完成并接受：production unified fact ABI **462D→86D**、SHARE argument ports **3→5**、ObjectiveItem source ThoughtEvent ID/tick进入exact Shared Recall structural address，SubjectVM runtime **v28→v29**。最终 fresh bounded FULL **63/63 batches、296 core files、5 shards、complete=true、passed=true**，source fingerprint `70297691fb82…248c5`。

## 2. 当前 shared capability 边界
- `dynamic-knowledge-epistemic-v1` 复用唯一 `InformationSystem` physical delivery transaction，不建立第二 packet queue。
- `KnowledgeArena` 继续拥有 logical copy/capacity/lifecycle；receiver-local `ThoughtTokenPayloadStore` 只拥有 bytes 与 provenance。
- SubjectVM 的25D `present + 24D token` epistemic suffix在runtime上可读，但 **`schema-factorized-operations-v1` 目前不能为 `epistemic-*` ports 生成heritable input address**；这是下一Knowledge-ON lane必须解决的 evolvability gap。
- persistent packet copy 会跨tick保存，但当前没有 production `epistemic_payload_store.payload(...)` readback caller；**persistent storage ≠ queryable long-term reservoir**。
- production unified fact base现已切到86D；active epistemic组合仍exact **111D = 86D + 25D**。packet transport/storage/ingress实现未修改。
- ObjectiveItem source event address只作为ID+tick structural sidecar进入existing Shared Recall；exact address命中时绕过cosine，任何miss/tick/owner/intersection错误均fail-close且不fallback。
- explicit legacy462 schema继续可构造/validate；old dirty WIP 永久不直接resume/rebase/merge。
- fresh Knowledge-ON science、variable-length packet、held-copy forwarding、multi-packet scheduler、source reputation/truth、Selection/V7 继续 HOLD。

## 3. 类型化任务进度树
- `[MAIN-EXP]`：v0.621 admission与v0.622 shared implementation均已完成并accepted。
- `[BRANCH-EXP]`：无当前 promoted exploration；旧86D dirty implementation仅保留历史参考，禁止直接resume/merge。
- `[PARAM-EXP]`：当前无参数探索。
- `[EVOLVE-ENV]`：当前无环境语义变更。
- `[EVOLVE-SUBJECT]`：0.286.0已接受86D fact ABI、5-coordinate SHARE与exact item-source recall。
- `[ENGINEERING]`：SubjectVM runtime v29已实现，v28 missing exact-address fields按zero/-1兼容恢复。
- `[DOC-GOV]`：旧dirty implementation节点继续hard block；当前authority为v0.622 fresh-from-main implementation。

## 4. 当前验收状态
0.285.0 packet substrate与0.286.0 86D迁移均已shared accepted。v0.622 focused **47/47**、widened successor **122/122**，最终fresh FULL **63/63**；current descriptor 86/86、legacy descriptor 462/462、active packet total 111D、v29/v28 checkpoint兼容和exact no-fallback contracts均通过。前两次FULL分别暴露并修复Python/worktree执行漂移与active pending-decision缺失，它们只保留为工程审计，不参与最终acceptance。

## 5. 下一动作
当前工程单元已闭合。下一独立source-first unit优先处理post-86D Knowledge-ON的heritable epistemic addressability；stored packet reservoir readback仍需后续独立资格。Knowledge-OFF long-horizon genetic baseline在86D接受后可并行评估。旧dirty v0.607 WIP永久禁止resume/rebase/merge。
