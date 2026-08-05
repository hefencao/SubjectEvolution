# T11 共享 source 的中性漂移与下游选择分离

T11 为每个 seed 先构造一个具有 standing recall-structure variation 的共享 Subject VM source snapshot，再在关闭后续 mutation 的条件下恢复到四个分支：neutral drift、maintenance-cost conditioned、downstream-expression conditioned 和 permuted-expression control。

所有分支使用相同 population、pairing、birth/death 数和完整代际替换。下游表达只作为观察者侧实验 parent-choice 仪器，不进入 runtime reward/value；人工 parent choice 不构成自然选择或生态适应度证据。
