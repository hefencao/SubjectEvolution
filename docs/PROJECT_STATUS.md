# SubjectEvolution 当前项目状态
版本：**0.286.0**

当前机器状态唯一入口是 `state/governance_manifest.json` 与 canonical registries；本文件只保留当前执行摘要。稳定治理锚点：`SG-11G4 / 12b18282`。

## 1. 当前主任务
`DESIGN_POST_86D_EPISTEMIC_HERITABLE_INPUT_ADDRESSABILITY` 已完成source-first设计：在accepted **86D fact + 25D epistemic =111D** ABI上，当前factorized heredity仍对 `epistemic-*` fail-close；v0.623选择 `epistemic/evidence/{presence, thought-token/coordinate}` 作为唯一mechanical-preflight候选。study **7/7 source facts + 9/9 design checks PASS**，Simulation/shared runtime均为0。

## 2. 当前 shared capability 边界
- `dynamic-knowledge-epistemic-v1` 复用唯一 `InformationSystem` physical delivery transaction，不建立第二 packet queue。
- `KnowledgeArena` 继续拥有 logical copy/capacity/lifecycle；receiver-local `ThoughtTokenPayloadStore` 只拥有 bytes 与 provenance。
- SubjectVM 的25D `present + 24D token` epistemic suffix在runtime上可读；shared `input_address_mutation.py` 目前仍不能为 `epistemic-*` 生成factorized address。v0.623已设计width-local候选，但**尚未实现**。
- persistent packet copy 会跨tick保存，但当前没有 production `epistemic_payload_store.payload(...)` readback caller；**persistent storage ≠ queryable long-term reservoir**。
- production unified fact base现已切到86D；active epistemic组合仍exact **111D = 86D + 25D**。packet transport/storage/ingress实现未修改。
- ObjectiveItem source event address只作为ID+tick structural sidecar进入existing Shared Recall；exact address命中时绕过cosine，任何miss/tick/owner/intersection错误均fail-close且不fallback。
- explicit legacy462 schema继续可构造/validate；old dirty WIP 永久不直接resume/rebase/merge。
- fresh Knowledge-ON science、variable-length packet、held-copy forwarding、multi-packet scheduler、source reputation/truth、Selection/V7 继续 HOLD。

## 3. 类型化任务进度树
- `[MAIN-EXP]`：v0.623 post-86D epistemic addressability design已完成；下一P0为mechanical preflight。
- `[BRANCH-EXP]`：无当前 promoted exploration；旧86D dirty implementation仅保留历史参考，禁止直接resume/merge。
- `[PARAM-EXP]`：当前无参数探索。
- `[EVOLVE-ENV]`：当前无环境语义变更。
- `[EVOLVE-SUBJECT]`：0.286.0已接受86D fact ABI、5-coordinate SHARE与exact item-source recall。
- `[ENGINEERING]`：SubjectVM runtime v29已实现，v28 missing exact-address fields按zero/-1兼容恢复。
- `[DOC-GOV]`：旧dirty implementation节点继续hard block；当前active authority为v0.623 design。

## 4. 当前验收状态
0.285.0 packet substrate与0.286.0 86D迁移均已shared accepted。v0.623不改变shared capability maturity：平铺25个epistemic leaves因token width扩展会把presence exposure从 **0.8%→0.408%** 而被拒绝；结构化候选保持epistemic root mass **20%**、presence **10%**、thought-token branch **10%**，24D时每token coordinate **1/240**，synthetic 48D时只在token subtree内变为 **1/480**。旧86D四个subtree内部条件分布不变。

## 5. 下一动作
唯一P0是 `PREFLIGHT_POST_86D_EPISTEMIC_HERITABLE_INPUT_ADDRESSABILITY`：zero-Simulation机械验证111D bijection、disabled exactness、root/token symmetry、synthetic width locality、draw-depth identity和flat-port resolution。通过后才可另做shared implementation admission。stored packet reservoir readback、fresh Knowledge-ON、Selection/V7继续HOLD；Knowledge-OFF long-horizon baseline可独立并行。
