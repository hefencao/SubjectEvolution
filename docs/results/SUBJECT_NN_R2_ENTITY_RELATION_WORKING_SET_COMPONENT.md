# SUBJECT-NN-R2：实体/关系 working-set 组件结论

状态：**COMPONENT SUPPORTED / FULL X→A→B CHAIN NOT CLAIMED**

工程版本：`0.201.0`

## 1. 关闭的具体断点

R2 增加 default-off 的 `objective-entity-relation-working-set-input-ports-v1`。它让 ordinary observation 与显式 provenance route 中已经存在的实体/关系结构，能以有界、无预设价值的方式进入统一 Subject Graph：

- slot `0` 固定绑定当前 owner/self；其余 entity slot 保存 stable entity/subject identity sidecar；
- graph 只读取 `present`、`observed-current`、`objective-fact-present`、`energy-ratio`、`retained-reference`、`staleness-fraction`，stable `uint64` identity 不进入 float neural features；
- relation slot 保存 immutable event provenance 与 source/target entity-slot one-hot，不标注 friend/enemy/trust/value；
- current partner identity 与 energy 由最终 perception mask 一起进入 CPU/GPU observation；被 mask 的 identity 与 fact 同时归零；
- recalled/provenance-resolved entity 可只写 identity，不伪造 current observation 或 energy fact；显式 ordinary relation provenance 只有在两个 endpoint 已存在时才写入；
- graph operation 只有在对应结构 token ports **恰好一个为正**时才解析 entity/relation reference；多激活 fail closed，不做 `argmax`、ranking 或 adapter winner；
- 同一个 immutable working-set view 在一个 world tick 的 initial activation 与全部 ordered cognition microstep 间复用，operation 的先后仍只由 `cognition_ordinal` / graph emission order 决定。

working set 具有固定容量、retention、deterministic eviction、duplicate suppression、death/subject-remap 清理、relation endpoint invalidation、birth/death/compaction、checkpoint/restore/clone 与 diagnostics。全局配置只要求 `entity_reference_capacity >= policy.partner_samples + 1`，允许在 self 与 current partner samples 之外保留额外 recalled entity slot。

## 2. 用 X/Y→A→B 例子核对

| 验收步骤 | R2 后真实可用的部分 | 仍缺失的部分 |
|---|---|---|
| `X.energy insufficient` | self 与 current sampled partner 的 objective energy fact 可进入图；identity 与 fact-present 分离 | `REPRODUCE(X,Y)` 尚未在 feasibility mask 前返回 residual，Goal/residual 尚未并存 |
| recall/address A | A identity 可作为 retained reference；若 A 当前可见则其 energy fact 同 slot 暴露 | Shared Recall selection 尚未自动把 selected event 的 entity provenance 写入 working set |
| 保留 `A—B` | 显式 ordinary event provenance 可把 A/B endpoint 写成 relation slot；B 即使不是 current partner 也可仅以 identity slot 存在 | 当前没有从 recalled ThoughtEvent 自动解析并提交 A—B endpoint 的 production route；一次 recall 仍只返回一个 event |
| `candidate(target=A)` / `candidate(target=B)` | graph operation 可通过结构输出引用 A 或 B slot，permutation 后 stable endpoint 跟随 slot 变化 | operation 尚无 `Action + target + arguments` candidate consumer，不能执行或比较 A/B candidate |
| A 不足后再找 B | ordinal 顺序、A/B identity、current/retained/fact-present 区分可供后续图使用 | 没有 pre-mask prediction/result residual 回流，也没有 autonomous A→B solving 证据 |
| 训练后深链变浅 | bounded references 可让后来 B/relation context 在浅路径中重新可寻址 | trajectory credit 与 cognition-depth compression 尚未实现或资格化 |

因此 R2 只关闭“图没有中立实体/关系地址与 partner fact ingress”这一组件缺口。测试中的 A/B 只验证 permutation、lifecycle、fact-presence 与 reference binding；测试代码可以构造某个 graph emission 来检查 adapter，但 runtime 不获得 `correct_target=B`。

## 3. 兼容与验证

- legacy input schema 仍严格为 16D；新动态宽度只在 opt-in schema 生效，并进入 activation、storage validation 与 birth topology mutation；
- ThoughtEvent address key 继续只保存原 16D objective ingress，冻结 recall address schema 不变；
- runtime checkpoint schema 升为 `v23`；旧 schema 在显式启用新 component 时只做 compatibility-empty rebuild，当前 schema 缺少 working-set payload 会 fail closed；
- CPU/GPU observation parity 新增 masked stable partner identity；GPU transfer accounting 计入该 sidecar；
- component tests 覆盖 identity-only B、非当前 partner 的 A—B endpoint、entity/relation permutation、availability reversal、ambiguous structural emission、expiry/remap/eviction、snapshot/restore 与 dynamic-ingress microstep reuse；
- 最终接受仍以相对 `9460b58b` 的 bounded FULL `complete=true, passed=true` 为准。

## 4. 禁止外推

本结论不支持：persistent Goal + residual 并存、generic operation routing、自动 recall→working-set ingestion、`Action + target + bounded arguments`、pre-mask candidate prediction、A insufficient→B viable 自主求解、多证据 recall、trajectory credit、深链压缩、value/Q/planner/Desire/topology。
