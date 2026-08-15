# SG-41 feedback-count inverse-sqrt step normalization formal

状态：`NOT-QUALIFIED-INVERSE-SQRT-FEEDBACK-COUNT-STEP-NORMALIZATION-COMPONENT`。

## Formal identity

- 192/192 records complete；8 independent source × 2 physical causal world × 2 custody recoding × 6 arms；
- target SHA-256：`d2fc4811c4db36523ed28926f15af25a6456389dab623116d6656ad68d5f439c`；
- authority assembler 对用户上传 records 独立重组后 `execution / formal_report / formal_assessment` 三份均 byte-exact；
- qualified source：`3/8`，低于冻结 `7/8`。

## 失败结构

SG-41 不是“inverse-sqrt 完全无效”。同一 formal source 内，四个核心 SG-38 指标的 combination pass 从 fixed-step 的 `7/32` 提升到 inverse-sqrt 的 `26/32`；能在四个 physical combination 同时过核心门的 source 从 `0/8` 提升到 `3/8`。

paired mean：

- `|noncausal edge|`：`0.234592 → 0.065246`；
- `|noncausal physical gain|`：`0.343750 → 0.122396`；
- causal edge：`0.609574 → 0.321791`；
- causal physical gain：`0.468750 → 0.404948`。

正式 normalized path 32个 combination 中，失败只出现：

- `noncausal_physical_gain_bounded`：`6/32`；
- `attribution_margin`：`4/32`；
- `causal_physical_gain`：`1/32`；
- `noncausal_recall_cut_preserves_gain`：`1/32`。

其余 physical ground truth、Thought ancestry、pre-delayed carrier isolation、causal edge floor、causal/noncausal recall specificity、zero-value、write-cut、selector shortcut与ordinary physical manifestation controls保持健康。

## 合法解释

`1/sqrt(feedback_count)` 显著降低 fixed-step 随机游走，但不具备冻结的跨-source充分性，且同时显著压低 causal learned edge。**因此 SG-41 不授权 shared runtime step normalization。**

下一 component 不根据6个失败 combination 调 SG-38 threshold，也不增加 causal selector。SG-41 的 `alpha_n ∝ n^-1/2` 位于随机逼近的平方和边界：`sum alpha_n^2` 对应 harmonic series；SG-41 development 的 `1/n` endpoint 又已证明有限192-episode下 causal edge衰减过强。下一 development只允许测试理论内部点 `alpha_n ∝ n^-3/4`：仍只读全局 feedback count、无 stage/Action/loss/ThoughtEvent/causal truth；若内部点仍无法同时保留 causal floor并稳定压住 noncausal spillover，才授权转向更结构性的 eligibility competition / symmetric learned-delta stabilization。
