# SG-46 可遗传 attribution-learning-capacity variation source health

SG-44 已资格 bounded distributed ThoughtEvent attribution；SG-45 formal 又证明固定 scaffold 的 birth/reset owner 基本健康，但 relearning strength 存在跨 source 方差。进入多代催化选择之前，必须先回答：**普通、任务无关的可遗传学习结构 mutation 是否真的能产生可选择的 attribution-learning-capacity 差异。**

SG-46 不做 selection，也不新增 prediction/generalization/topology 层。

## variant generation

每个 source 生成8个结构：

- variant 0：SG-38/44 同一 base Subject Graph；
- variant 1–7：只开启现有 `SubjectVMFeedbackPlasticityEvolutionConfig`，沿7条独立 lineage 做3代 outcome-free ordinary birth mutation。

mutation 参数完全复用 F1 standing-plasticity precedent：`0.75` mutation probability、node/edge eligibility probability `0.50/0.50`、disable `0.05`、gate std `0.25`、gate bounds `[-1.5,1.5]`。variant generation 期间没有 world state、feedback、Action outcome 或 selection。

**不启用 topology evolution、feedback-ingress mutation 或 policy mutation。**当前阶段只检查既有 learning/plasticity structure candidate space。

结构 identity 一律使用 `SubjectVMStorage.structural_array_names()`，不再维护 SG-45 那种手写投影。每个最终 variant 还用 mutation-disabled ordinary birth owner做一次完整结构 replica audit；learned delta、dynamic eligibility、ThoughtEvent history必须保持零。

## evaluation

每个 variant 在同一 source 内使用相同 evaluation seed，分别跑：

- exposure-causal × rest-contained
- exposure-causal × signal-contained
- defense-causal × rest-contained
- defense-causal × signal-contained

训练仍为48 episodes，使用 SG-38/44 原 physical attribution path；主要 readout是 learned causal edge与 exposure→defense distributed edge reweight。这里故意不把 physical contained gain作为 primary capacity，因为 SG-45 formal已证明 ordinary sensory/physiology phenotype也能改变 physical manifestation。

Development **不选择最好 variant、不根据 outcome 生成下一代、不预注册一个为了进 selection 的能力阈值**。它先描述：结构 variation 是否存在、是否完整可遗传、是否映射成非平凡且跨条件可观察的 learning-capacity variation。只有 candidate-space/variation source健康，下一步才有资格讨论低普通 mutation incidence下的 catalytic selection。
