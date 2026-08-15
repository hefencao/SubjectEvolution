# SG-41 feedback-count step normalization component

SG-41 是 `ATTR-01` 下由 SG-39/40 直接授权的 stochastic-approximation component。它不改变原始抢夺物理链、raw actual material-loss feedback、ThoughtEvent、eligibility、Action recoding或 causal identity。

只比较三种 global step schedule：
- `fixed-step`: SG-38 原 `0.05`；
- `inverse-sqrt-feedback-count`: `0.05/sqrt(n)`；
- `inverse-feedback-count`: `0.05/n`。

`n` 仅是该 responder 到当前为止已经发生的 delayed feedback 次数；不读 loss/no-loss、stage、Action、ThoughtEvent、causal truth。没有 decay rate或额外可调常数。

Development 固定 seeds `41001,41002`、192 episodes、early/late physical causal world × 两种 custody recoding，共24 intact records。没有新资格门；只复用 SG-38 frozen floors做描述性 pass-count，比较 noncausal spillover是否收缩以及 causal signal是否保留。positive 只能说明 count-normalized step 是充分 component，不能直接写入 production runtime。
