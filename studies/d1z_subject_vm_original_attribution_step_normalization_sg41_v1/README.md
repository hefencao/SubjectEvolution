# SG-41 feedback-count step normalization component

SG-41 是 `ATTR-01` 下由 SG-39/40 直接授权的 stochastic-approximation component。它不改变原始抢夺物理链、raw actual material-loss feedback、ThoughtEvent、eligibility、Action recoding或 causal identity。

只比较三种 global step schedule：
- `fixed-step`: SG-38 原 `0.05`；
- `inverse-sqrt-feedback-count`: `0.05/sqrt(n)`；
- `inverse-feedback-count`: `0.05/n`。

`n` 仅是该 responder 到当前为止已经发生的 delayed feedback 次数；不读 loss/no-loss、stage、Action、ThoughtEvent、causal truth。没有 decay rate或额外可调常数。

Development 固定 seeds `41001,41002`、192 episodes、early/late physical causal world × 两种 custody recoding，共24 intact records。没有新资格门；只复用 SG-38 frozen floors做描述性 pass-count，比较 noncausal spillover是否收缩以及 causal signal是否保留。positive 只能说明 count-normalized step 是充分 component，不能直接写入 production runtime。

## development result

24/24 records完成。`inverse-sqrt-feedback-count` 在192 episodes下把 mean absolute noncausal edge 从 fixed `0.1357` 压到 `0.0431`、physical gain从 `0.2292` 压到 `0.1094`，noncausal bound pass从 `3/8` 提升到 `7/8`、margin从 `7/8` 到 `8/8`；同时 causal gain / causal edge仍 `8/8` 达 SG-38 frozen floor。`inverse-feedback-count` 虽也降噪，但 causal edge `0/8` 过 `0.25`，属于过强步长衰减。

因此只授权 `base_step/sqrt(feedback_count)` 进入独立8-source component formal；不授权 `1/n`，也不直接修改 shared runtime。formal 必须重新带 causal/noncausal recall、zero-value、write-cut controls，并用 SG-38 原强度判据；positive 只资格 generic step-normalization component sufficiency，之后才允许设计 production owner并重新跑原主实验。

## formal preregistration boundary

Formal 只测试 development 选出的 `inverse-sqrt-feedback-count` component，不再比较 `1/n`。8个全新source，每source `2 physical worlds × 2 custody recodings × 6 arms`：fixed-step intact baseline、inverse-sqrt intact、inverse-sqrt causal-recall-cut、noncausal-recall-cut、zero-value、write-cut，共192 records。

inverse-sqrt intact直接复用 SG-38 frozen `causal gain>=0.20 / attribution margin>=0.15 / causal edge>=0.25 / |noncausal gain|<=0.20`，并要求原 physical/Thought/shortcut gates；controls也复用SG-38门。每source四种 physical combination全部过才算qualified，最终要求7/8 source。

formal positive只资格 `inverse-sqrt feedback-count step normalization component sufficiency`；shared runtime仍未改变，原 SG-38 main benchmark也仍保持negative。之后必须另行设计 production owner并用原主实验重新资格。

## formal result

用户本地192/192 records已回收，frozen authority独立assemble与上传 `execution/formal_report/formal_assessment` byte-exact。正式状态 `NOT-QUALIFIED-INVERSE-SQRT-FEEDBACK-COUNT-STEP-NORMALIZATION-COMPONENT`，qualified source=`3/8`。

inverse-sqrt并非无效：同源32个physical combination的四项核心门从fixed `7/32`提高到`26/32`，mean absolute noncausal edge约`0.2346→0.0652`、physical gain约`0.3438→0.1224`；但 causal edge也约`0.6096→0.3218`。剩余正式失败集中在 noncausal physical bound `6/32`、margin `4/32`，另各有1个 causal gain / noncausal-recall preservation failure。故不授权 shared-runtime integration，也不按失败组合调门。

下一 component 只测试 stochastic-approximation exponent 的理论内部点 `n^-3/4`；`n^-1/2` 的平方步长和仍为 harmonic divergence，`1/n` endpoint又已在development中过度削弱 causal edge。内部点仍只观察全局 feedback count，不得读取stage/Action/loss/causal identity。
