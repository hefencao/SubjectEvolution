# GEN-CONTROL-01 feature-factorized generalization development

状态：**DEVELOPMENT-SUPPORTED（64/64 frozen cases）**。

## 结果

冻结 panel：8 fresh draw seeds × 4 leave-one-out held-out contexts × 2 disjoint Action recodings = 64 cases。

- factorized target prediction exact：64/64；
- existing exact-context K3 在 held-out target：64/64 exact-null；
- target feature-cut：64/64 exact-null，paired Action 与 exact lookup一致；
- context-independent source mean：64/64 target-relative residual direction为负；
- factorized target-relative residual direction：64/64为正；
- factorized paired correct-Action count 相对 exact lookup：64/64为正；最小 `+98/512`，平均 `+179.703125/512`。

所有 target 在 probe 前 direct outcome sample count 都是0。普通 8-Action policy surface未收窄；correct Action、target outcome与observer答案没有进入 factorized learner。

## 解释

这个结果支持一个很窄但清晰的 comparison capability：当 context 已经以主体可见的低维 feature 表示，且 objective consequence 对这些 feature 存在可学习的线性共享结构时，source contexts 的局部 consequence knowledge 可以被因子化，并在一个未见 feature 组合上产生 Action-relevant reuse。

existing K3/latent knowledge route 本身仍是 exact-context owner，因此 exact lookup 在目标context保持严格null。该结果不意味着现有 SubjectVM 已具备同样能力，也不授权把 experiment-side linear learner直接移入 production runtime。

## claim boundary

不资格化：

- 非线性/开放式泛化；
- arbitrary semantic analogy；
- prediction owner；
- learned topology；
- general value system；
- evolution/selection of generalization；
- SubjectVM production generalization route。

知识传播对照（KNOW-CONTROL-01）与本泛化对照到此均完成阶段性能力比较；P1/T0 是否恢复必须另立 decision ledger，不由本 development 自动授权。
