# PRED-QC0 cross-tick Shared Recall request carry — owner/source audit

状态：**OWNER/SOURCE AUDIT — NEW ROUTE ADMISSION JUSTIFIED / MICROSTEP NOT ADMITTED**。

## Observation

PRED-QE0 已资格化 activation-end graph-produced token → ephemeral Shared Recall Request emission，但 ordinary production runtime 没有 consumer/persistence：`last_emitted_thought_event_recall_request` 只留在 runtime 最近值/实验审计中，`Simulation` 下一 tick 不会自动把它送回 Shared Recall。因此“等下一 world tick 再消费”在 QE0 后还不是已有能力，不能拿一个不存在的 alternative 去比较 microstep。

同时 source timing audit 明确：普通 `Simulation.step()` 在 SubjectVM activation 前已经执行 resource metabolism、object-process/environment update；activation 后立即继续 ordinary policy sampling、prediction commitment、intent/conflict resolution 与 world commit。历史治理还明确未采用 `NO_ACTION` / confidence gate，低代价/低扰动 Action 只是曾被搁置的独立议题。因此 ordinary next-tick cognition 与 frozen-world cognition **因果上不等价**：二者之间已经隔着真实 world tick / Action / environment transition。

该时序事实本身仍不能证明 bounded cognitive microstep 必要。首先必须把 next-tick carry alternative 以最小 existing-owner route 实现并资格化；之后再选择一个确实要求“第一次物理 Action 前完成多跳 recall”的 task 做 timing/depth review。

## Existing owners

已有能力足以组成 transport，不需要新的 memory/query network：

- QE0：activation-end emitted `SubjectVMThoughtEventRecallRequest`；
- LRQ0：Shared ThoughtEvent owner 消费 ordinary latent-token request；
- ThoughtEvent arena：event identity + strict-prior selection；
- entity/subject owner identity：可在 compaction/row move 后重新对齐 request owner；
- runtime checkpoint/clone：可保存 bounded runtime transport state。

真实缺口只是 **one-shot next-activation transport**。

## Self-recall hazard

QE0 activation-end token随后会在当前 objective-event commit 中成为新的 ThoughtEvent。下一 tick emitted query 的 latent coordinates 来自这个 token 自身；若 selector只按 normal strict-prior + cosine/tie-break 工作，这个刚提交、最年轻且常常 exact-match 的 source event 会吞掉 carry request，产生 trivial immediate self-recall。

因此 cross-tick carry 必须带 **source-event exclusion**，而不是为了 assay 加 special target selector：

```text
activation N emits request
→ ObjectiveEvent N commits source ThoughtEvent E_source
→ carry {owner identity, request, E_source}
→ activation N+1 Shared Recall
→ exclude E_source from ordinary candidate set
→ normal LRQ0 cosine/tie-break over remaining strict-prior memories
```

exclusion 只排除这一个 transport source event；不提供 target id、reward、value、goal/failure label 或 ranking oracle。

## Admitted minimal mechanism

PRED-QC0 只准入 default-off `owner-matched-next-activation-recall-request-carry-v1`：

- age frozen at exactly one world tick;
- one-shot consumption;
- owner remap by `entity_id + subject_id`, not raw row;
- source-event exclusion mandatory;
- checkpoint/clone preserve pending carry;
- old runtime v21 and earlier restore with empty carry, never fabricate pending query;
- ordinary `subject_vm_action_potentials()` consumes carry before current activation and passes it to the existing `SubjectVMRuntime.activate(... thought_event_recall_request=...)`;
- Shared Recall remains the only selector/memory owner.

This transport is **not** a cognitive scheduler. It advances no extra graph activation inside the current world tick and does not freeze world state.

## A–E explanation status at admission

- **A_signal_exposure_insufficient — OPEN / not tested.** Transport qualification does not test learning/exposure needed to emit useful requests naturally.
- **B_owner_missing — CANDIDATE / directly addressed.** No production consumer existed for QE0 emitted request; minimal existing-owner transport composes emitter with LRQ0.
- **C_value_system_absent — OPEN / not tested.** Carry and source exclusion are value-neutral.
- **D_selection_pressure_insufficient — OPEN / not tested.** No evolutionary/training claim.
- **E_task_not_identifiable — IDENTIFIABLE.** carry-cut, no-source-exclusion self-loop control, owner mismatch, expiry and request identity make the transport route separately testable.

## Stop boundary

Stop PRED-QC0 if qualification requires:

- a planner/Q/action-value/reward owner;
- a semantic goal/failure ontology;
- branch-local recall memory/network;
- a new world/no-action mode;
- multiple internal activations or a cognitive scheduler;
- topology mutation / `TOPO-T0`.

A positive QC0 result qualifies next-world-tick carry only. It does **not** imply that next-tick is sufficient for pre-action deep reasoning, and it does **not** by itself admit microsteps.
