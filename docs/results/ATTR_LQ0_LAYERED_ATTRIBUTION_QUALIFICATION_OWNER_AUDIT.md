# ATTR-LQ0 owner/source audit

## Observation

ATTR-LI0 0/4 的主要 causal-recall-cut failures发生在 learned ordinary/internal/combined alignment 已 exact-zero 时，旧 `24 pre + 24 post` 独立 physical probe仍跨过 `0.15` ceiling。ATTR-CI0随后以 same-trained-state + same-keyed-random paired learned-path ablation，在 fresh 73401..73404 中证明：zero learned path可得到逐 draw exact physical identity，而 intact learned path保留正向行为效应。

因此 LQ0 不需要 attribution substrate修复。剩余问题是：在使用可识别 physical control observer后，SG-44 early-vs-late **combined** distributed attribution是否重新达到其原始 source-level qualification语义。

## Owner inventory

- physical robbery world：复用 SG-38/SG-44；无变更。
- distributed credit owner：sampled-policy-decision eligibility → delayed feedback plasticity；无变更。
- internal cognition credit：ATTR-IE0；无变更。
- retained ordinary context / internal path：复用 LI0 study graph；无 shared owner。
- control physical observer：复用 ATTR-CI0 paired learned-path observer；无 runtime change。
- ordinary/internal depth sign：observer-only，不成为 selector或新的 credit owner。

## Diagnostic-only results

`73501`：23/24 cell gates通过；唯一失败为 `rest-contained / defense-causal / causal_combined_floor`。两种 recoding的 combined reweight与 paired physical reweight均强正；所有 paired control isolation gate通过。

`73502`：24/24 cell gates通过；两种 recoding的 combined / paired physical reweight均正，所有 recall/value/write/internal controls通过。

这两条只证明 frozen design可执行并呈现 SG-44 已知的 source-level absolute-floor方差；不作为 formal development evidence，不用于调整 `0.25`。

## Aggregation rationale

SG-44 的原正式合同是 8 fresh sources中至少7个 qualified，而不是要求8/8。LQ0恢复同一 source-level aggregation：每个 qualified source内部所有 cell gates仍必须通过，最终要求 `>=7/8`。这不是后验降低 cell threshold。

## No new mechanism

`new_mechanism=false`。本门不增加 selector、memory、Q/value/planner、ObjectiveEvent、topology或 shared runtime route。
