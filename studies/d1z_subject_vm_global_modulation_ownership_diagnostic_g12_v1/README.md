# SG-12 — global modulation ownership minimal diagnostic

目的不是提出新 modulation 机制，而是验证当前 fixed baseline 的一个 ownership 性质：当 objective fact 全为 0 时，仅增加不接 Action output、无 local plasticity 的 own-Action feedback reader，是否会因为 `feedback routed` + `mean(expressed node_state)` 而产生非零 lifetime update。

两臂使用相同 runtime/config capacity、同一普通 categorical decision 与同一 zero-objective event；augmented arm 只表达 8 个 Action-one-hot reader（每个 Action 一格），没有 output port 或 edge 到 policy。若初始 logits/Action 完全一致、control modulation/update 为 0、augmented modulation/update 非 0，则该 coupling 资格化为 SG-12 架构问题。该实验不修改 shared runtime。
