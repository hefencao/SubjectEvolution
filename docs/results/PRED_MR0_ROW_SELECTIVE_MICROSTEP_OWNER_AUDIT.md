# PRED-MR0 row-selective microstep execution — owner/source audit

状态：**OWNER/SOURCE AUDIT + IMPLEMENTATION ADMITTED / FORMAL NOT RUN**。

## 未解释观察

PRED-MS0 已资格化 bounded same-world-tick cognitive microstep，但当前 scheduler 是 batch-global：只要 active population 中任一 row 在 activation-end 发出 QE0 request，下一 internal activation 就对整个 `active` rows 再执行一次 Subject Graph。没有 request 的主体也被迫重复前向并改变 retained `node_state`。

该观察有两个直接后果：

1. microstep 计算成本按 active population 放大，而不是按实际 requesting subjects；
2. 若随后持久化 intermediate ThoughtEvent，会把 batch 调度副作用错误写成未请求主体的认知历史。

这不是缺新的认知 owner，而是 MS0 scheduler 的 row-selection / pending-metadata merge 缺口。

## Existing owner inventory

已有 owner 足够：

- QE0 emitted `SubjectVMThoughtEventRecallRequest` 已有逐 row `requested` mask；
- `SubjectVMRuntime.activate(rows=...)` 已支持任意 active-row subset；
- SubjectVM pending ThoughtEvent token / recall lineage / policy causal trace 已有清晰 transient ownership；
- QC0 carry 已有 entity+subject owner remap，可在 budget exhaustion 后继续处理 subset；
- ordinary ObjectiveEvent / ThoughtEvent commit 仍应只消费每个主体最终一次 activation 的 pending metadata。

因此不需要 planner、branch-local memory、第二套 graph executor、value/Q 或 topology owner。

## 最小实现

PRED-MR0 只把 MS0 internal execution 改为 row-selective：

1. ordinary initial activation 仍运行全部 active rows；
2. 仅 `requested=true` rows 进入下一 internal activation；
3. 已停止 rows 的当前 action potentials 与 pending activation metadata 冻结；
4. continuing rows 运行 existing `runtime.activate(rows=subset, internal_microstep=True)`；
5. 不同停止深度的 final pending metadata 按原 active-row 顺序合并，再交给 existing ordinary commit；
6. budget exhaustion 时，只有仍 requested 的 subset 进入 QC0 carry；
7. 新增 `extra_activation_row_count` / `executed_rows_by_step` 作确定性计算成本审计。

`SubjectVMPendingActivationMetadata` 只是 scheduler transient plumbing，不序列化、不继承、不成为 memory/value owner。

## Diagnostic evidence

`71901..71904` 全部 diagnostic-only；4/4 supported，每个 seed 19/19 gates。固定 16 rows，在 request density 4/8/16 三档：

- extra activation row count 精确为 4/8/16；
- requesting rows 到达 frozen target；
- stopped rows 保持 initial parent；
- stopped rows action potentials 与 pending ThoughtEvent token 对 microstep-disabled control byte-exact；
- same tick 且 internal learning writes 为零。

未据 diagnostic 调整 budget、stop、carry 或 query geometry。

## Admission boundary

可准入的 claim 只有：**已经资格化的 MS0 microstep 可以按 requesting row 选择性执行，使额外 activation 成本随请求主体数而不是整个 active batch 增长，同时保持未请求主体 final state/metadata 与 disabled control exact。**

不在本门内：

- 新认知深度或更强 solver 能力；
- learned request/stop policy；
- intermediate ThoughtEvent persistence/attribution；
- cognitive physical/energy cost；
- planner/Q/value/world-model；
- topology mutation / `TOPO-T0`。
