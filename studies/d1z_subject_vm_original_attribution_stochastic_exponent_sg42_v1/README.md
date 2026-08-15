# SG-42 stochastic-approximation exponent component

SG-42 是 `ATTR-01` 下由 SG-41 formal negative 直接授权的 component，不替代原始抢夺归因主实验。

SG-41 formal 证明 `alpha_n ∝ n^-1/2` 同源显著降噪但仅 `3/8` source完整资格，同时 causal edge明显衰减；development 的 `1/n` endpoint 又在192 episodes下 causal edge `0/8` 过冻结floor。因此 SG-42 不按 formal失败组合调阈值，也不加入selector/decay，而检验 stochastic approximation 的一个预先由数学类别确定的内部 exponent：`alpha_n = base_step / n^(3/4)`。

`p=3/4` 位于 `(1/2,1)` 内：无限序列上 `sum alpha_n` 发散而 `sum alpha_n^2` 收敛。它只读 responder 已经历的 delayed-feedback count，不读 stage、Action、loss sign、ThoughtEvent、outcome identity 或 causal truth。

## development preregistration

新 seeds `42001/42002`，192 episodes，原 SG-38 `2 physical world × 2 custody recoding` 不变。同源运行 fixed (`p=0`)、`p=1/2`、`p=3/4`（唯一新假设）、`p=1`，共32个 intact records。development不冻结新qualification threshold，只复用 SG-38 四个核心 floor作描述性 pass-count并报告 step-factor sums。只有 `p=3/4` 在新seed同时保留 causal gain/edge 并比 `p=1/2`进一步降低noncausal spillover，才允许独立formal；否则不再继续调 exponent。
## development result

32/32 records 已回收并由 frozen authority byte-exact 重组。状态冻结为 `DEVELOPMENT-NEGATIVE-STOP-STOCHASTIC-EXPONENT-SEARCH`：`n^-3/4` 继续降低 noncausal spillover，但 causal edge floor 0/8；`1/n` 同样0/8。因此不进入 formal，也禁止继续扫描 exponent。下一 component 只能转向 generic local predictive/symmetric stabilization，不得调 SG-38 门或加入 causal selector。
