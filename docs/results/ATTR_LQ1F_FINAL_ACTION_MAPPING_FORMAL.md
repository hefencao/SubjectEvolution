# ATTR-LQ1F final Action mapping layered-attribution formal result

状态：**FORMAL NOT_SUPPORTED — 6/8（frozen negative）**。

canonical target：`ee5391e13017864468b3ee5d3e06416c35492f9b9d96bdb6e8cfd2f95ebab993`；fresh formal seeds=`73801..73808`；冻结要求 `>=7/8`。canonical assembly 与独立 raw-only assessor 均为 `6/8`，逐 seed 一致，因此不得将 development `7/8` 晋升为正式能力。

## Frozen result

Qualified：`73801, 73803, 73804, 73805, 73807, 73808`。

Failed：

- `73802`：只失败 `signal-contained | defense-causal | other_stage_cut_preserves`；其 intact learned-credit reweight 与 final-policy mapping reweight仍为正，不是 mapping owner failure。
- `73806`：只在 `rest-contained` 失败两个跨 world stage-discrimination gates：
  - combined learned-credit reweight=`-0.05647437274456024`；
  - final-policy learned-margin reweight=`-0.22589778900146484`。

73806 的四个 world×recoding per-world causal path、paired physical causality、recall/value/write exact controls、mapping additivity、both-cut zero 与 full-policy sum identity均通过。其 `rest-contained` ordinary reweight=`-0.16527368128299713`，internal reweight=`+0.10879930853843689`；即 ordinary retained path 的反向相对重排压过 internal transient path 的正向重排。

LQ0/BM0 已证明 finite 24-draw Bernoulli cross-world magnitude ranking 不能承担必要能力门；LQ1F 因此使用 direct final-policy mapping gate。73806 仍在这个连续 mapping gate 上失败，所以本次 formal negative **不是旧 observer 噪声回归**。

## Claim boundary

本结果只否定以下更强 refinement 的正式资格：

> 在 LQ1 retained-ordinary-context + internal-microstep study wiring 下，early/late learned credit 及其 final sampled-policy learned margin 能跨 source 稳定按 causal world 重排并达到 >=7/8。

它不撤销：

- SG-44 controlled-value physical distributed ThoughtEvent attribution `7/8` formal；
- SG-57 bounded evolved-value attribution integration formal；
- PRED-IT0 same-arena intermediate ThoughtEvent DAG representation；
- ATTR-IE0 deeper internal cognition participation in existing local eligibility / delayed feedback credit；
- ATTR-CI0 paired same-trained-state physical control observer。

ATTR-LQ1 development `7/8` 保留为 development evidence，但 formal confirmation failed，不能晋升为正式 capability。

## Prohibited rescue

不得通过降低 `0.25` floor、增加 episodes/seeds/probe draws、替换 failed sources、重评分 738xx、恢复 LQ0 Bernoulli reweight gate、手设 temporal mix/decay、latest/terminal selector或新增 selected-locus attribution owner来救 LQ1F。
