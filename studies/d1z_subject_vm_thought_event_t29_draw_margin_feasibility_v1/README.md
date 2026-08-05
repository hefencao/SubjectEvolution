# ThoughtEvent T29：精确 categorical draw-margin 与有界 crossing 可行性

T29 保持 T28 六个 source、target lineage、donor direction、orthogonal control 和 120 tick window。它不执行新 intervention，而是在 plain physical baseline 与 observation-only traced baseline 上读取 exact uniform draw、masked logits、CDF 和 sampled action。

由于只考虑 REPRODUCE row 的冻结方向，只有 REPRODUCE logit 随 L2 dose 线性变化。研究用闭式 one-logit softmax boundary 求解首次 categorical action crossing 的 L2 下确界，并与 source-specific gene bound 比较。同时只读重建 T28 的 0.08～0.40 crossing panel，作为完整性门。

默认集成处置为 HOLD；在形成可晋升证据前不更新 main 版本、CHANGELOG 或 release。
