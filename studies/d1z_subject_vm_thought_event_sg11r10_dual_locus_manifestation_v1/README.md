# SG-11R10：双层 ThoughtEvent 延迟归因显化

本实验直接回答 SG-11 原始显化问题：同一个普通世界延迟 consequence 是否会因为真实物理因果结构不同，而回到思维链中较早或较晚的真实 ThoughtEvent，并且被选中的层位是否对应可观测的普通 policy Action。

它不再使用 SG-11B/C/D 的 event-ID 奇偶 target、人工 101/102、固定 target→actuator 映射或 synthetic causal-state token。

## 双因果世界

- `exposure-causal`：早期 ThoughtEvent 通过普通 policy 产生 `REST/SIGNAL`，普通 OA1 从 FREE 建立 contained/exposed。后期 ThoughtEvent 重复同一状态，因此 OA1 为普通 no-state-change；下一 tick OI1 consequence 必须由 A7 回到**早期** effect/ThoughtEvent。
- `defense-causal`：早期行为相同，但后期前固定执行一次与 cue 无关的 physical release；后期 ThoughtEvent 再通过普通 policy/OA1 重建 custody，因此 A7 必须回到**后期** effect/ThoughtEvent。

两种世界只有固定 physical release 是否出现这一差别。release 不读取 cue、Action、outcome、fitness，也不建立 endogenous effect candidate。

## 对照

- `intact-chain`
- `selected-stage-cut`：只在由物理世界预先决定的 causal stage 暂停一次 recall ingress；不改变 policy RNG clock。
- `zero-content-equal-cost`
- `no-thought-no-cost`

## 解释边界

若通过，只资格化 `ThoughtEvent chain → ordinary Action/OA1 → delayed OI1 consequence → A6/A7 → early/late real ThoughtEvent locus` 的双层行为显化。它仍不资格化 credit propagation/write、credit sign/magnitude、reward/value、causal knowledge learning、RL、遗传或催化选择。

## 正式结果

同一冻结 target 正式 8-source 全部通过（7 个 gate 均 8/8，ordinary contested-access source fingerprint 8/8 唯一）。`exposure-causal` 的 A7 delayed binding 稳定落到 early ThoughtEvent（latest ancestry depth 4）；`defense-causal` 稳定落到 late ThoughtEvent（depth 2）。selected-stage recall cut 使被选层位的 paired cue→ordinary Action 显化坍缩；zero-content 保留 ThoughtEvent DAG/计算成本但消除内容→Action 因果；no-thought 保留 ordinary Action/OA1/OI1/A7 binding 而 ThoughtEvent locus resolution fail-closed。

`--max-workers 8` 与 `4` 去除 execution metadata 后 scientific payload 逐字段完全一致，canonical scientific SHA-256 为 `ae2d70a5a61417a7e4c5d612f340dbc35f00bd63ffdccb5ac87f4892b670c695`。本结果只关闭 thought-chain→attribution-locus 的双层行为显化；下一阶段进入 attribution-selected real ThoughtEvent locus 上的 causal-knowledge propagation/write，不授权 reward/value、credit sign/magnitude、RL、遗传或催化选择。
