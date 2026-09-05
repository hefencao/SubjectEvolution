# SubjectEvolution 当前项目状态
版本：**0.284.0**

当前机器状态唯一入口是 `state/governance_manifest.json` 与 canonical registries；本文件只保留当前执行摘要。实验树按 manifest `experiment_tree_navigation` 恢复。

## 1. 当前主任务
v0.615 冻结了第一 natural Knowledge packet ABI；v0.616 已把它推进到 **study-local mechanical qualification**。当前没有新的科学 owner 缺口：current SubjectVM cognition、physical SignalEvent、receiver storage/copy 与epistemic graph ingress已经能形成一条机械闭环。下一唯一 P0 是 shared implementation admission review，而不是直接写 runtime。

## 2. v0.616 机械结果
- source facts **12/12 PASS**，mechanical contracts **12/12 PASS**；canonical preflight SHA `d9ec757d22d6df04f56f7a18bbb96b9f2ce67331cda7ebb0733f1a96523ee766`；Simulation=0、shared runtime/config=0。
- exact sender使用现有 ActionIntent controller provenance：SIGNAL、owner entity/subject exact、BODY、single contributor weight=1、无heuristic/autonomy；mixed/替换/错owner均fail-close，ordinary signal保留。
- codec保持24D clip=8 → 48-byte int16 payload + 16-byte source provenance = **64-byte packet**；无content ID远程dereference。
- physical delivered SignalEvent是packet到达的必要条件；packet缺physical event直接reject，packet/energy/budget failure均不删除ordinary delivered signal。
- packet damage namespace冻结为 `Stream.KNOWLEDGE_DAMAGE(93) / phase=194 / physical event ID × payload-byte index`；相同event但不同payload得到相同damage位置，证明selector content-neutral；disabled时0 draw。
- receiver按physical event ID canonical whole-packet admission；attention、byte budget、energy彼此独立，127-byte预算不能partial接收第二个64-byte packet。
- dedup严格发生在receipt之后；同payload不同source可共享receiver-local payload bytes，但保留不同copy provenance。
- epistemic ingress始终是 `N × 25D` repeated blocks，而不是 `1 × (N×25)` 扩词表。
- existing `InformationSystem` pending queue本就由完整 Simulation checkpoint/restore/clone deepcopy，因此 packet sidecar应进入同一physical transaction；study-local delayed clone/restore保持event/source/action/receiver/tick/payload exact，且不需要source row重新lookup。

## 3. 暂停86D WIP
v0.606 fact-only Objective-Fact、item-source exact recall、5-coordinate actuator repair仍保留为可复用候选；v0.616只证明独立packet/epistemic机制可实现，并没有决定shared schema composition。旧dirty branch继续不动，其resume gate推进到下一 shared implementation admission review。

## 4. 下一唯一 P0
`REVIEW_UNIFIED_SUBJECT_GRAPH_KNOWLEDGE_THOUGHT_TOKEN_PACKET_SHARED_IMPLEMENTATION_ADMISSION`

下一单元仍是 **zero-Simulation / source-first review**，不改shared runtime。必须冻结：
1. default-off shared config/schema与disabled exact parity；
2. packet sidecar并入 `InformationSystem` pending physical transaction 的ABI；
3. damage namespace CPU/GPU exactness；
4. receiver generic payload store ↔ `KnowledgeArena` copy join；
5. reusable25D epistemic ingress schema/sidecars；
6. checkpoint schema advance、legacy restore/fail-close、clone/compaction/device sync；
7. v0.606 86D WIP是同epoch适配还是拆成独立engineering epoch；
8. focused + bounded FULL acceptance scope；
9. 是否正式准入shared implementation。

## 5. 仍然禁止外推
v0.616 不等于shared implementation，更不等于有用knowledge已经自然传播。variable-length packet、held-copy direct forwarding、long-term external-evidence recall、source reputation/truth oracle、Knowledge-ON ecology、owner behavioral semantics、fitness/Selection/V7全部继续HOLD。

## 6. validation governance
本单元仅新增study-local preflight、docs与machine state；最终 authority使用 `PARAMETER` + `test_preflight.py`，canonical state变化后运行一次governance。不得跑FULL。
