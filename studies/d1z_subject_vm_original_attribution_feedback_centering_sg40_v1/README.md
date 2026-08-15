# SG-40 original-attribution feedback centering component

SG-40 仍属于 `ATTR-01` 原始抢夺归因主实验的**直接失败分流**，不是新主线。

SG-38 formal 已证明 causal layer 的 retained edge 与“提前 contained / 攻击时 contained”物理显化都健康；失败集中在 noncausal spillover。SG-39 又证明把同一 responder 的经验从48增加到192时，noncausal Action-loss 经验相关虽然下降，但 retained noncausal edge / physical gain反而继续增大。

`observer/sg40_feedback_centering_diagnosis.json` 冻结更具体的机制边界：当前 lifetime plasticity 是 fixed-step additive update，没有 generic feedback baseline/centering；SG-38 的 actual material-loss fact 是**loss非零、no-loss为0**的单边稀疏 carrier，而 SG-30 的 controlled outcome 几乎每个 subject-episode 都是 signed nonzero。故“直接加 learned-weight decay”尚未获得授权；先测试更小、更无语义的 strictly-prior empirical feedback centering 是否足以给 no-loss 提供相对于历史期望的反向证据。

候选 component 公式固定为：

`centered_fact_t = raw_signed_material_loss_t - mean(raw_signed_material_loss_<t)`

baseline 只读同一实体此前 raw material-loss scalar；不读 stage、Action、ThoughtEvent ID、causal truth，不带 decay/tuning hyperparameter。先计算当前 centered fact，提交 feedback 后才把当前 raw fact加入累计均值。它只作为 controlled-value middleware 诊断，不是 production capability。

## development preregistration

Development 固定新 seeds `40001,40002`，每条 record训练 `192` episodes；复用 SG-38 的 `exposure-causal / defense-causal` × `rest-contained / signal-contained`，不改物理世界、ThoughtEvent、eligibility、plasticity、学习率或 custody mapping。

六臂：

- `raw-loss`：原 SG-38 raw actual material-loss feedback；
- `prior-mean-centered-loss`：仅把 controlled feedback fact改为 `raw_t - mean(raw_<t)`；
- `prior-mean-centered-causal-recall-cut`；
- `prior-mean-centered-noncausal-recall-cut`；
- `prior-mean-centered-zero-value`；
- `prior-mean-centered-write-cut`。

共 `2×2×2×6=48` records。development不设新资格阈值，只复用 SG-38 frozen causal gain/edge、noncausal bound、margin作为描述性 pass-count，并报告 centered-vs-raw paired change。若 centered 抑制 noncausal spillover且保留 causal signal，只说明 feedback baseline **component sufficiency**；production runtime owner仍需独立资格。若不抑制，则不授权把 baseline写进runtime，继续审查 eligibility / update rule。

## development result

48/48 records完成。prior-mean centering确实把 controlled fact 变成双边信号，但**没有**抑制 noncausal spillover：raw→centered 的 mean absolute noncausal edge=`0.1956→0.3634`，physical gain=`0.3229→0.4792`；noncausal bound pass=`3/8→1/8`，attribution margin pass=`5/8→4/8`。同时 causal gain/edge仍为8/8过 SG-38 frozen floor，pre-delayed write仍8/8 exact；centered causal-recall-cut把 causal edge/gain归零，noncausal-recall-cut把 noncausal edge/gain归零，zero-value/write-cut也归零。

因此 `strictly-prior feedback centering` 作为充分修复被 development 否定。它让 no-loss 产生反向信号，却也让 fixed-step plasticity 在更多 episode 上持续积分零均值噪声，随机游走更强。下一 component 才授权测试**feedback-count-only stochastic step normalization**；仍不得加入 causal stage/action selector，也不直接授权 learned-weight decay。
