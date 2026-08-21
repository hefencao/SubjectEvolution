# SUBJECT-NN-R1：有序认知 operation carrier 组件结论

状态：**COMPONENT SUPPORTED / FULL X→A→B CHAIN NOT CLAIMED**
工程版本：`0.200.0`

## 1. 关闭的具体断点

`SUBJECT-NN-R0` 已确认，legacy QE0/MS0 路径把图输出转成 `requested: bool`，并在 `requested=false` 时停止对应 cognition row。这个结构不能表达“低成本思考时 operation 通常持续、只按图产生的因果顺序逐个消费”的合同，也容易把 carrier silence 误读成 Goal 已完成。

R1 增加 default-off 的 `SubjectVMCognitionOperationBatch` 与匹配的 fixed-budget scheduler：

- 一次 graph activation 最多形成一条 row-aligned operation；
- successive activation 的实际产生/消费顺序记录为 `cognition_ordinal`，不再另设数值 priority、adapter `argmax` 或 winner；
- carrier 不含 `requested`、priority、stop、Goal、value 或 completion 字段；
- Shared Recall 只在自己的 consumer boundary 通过 `as_recall_request()` 适配既有 request ABI；
- operation silence 只让本轮 Shared Recall 不消费该 row，不阻止该实体继续获得剩余 fixed cognition budget；
- 正常终止记录为 `cognition_budget_exhausted` 与 world-boundary yield，`stopped_no_request=false`；
- ordinal 在进入 `uint8` carrier 前检查原始整数范围，拒绝回绕或非整数顺序。

这关闭的是 **ordered carrier / scheduler route**，不是 semantic solver。

## 2. 用 X/Y→A→B 例子逐步核对

| 验收步骤 | R1 后真实可用的部分 | 仍缺失的部分 |
|---|---|---|
| `Goal reproduction(X,Y)` 产生候选 | graph token 可作为 ordinal 1 operation 的连续 latent content | 没有 persistent Goal + candidate 的 bounded working set |
| `REPRODUCE` 因 `X.energy` 不足 | 下一 activation 仍会执行，不因 operation silence/no-request 被 scheduler 删除 | feasibility mask 前的 intent 与 coordinate-preserving residual 尚未回图 |
| residual recall 到 A 与 A—B | ordinal 1 operation 可先送 Shared Recall，recall evidence 可进入 ordinal 2 activation | 当前只消费一个 selected event；没有 A/A—B 多引用 working set |
| `candidate(target=A)` 预测不足 | ordinal 2 后可继续 ordinal 3，而不需要 stop/continue bit | operation 尚无 generic route、entity reference、Action target/argument 或 pre-mask prediction result |
| 再 recall/address B | 若图已经能产生相应 latent query，顺序可继续保存 | 图目前不能通过通用 entity/relation address 自主形成 B candidate |
| `candidate(target=B)` viable 后执行 | fixed budget 后仍由 ordinary policy/world boundary 接管 | viability/result ABI 与完整 candidate execution seam 未实现 |
| 训练后深链变浅 | ThoughtEvent ordinal 与 step-local credit owner 可作为后续 provenance 基础 | 没有完整 trajectory→depth-compression 的生产学习闭环 |

因此 R1 只保证“若后续图能形成这些 operation，它们不会再因 request bool/early-stop 丢失顺序”。它没有让网络已经知道 energy、A、B 或正确 candidate。

## 3. 实现边界

主要实现位于：

- `src/se/subject_vm/recall_request.py`：bounded operation carrier 与 Shared Recall consumer adapter；
- `src/se/subject_vm/activation.py`、`runtime.py`：activation ordinal 与最后一次 emitted operation；
- `src/se/runtime/subject_vm_activation.py`：所有 active rows 使用相同 fixed internal-step budget，trace 保存 consumed operation ordinals；
- `src/se/subject_vm/config.py`：ordered emission/scheduler schema 配对与 legacy carry 隔离；
- `tests/test_subject_vm_ordered_cognition_operation.py`：无 request/priority/stop 字段、ordinal 顺序/回绕、silent-row continuation、budget/world-yield 与 intermediate ThoughtEvent 回归。

首个 consumer 仍固定为 Shared Recall。R1 carrier 还没有 operation route/address，不能在 Recall、Prediction 与 Action candidate 之间通用分派；这属于后续 candidate/working-set seam，而不是本组件已经关闭的能力。

R1 也不建立跨 world tick 的独立 operation queue。budget 最后一次 activation 的 graph token 仍按既有 final ThoughtEvent/pending-metadata 路径提交；后续 tick 需由 retained graph/ThoughtEvent route 重建下一 operation。不得把 `last_emitted_cognition_operation` 当第二 memory。

## 4. 兼容与验证

- ordered schemas 默认关闭；旧 disabled config identity 不变；
- legacy `graph-token-shared-recall-request-emission-v1`、QE0/QC0/MS0/MR0/IT0 scheduling 分支未改语义；
- ordered schema 禁止 request control port/threshold，legacy carry 只接受 legacy request schema；
- focused component + QE0/QC0/MS0/IT0 回归：`27 passed`；
- shared-runtime 最终接受仍以相对 `eddb90ac` 的 bounded FULL `complete=true, passed=true` 为准。

## 5. 禁止外推

本结论不支持：entity/relation working set、partner-energy ingress、generic target binding、Action arguments、infeasible-intent residual、A/B autonomous selection、多证据 recall、Goal completion、深链压缩、value/Q/planner/Desire/topology。A/B、energy 与 reproduction 仍只是 observer 用来检查 owner 缺口的可读名称。
