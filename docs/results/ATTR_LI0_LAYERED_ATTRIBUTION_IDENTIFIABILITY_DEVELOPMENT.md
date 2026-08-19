# ATTR-LI0 layered attribution identifiability — development result

状态：**DEVELOPMENT-NOT-SUPPORTED（0/4 fresh sources）**。

- authoritative preregistration source：`9a5fcb262ec7c94fdfab1b27208f38a9e4035797`
- target：`fae4e626d92f99e20172d088ded9c1ecda71e7fd9e111916b660f48c552b4644`
- fresh sources：`73201..73204`
- raw records：96/96
- independent raw-only assessor：0/4，`all_gates=false`

## 正式失败

四个 fresh source 全部至少失败一个 frozen control gate：

- `73201`：`signal-contained / exposure-causal / causal_recall_cut_collapses`
- `73202`：`signal-contained / defense-causal / causal_recall_cut_collapses`
- `73203`：`rest-contained / defense-causal / causal_recall_cut_collapses`；`signal-contained / exposure-causal / other_stage_cut_preserves`；`signal-contained / defense-causal / causal_recall_cut_collapses`
- `73204`：`rest-contained / defense-causal / causal_recall_cut_collapses`

因此 target 要求的 fresh-source qualification 不成立，ATTR-LI0 不晋升 capability。

## 不能误读为 layered attribution substrate failure

正式 raw 同时给出一个更窄但高信息的边界：

- 16/16 intact world×recoding cells 的 causal physical floor、causal combined alignment floor、internal depth participation、microstep identity、pre-delayed-write isolation、same-trained-model depth-ablation observer均通过；
- 8/8 recoding-pair 的 combined early/late reweight 与 physical reweight均为正；
- internal-eligibility-cut、zero-value、write-cut gates在16/16 world cells均保持；
- 五个 `causal_recall_cut_collapses` 失败 cell 中，ordinary/internal/combined learned alignment均为 **exact zero**；失败仅来自 24-draw pre/post physical `contained_gain` 的绝对值超过 inherited `0.15` ceiling（约0.167～0.292）。

所以 recall cut 已经切掉 learned attribution path，但当前 frozen control同时要求一个随机 physical pre/post差值也近零。该 observable 在 integrated fixture下不再与“credit leak”一一等价。

这不能事后修改 frozen target，也不能把当前结果改判 positive。更合理的 residual explanation 是 **E / control identifiability**：control 的物理 observer不足以把 learned-path因果效应与有限 probe sampling / background policy variation分离。

## 下一边界

不再进行第三轮 experience/threshold calibration。若继续，应另立新 preregistered study：

1. intact arm继续保留 causal physical behavior + combined early/late attribution作为 capability readout；
2. recall/write control isolation改用 same-trained-model、same-RNG 的 learned-path causal ablation/effect，而不是要求随机 pre/post physical gain本身近零；
3. ordinary/internal depth effect仍是 observer，不重新要求同号；
4. 不新增 attribution selector/network、reward/Q/planner、第二 memory或 shared runtime owner。
