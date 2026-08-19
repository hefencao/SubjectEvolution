# PRED-IT0 intermediate microstep ThoughtEvent persistence — authoritative development result

状态：**DEVELOPMENT_SUPPORTED 4/4（compatibility-corrected authority）**。

canonical target：`c6b87b9f1e5bbdcc90176c24124f19aec95642b2ea812f5a4dca96a1f0f595f2`；authoritative preregistration source：`e4e3a4b835eff6df545a2ecc68e867fae5108966`；fresh formal seeds=`72401..72404`。`721xx` 与 `723xx` 全部 diagnostic-only。首轮 `722xx` scientific gates 4/4，但因 post-freeze FULL 暴露 TA-01 byte-pinned observer source incompatibility而 superseded；其 target/raw/report 原样保存在 `superseded_722/`，不是本结果的 authority。

## Compatibility correction

历史 TA-01 target 固定 `src/se/subject_vm/thought_event_causal_ancestry.py` 的 v1 bytes。PRED-IT0 不修改该历史 target，也不放宽 verifier：v1 文件恢复并保持 frozen SHA exact；当前支持 `cognition_ordinal` 的 resolver 位于 `thought_event_causal_ancestry_v2.py`，`se.subject_vm` 当前导出 v2。compatibility diagnostic `72301..72304` 4/4 supported，TA-01 target 8/8 source identity unchanged/exact。

## Fresh 724xx result

四个 fresh seed 全部 `SUPPORTED`，independent raw-only assessor 4/4 all-gates。总计 64 rows：

- 64/64 intact rows 在同一 world tick 物化 ordinal=1 的 internal ThoughtEvent `I0`；
- 64/64 `I0` parent 是实际 graph causal ingress 的 historical failure event E10；
- final ordinary ThoughtEvent 保持原 physical event ID、ordinal=255，并在 active final recall ingress 时以 `[I0,E9]` 为直接 parents；
- 64/64 final ancestry 无 missing retained parent；
- selector-only control 中 E9 虽被 selector 看到但没有进入 graph，伪 causal parent 为 0/64；
- persistence-cut 执行 cognition 但不物化 internal event；
- MR0 mixed-request 中 requesting rows 32/32 物化、stopped rows 0/32；
- next-tick latest 64/64 返回 final ordinal=255，而不是 reserved-domain internal ID；
- internal eligibility / feedback-plasticity writes 仍为 zero。

ThoughtEvent bounded ring eviction 会保护 retained child 所引用的 retained causal ancestors；若容量无法保留 active DAG，则 fail closed，而不是静默截断 ancestry。

## Qualified claim

> 已资格化的 bounded microstep intermediate activation 可以在同一个 existing ThoughtEvent arena 中形成独立、same-world-tick 有序的 ThoughtEvent DAG 节点；最终 ordinary Action ThoughtEvent 可沿 actual graph causal ingress / retained internal state 回溯多跳 cognition，而无需 synthetic ObjectiveEvent 或第二 memory owner。

## Not qualified

- learned attribution / credit assignment correctness；
- internal ThoughtEvent 的长期价值、保留策略或 semantic cognition-depth label；
- learned microstep use/stop；
- goal/value/Q/planner/rollout/world-model；
- selector-only history automatically being causal；
- topology mutation / `TOPO-T0`。

下一 review 应转向**existing attribution/learning owners 如何使用 internal DAG**，而不是继续增加 persistence substrate。
