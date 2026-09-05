# SubjectEvolution 当前项目状态
版本：**0.284.0**

当前机器状态唯一入口是 `state/governance_manifest.json` 与 canonical registries；本文件只保留当前执行摘要。

## 1. 当前主任务
v0.617 已完成 packet/epistemic shared implementation admission：**17/17 source facts + 8/8 admission contracts PASS**，Simulation=0、shared source=0。下一唯一 P0 正式进入独立 `0.285.0` default-off engineering epoch，不再继续设计循环。

## 2. 已准入的shared slice
`IMPLEMENT_UNIFIED_SUBJECT_GRAPH_KNOWLEDGE_THOUGHT_TOKEN_PACKET_EPISTEMIC_SUBSTRATE`

冻结范围：
- 新exclusive `dynamic-knowledge-epistemic-v1`；legacy transfer/learning/K3/latent/working-memory/sparse/candidate/45D bus不能同开。
- `KnowledgeConfig.epistemic_packet` default-off；24D/clip=8/64-byte wire从schema与SubjectVM trace推导，不重复配置。
- packet opaque sidecar进入**现有** `InformationSystem.emit_direct → PendingMessageBatch → _receive_direct_events` physical transaction；禁止第二packet queue。
- sender packet cost在existing signal/target/projection cost之后，失败不回滚ordinary SIGNAL。
- receiver helper在physical delivery之后、任何knowledge routing/policy-energy snapshot之前执行；CPU/GPU共用host authority，GPU debit后显式同步energy。
- v1使用同一 `KnowledgeArena`作为logical copy/capacity/maintenance/forget owner；epistemic schema下`content_id`指向receiver-local `ThoughtTokenPayloadStore`，legacy `KnowledgeObservationPlan`保持empty。
- receiver-local payload可物理dedup，但model capacity/maintenance仍按每copy **64 bytes**收费，不在本epoch引入dedup经济折扣。
- SubjectVM新增独立feature-gated **25D presence+24D token suffix**；`build_objective_input_ports()`语义保持纯fact/structural。
- v1每receiver每tick即时graph ingress最多1个canonical physically accepted packet；更多accepted packet可存储，但multi-packet external evidence scheduler defer。
- KnowledgeSystem新payload store通过显式snapshot字段+missing-field empty default兼容旧checkpoint；旧PendingMessageBatch缺packet字段视为no-packet。

## 3. 86D WIP继续暂停
v0.617明确否决packet与旧86D migration同epoch。原dirty branch继续不rebase、不merge、不复制。packet substrate FULL接受后，再从新canonical main拆取fact-only Objective-Fact、item-source exact provenance和5-coordinate SHARE actuator；epistemic suffix永远不属于fact vocabulary。

## 4. 下一工程验收
shared implementation将推进版本 `0.284.0 → 0.285.0`。先做focused config/transport/sender/receiver/storage/SubjectVM/checkpoint/CPU-GPU contracts；因为会修改shared runtime/config/checkpoint/input-width，最终必须跑一次bounded FULL。FULL只证明工程兼容，不是科学证据，不启动fresh Knowledge-ON Simulation。

## 5. 继续HOLD
Knowledge-ON science、variable-length packet、arbitrary held-copy forwarding、多packet external evidence scheduler、source reputation/truth、86D merge、Selection/V7全部不属于当前engineering epoch。
