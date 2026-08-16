# KNOW-CONTROL-01：既有知识传播路线对照结果

状态：**DEVELOPMENT-SUPPORTED-EXISTING-KNOWLEDGE-PROPAGATION-CONTROL（8/8）**

## 结论

本轮没有新增 knowledge middleware。结果确认当前 legacy `KnowledgeSystem` 已足以作为与 Subject Graph feedback-plasticity 路径互斥的知识传播比较基线：recipient 在 probe 前没有任何 direct outcome sample，仅凭普通 `KnowledgeTransferPlan -> commit_transfers` 得到的 transferred copy，就能经现有 K3 knowledge-policy residual 定向改变 ordinary Action。

该结果只资格 exact-context propagation control；不资格 knowledge acquisition、generalization、selection、一般价值体系，也不授权 legacy knowledge 与 SubjectVM 同时拥有 optional Action residual。

## 冻结设计

8 个 fresh identity/draw seeds；每 seed 四臂：

- `transfer-intact`：正 outcome copy 正常传播；
- `transfer-cut`：sender knowledge 存在但不 commit transfer；
- `context-mismatch`：正常传播但 probe context 不匹配；
- `negative-transfer`：负 outcome copy 正常传播。

recipient 使用受控单一 outcome preference 只为隔离传播 route；不构成 evolved/general value claim。每臂使用 512 个完全相同 categorical draw keys 做 paired Action 比较。

## 结果

8/8 seeds 全部满足结果前冻结条件：

- intact transfer committed = 1；
- recipient direct sample count = 0；
- transferred / unverified support count = 1；
- sender 与 receiver transfer energy cost 均 > 0；
- positive transferred HARVEST residual = `+0.20000000298...`；
- negative transferred HARVEST residual = `-0.20000000298...`；
- `transfer-cut` residual / receiver copy = exact null；
- `context-mismatch` residual = exact null，且 paired Action 序列与 cut 逐 draw 完全一致；
- positive transfer 相对 cut 的 512-draw HARVEST count 增量为 `+12`～`+27`；
- negative transfer 相对 cut 为 `-11`～`-23`；
- positive / negative transfer 在 8/8 seed 都实际改变了 ordinary sampled Action。

frozen assembler 独立重组 `development_report.json` byte-exact。

## 解释竞争

- A / exposure：当前 controlled transferred-copy exposure 足以产生 route effect，不能把该 component 的 owner 问题继续归咎于“完全没有 exposure”。
- B / owner missing：被本轮直接否定于 comparison-control 范围；已有 legacy transfer + policy owner 足够，不应新增第二 knowledge route。
- C / value absent：本 component 用 controlled one-coordinate preference 中和，不能据此外推一般 value system。
- D / selection pressure：本实验无 evolution/selection，不属于该 component 的解释。
- E / identifiability：cut、context mismatch 和 sign inversion 8/8 全部按预期分离，传播特异性足够。

## 下一边界

按当前用户顺序，知识传播对照完成后下一候选转为 `GEN-CONTROL-01` 泛化学习对照。它必须重新建立自己的 A～E 解释竞争和新机制 admission；不得直接把 K3 exact-context transfer 改名为“泛化”。
