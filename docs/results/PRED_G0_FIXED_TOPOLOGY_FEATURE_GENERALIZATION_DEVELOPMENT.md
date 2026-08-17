# PRED-G0 fixed-topology feature-conditioned Objective-Fact generalization development

状态：**DEVELOPMENT-SUPPORTED（32/32 frozen seed/fold cells）**。

## 结果

结果前 target：`c30b6c215d7b4c6d3800ac13f9447a04ad2764074524298ebfec1dba62fd0ade`，预注册提交：`fd2d47097de54a4d09bd7fafd26e96b9e9153859`。

冻结 panel：8 seeds × 4 leave-one-out visible-feature contexts = 32 records。四个 context 为 `(-1,-1), (-1,+1), (+1,-1), (+1,+1)`，关系固定为 `y = 0.75*x1 + 0.25*x2`。每个 cell 只对另外三个 contexts 做 48 epochs ordinary Objective-Fact settlement；held-out context 在 probe 前 direct outcome sample 必须为 0。

- 32/32 cells 满足全部冻结 support conditions；
- 32/32 held-out direct outcome sample count = `0`；
- held-out prediction 最大 absolute error `5.960464477539063e-08`（冻结门 `<=0.005`）；
- learned prediction edge 0 在 32 cells 中为 `0.7499999403953552..0.75`，edge 1 全部为 `0.25`；最大 weight absolute error `5.960464477539063e-08`（冻结门 `<=0.005`）；
- edge-write-cut 的 learned edge delta 与 held-out prediction 32/32 exact-zero；
- feature-cut held-out projection 32/32 exact-zero；
- context-independent source mean 在 4 个 folds 中都与 held-out target 方向相反；
- 训练与 probe 的 8-Action potentials 32/32 exact-zero；node learned bias delta 32/32 exact-zero；两个 prediction direct incoming edges 之外没有 learned edge write；
- focused lifecycle tests 证明 prediction edge credit 使用 commitment-time snapshot，而不是 consequence 后当前 graph state；checkpoint/clone 精确保留 pending edge eligibility；birth 继承 prediction structure，但 acquired edge delta 与 pending eligibility reset；legacy P1 owner-v1 snapshot 恢复时新增 G0 eligibility 为 inert zero/-1；
- independent assessor 不调用 experiment assembler，直接从 32 raw records 重算，`all_gates=true`、0 failed cells，两个最大误差与 assembler 完全一致。

## 解释

该结果支持的生产态能力很窄：PRED-P1 已有 Objective-Fact prediction owner/lifecycle 可以复用 ordinary Subject Graph 的 feature node state 与既有 `edge_learned_forward_gate_delta`，通过 commitment-time direct-edge local derivative + coordinate-matched prediction error，学习一个固定拓扑下的共享低维线性 feature→Objective-Fact relation。没有引入第二套 generalization network、context lookup、Action/value owner 或 topology owner。

结果同时排除本 assay 内的主要替代解释：held-out target 严格 zero-sample 排除 direct target exposure；edge-write-cut 证明 production edge learned delta 写入必要；feature-cut 证明 visible feature carrier 必要；source mean 的方向在所有 folds 都故意与 target 相反，排除 context-independent/global-bias shortcut；Action/node/cross-edge exact-zero 保持 owner isolation。

## claim boundary

本 development **只资格化**：固定拓扑、两可见特征、线性 Objective-Fact relation 的 zero-sample held-out combination prediction。

本结果**不资格化**：

- nonlinear / open-ended / arbitrary-context generalization；
- prediction-driven Action control 或 value/reward；
- topology mutation / topology search / online topology edit；
- selection/evolution of prediction/generalization；
- multistep / arbitrary-horizon planning。

`TOPO-T0` 在本结果冻结后仍 blocked；是否恢复必须另做 post-G0 state-first A–E + mechanism-admission review，而不能由 G0 positive 自动晋升。
