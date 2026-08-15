# SG-44 bounded distributed ThoughtEvent attribution capability boundary

SG-44 不增加网络层、不修改 shared runtime，也不改变 SG-38 的真实抢夺 world。它修正的是 observer semantic：实验问的是多个 ThoughtEvent / retained graph state 的**相对 credit 分布是否随 world causal structure重排**，而不是要求主体内部选择唯一 historical event。

## Observer development

`observer/sg44_frozen_sg38_reweight_observer.json` 只读取 frozen SG-38 formal report，不重跑 world、不改历史 verdict。对同一 seed + custody recoding重建 early / late edge 与 physical contribution：

- exposure-causal 中 early=causal、late=secondary；
- defense-causal 中 late=causal、early=secondary。

核心 readout：

`reweight = (early-late)_exposure - (early-late)_defense`

正值表示 causal world从 early→late切换时，内部 credit/physical contribution按正确方向重排。secondary contribution允许非零。

SG-44 formal 将使用全新 seeds，继续冻结 SG-38 causal expression floor与所有 intervention/shortcut controls；不再使用 historical `|noncausal|<=0.20` 与单-world `attribution_margin>=0.15` exclusivity门。

本 experiment 只冻结**当前已有网络的归因能力边界**。无论结果如何，都不在 ATTR 阶段增加 prediction layer；预测/泛化/topology 结构后置到对应阶段统一设计。

## Formal contract

Formal继续运行未修改的 SG-38 network/fixture，8个全新source × 2 physical causal worlds × 2 custody recodings × 5 arms = 160 records；每record仍为48 training episodes + 24 probe draws。

每source必须在**两种recoding**上同时满足：

- exposure→defense world reversal 的 edge reweight > 0；
- physical contribution reweight > 0；
- 两个world的 causal physical gain >= 0.20；
- 两个world的 causal edge alignment >= 0.25；
- pair Action exposure、physical ground truth、Thought ancestry、pre-delayed write、selector shortcut全部健康；
- causal-recall-cut切断对应 causal contribution；
- other-stage-cut保留 causal contribution；
- zero-value / write-cut collapse。

最终7/8 source资格。没有 `secondary≈0`、`noncausal<=0.20` 或单world attribution-margin exclusivity门。
