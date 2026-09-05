# SubjectEvolution 当前项目状态
版本：**0.284.0**

当前机器状态唯一入口是 `state/governance_manifest.json` 与 canonical registries；本文件只保留当前执行摘要。实验树按 manifest `experiment_tree_navigation` 恢复。

## 1. 当前主任务
v0.614 已完成 unified Knowledge owner audit；v0.615 进一步把三个开放 seam 收敛成一个可机械实现的第一 natural slice：**SubjectVM 自己产生当前 cognition content，physical SignalEvent 唯一负责 delivery，KnowledgeArena 负责 receiver copy/lifecycle，Subject Graph 只接收 epistemic token evidence。** 当前唯一 P0 是 study-local packet/ingress mechanical preflight。

## 2. v0.615 决定了什么
- study-local source facts **7/7**、design tests **5/5 PASS**；canonical design SHA `38acbf824aafd3086bda9de1f1bae751367856233ae31b3905a6915f0d9c57de`；Simulation=0、shared runtime/config=0。
- 第一 natural sender 不再由 runtime 从 held copies 随机挑内容：只有 exact SubjectVM-owned、最终 resolved SIGNAL 且 current ThoughtToken `emitted=true` 时，冻结同一 row 的 current graph-produced ThoughtToken。
- canonical Action event ID 与最终 committed ThoughtEvent event ID 是同一身份，因此 packet provenance 可在 action seam 冻结，不需要事后相似度/最近事件选择。
- production ThoughtToken 为 **24D、clip=8**；v1 采用 deterministic int16 symmetric quantization，payload 48 bytes，加 `source_subject_id:uint64 + source_action_event_id:uint64` 16-byte header，固定 **64-byte wire packet**。`content_id` 不上 wire。
- `SignalEvent` 唯一拥有 sender/receiver/event/delay/detection/event-capacity；packet只拥有 encoded payload、wire bytes、payload damage、source thought provenance。packet失败不得取消 ordinary signal，physical event缺失则packet不可能到达。
- receiver继续复用 `KnowledgeArena` copy/capacity/maintenance/eviction；generic payload在真实receipt之后才能建立receiver-local content/dedup，sender/global catalog ID不能远程dereference。
- Subject Graph ingress固定为一个可重复使用的 **25D = presence + 24D ThoughtToken** block，宽度不乘 `knowledge_attention_slots`；多packet以后按bounded cognition/evidence steps重复使用同一block。
- received token是 epistemic evidence，不是 Objective-Fact truth；transport confidence也不是truth/value。legacy exact-context verifier仅继续服务legacy local-outcome knowledge。

## 3. 暂停86D WIP的新边界
v0.606 的 fact-only Objective-Fact ingress、exact item-source provenance和5-coordinate SHARE actuator repair仍可复用；但 transferred KnowledgeEvidence 必须走独立 feature-gated epistemic block。旧dirty implementation保持暂停，不能整体accept。其新 resume gate 是 packet/ingress mechanical preflight完成后再决定 split/adapt。

## 4. 下一唯一 P0
`PREFLIGHT_UNIFIED_SUBJECT_GRAPH_KNOWLEDGE_THOUGHT_TOKEN_PACKET_EPISTEMIC_INGRESS`

仍是 **zero-Simulation / study-local mechanical preflight**，不改 shared runtime。必须验证：
1. exact SubjectVM-owned SIGNAL ↔ pending ThoughtToken source snapshot 与 mixed-owner fail-close；
2. 24D float↔int16 codec误差界、固定64-byte whole-packet accounting；
3. physical event missing ⇒ packet impossible，packet damage不改变delivery identity；
4. sender/receiver byte budget、energy cost、attention admission与ordinary signal语义正交；
5. receipt-before-dedup、no remote catalog teleport；
6. 25D ingress宽度对attention slot数不扩张；
7. delayed packet checkpoint/clone/source-death/remap identity；
8. disabled path zero packet state/draw/cost。

## 5. 仍然禁止外推
v0.615 不授权 shared implementation、variable-length packet、arbitrary held-copy forwarding、source reputation/truth oracle、Knowledge-ON ecology、long-term external-evidence recall、owner behavioral semantics、fitness/Selection或V7。Knowledge-OFF继续只作后续ablation，不是Knowledge-ON资格前置。

## 6. validation governance
本单元不改 shared runtime；最终 authority 使用 `PARAMETER` + study-local design tests，并在 canonical state变化后运行一次 governance check。不得机械重复上一工程单元的 FULL。
