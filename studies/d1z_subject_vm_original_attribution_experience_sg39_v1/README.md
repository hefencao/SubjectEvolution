# SG-39 finite-experience attribution confounding

SG-39 是 `ATTR-01` 下由 SG-38 formal **直接失败项**授权的 component，不是新主实验。

SG-38 已证明 causal layer retained credit 与物理显化都存在，正式失败只在 noncausal spillover。第一步 observer-only 读取 frozen SG-38 intact records，计算每条 record 中“非因果 stage sampled contained/exposed Action”与实际 object loss 的经验相关，再与 noncausal edge alignment / physical gain比较。

`observer/sg39_sg38_formal_experience_diagnosis.json` 的用途只是在“有限经验偶然相关”与“结构性 temporal-credit 串扰”之间选择下一 component；不会修改 SG-38 formal verdict，也不把统计相关送入主体。

## experience-scale development preregistration

不修改 SG-38 world/value/eligibility/plasticity/custody recoding，只把同一个 responder 的独立 training episodes 从 `48` 扩展为 `96 / 192`。新 development seeds 固定 `39001,39002`；每个 horizon 仍跑 early/late physical causal world × 两种 custody recoding，只有 `intact` arm，共24 records。

本轮不设 qualification threshold，只冻结以下描述性轨迹：noncausal Action-loss empirical correlation、noncausal edge alignment、noncausal physical gain、attribution margin，以及 SG-38 原正式 causal/noncausal floor 的通过计数。48/96/192 的前48 episode records必须 exact，证明唯一变化是后续经验量。

如果 noncausal empirical correlation、edge、physical gain 随经验系统性收缩且 causal floors 保持，再预登记独立 formal experience-sufficiency 门；如果相关已收缩但 retained spillover不收缩，才授权 temporal-credit substrate component。

## development result

24/24 records 完成，48/96/192 的前48 episode records全部 exact；pre-delayed write在每个horizon 8/8 exact，causal gain与causal edge在每个horizon也都是8/8达到 SG-38 formal floor。

经验增加确实把 noncausal Action-loss 经验相关的平均绝对值从 `0.1251` 降到 `0.0889`，但 retained noncausal edge绝对值反而从 `0.0708` 增到 `0.1782`，physical gain绝对值从 `0.1458` 增到 `0.3073`；noncausal gain bound通过数从5/8降到2/8。noncausal signed mean仍接近0而variance扩大，符合固定步长零均值噪声在 lifetime learned delta 上随机游走/累积，而不是更多经验自动去混淆。

因此 `finite experience too short` 作为充分解释被否定；下一 component 才授权检验无语义 plasticity stabilization / learned-delta retention。不得用 causal selector 或 stage label修复。
