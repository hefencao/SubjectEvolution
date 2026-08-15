# SG-43 zero-target eligibility counterevidence

SG-43 是 ATTR-01 下由 SG-42 negative 直接授权的结构 component；不替代原始抢夺归因主实验。

SG-39～42 已证明：fixed-step 会把零均值非因果 credit 积成 random walk；prior-mean centering无效；把所有 update 按 feedback count 衰减虽然降噪，但 `n^-3/4` / `1/n` 都把 causal edge压到0/8正式 floor。因此 SG-43 停止 exponent 搜索，改问一个更局部的问题：**当前 delayed feedback opportunity 的 graph modulation为0时，仍存 eligibility 是否应该作为“该历史关联没有预测到后果”的反证，而不是完全不更新。**

新规则只在 study wrapper 中执行：

`w_next = w_prior * (1 - eta * eligibility^2)`，仅当 graph-owned modulation exact 0。

`eta` 直接复用 frozen step scale，不新增超参。非零 modulation path完全沿用 SG-38 fixed-step。规则看不到 stage、Action、loss字段、ThoughtEvent identity、causal truth；只读 graph modulation是否为0、local policy eligibility与local learned delta。额外 local correction 按现有 feedback-plasticity physical-cost单价手动结算并单独审计；shared runtime/storage/checkpoint不变。

## development preregistration

- independent seeds `43101/43102`；
- 192 episodes；
- 原 SG-38 `2 physical world × 2 custody recoding`；
- 同源比较 fixed、SG-41 `n^-1/2`、zero-target counterevidence，共24 records；
- 不设新 qualification threshold，继续只读 SG-38 四个 core floor。

只有新 scheme 同时：causal gain/edge 8/8、noncausal bound与margin至少7/8、pre-delayed write 8/8，并且 mean absolute noncausal edge/gain 都不劣于 `n^-1/2`，才授权8-source formal。否则不得调收缩系数，转向更一般的 eligibility competition / predictive-credit substrate。

## local full-run operator

远端容器对部分 SG-41 inverse-sqrt baseline record 存在显著 I/O/吞吐异质；单条 scientific record 在本地临时 runtime 上可正常完成，且同一 SG-43 record 用 `/mnt/data` runtime 与 `/tmp` runtime 重跑为**整份 JSON byte-exact**。因此 development 不缩规模、不复用 partial records，冻结 direct fresh-process 本地整轮 runner：每record runtime使用系统临时目录，stderr直接写文件而不是未drain的PIPE；正式 evidence仍只由24个原子record与 frozen assembler产生。
