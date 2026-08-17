# PRED-P1 fixed-topology Objective-Fact prediction development

状态：**DEVELOPMENT-SUPPORTED（8/8 frozen seeds）**。

## 结果

结果前 target：`963bd29d2013d1eb6b16dd7fa77264d744b6dca1e78d0e964d74881129047599`。

冻结 panel：8 seeds × `prediction-intact / prediction-write-cut / prediction-port-cut` = 24 records；每条 intact/write-cut 进行 16 次 ordinary Objective-Fact settlement。映射两个固定 Objective-Fact 坐标（resource0、internal_resource2），energy-cost 作为未映射 distractor。

- 8/8 seeds 满足全部冻结 support conditions；
- intact 两个映射坐标的 post/pre absolute-error ratio 最大 `1.5258789062580743e-05`，远低于冻结门 `<0.01`；
- intact 最大 post absolute error `2.288818359375e-05`；
- write-cut 8/8 learned prediction delta exact-zero，post error 与 pre error exact-identical；
- port-cut 8/8 prediction projection 与 learned delta exact-zero；
- 24/24 records 的 8-Action potentials 在 pre/post 均 exact-zero；
- coordinate audit 24/24 未出现 mapped coordinate 之外的 learned write；Objective-Fact residual 保留 resource0 / internal2 / energy-cost 坐标身份；
- lifecycle unit tests 另外验证 prediction structural port/gate 可随 birth 结构继承，而 acquired learned delta、pending commitment、last error 在 birth reset；checkpoint/clone 保留 pending commitment 与 last error。

独立 raw-only 重算没有调用 P1 assembler，重复验证 8/8 seed 的 intact/write-cut/port-cut/Action-neutral/coordinate-identity gates。

## 解释

P1 支持的是一个很窄的 production component：统一 Subject Graph 内存在一个显式、default-disabled、value-free、fixed-topology 的 Objective-Fact prediction readout；主体可在 consequence 到来前形成 per-entity commitment，并在 Objective-Fact settlement 后保留逐坐标 `realized - predicted` error。学习复用已有 lifetime `node_learned_bias_delta` phenotype storage，且不需要第二张网络。

结果同时排除了本 component 内的几个替代解释：16 次 repeated settlement 足以形成学习；write-cut 证明 retained write 必要；port-cut 证明显式 prediction owner 必要；mixed-sign 双坐标 + 未映射 distractor 排除常数偏置/跨坐标串写；Action potentials 全零排除 prediction readout 偷占 Action output。

## claim boundary

本 development **不资格化**：

- unseen-context generalization；
- learned/topology evolution；
- prediction-driven Action control；
- reward/value scalarization；
- selection/evolution of prediction；
- arbitrary horizon prediction；
- PRED-G0 或 TOPO-T0。

PRED-G0 / TOPO-T0 在本结果冻结后仍保持 blocked，是否恢复必须另做 state-first review，而不能由 P1 positive 自动晋升。
