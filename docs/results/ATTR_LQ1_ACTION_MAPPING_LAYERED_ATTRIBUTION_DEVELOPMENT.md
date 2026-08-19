# ATTR-LQ1 final-Action-mapping layered attribution — development result

状态：**DEVELOPMENT_SUPPORTED 7/8; independent raw-only reproduced; formal confirmation required**。

ATTR-LQ1 不改写 frozen ATTR-LQ0 `5/8 NOT_SUPPORTED`。它只把 LQ0 后续 BM0 已证明不必要的“跨 world 24-draw Bernoulli ablation effect magnitude 必须同号重排”从新 study 的资格门中移为 observer，同时保留每个 causal world 的 paired physical causality、exact-zero controls、`0.25` combined floor 和 `>=7/8` source aggregation。

## 冻结 development 回收

用户本地 fresh `73701..73708` 共 `192/192` raw records 完整。仓库 assembler 对上传 raw 重新组装出的 `development_report.json` 与上传文件 **byte-exact**，SHA256 为 `8445a16c9812ca95243214a152e0b1ed11616c09d29e6effe43b15dbdf66479f`。上传 independent raw-only assessment SHA256 为 `f5b365c5595458531430d49edfe908b35b34f3664041387650bca8f7f4098620`。

冻结 target `f5f067dcdc3ddbe76cd50b97abb1b25ac738922d0e0f71ce2143a9e40d7036c8` 下，development 与 independent assessor 均得到 **7/8 supported**：73701、73703、73704、73705、73706、73707、73708 qualified；73702 nonqualified。

## 73702 的边界

73702 只失败 `signal-contained / exposure-causal` 的两个 inherited cell gates：

- intact `causal_combined_alignment = 0.1209980100 < 0.25`；
- `noncausal-recall-cut` 后同 causal stage `combined_alignment = 0.2432937771 < 0.25`，因此 `other_stage_cut_preserves` 也失败。

这不是 CI0/LI0 类型的独立 Bernoulli control-noise：同一 intact cell 的 paired learned-path physical effect 仍为 `+0.2916667`，final Action causal learned-margin contribution 为正；73702 的 `signal-contained` combined early/late reweight `+1.0465805`、final-policy learned-margin reweight `+4.1863213`、exact policy probability reweight observer `+0.9993558`。因此应把 73702 原样视为 frozen 7/8 aggregation 已预先允许的 weak-credit source failure，不允许事后降低 `0.25`、追加 experience/seeds 或修改 noncausal-cut gate。

## 对 LQ0 根因判断的独立重复

73701 的 `signal-contained` 24-draw cross-world physical reweight observer 为 `-0.1666667`，73707 的 `rest-contained` 为 `0`；但其 final-policy learned-margin reweight 分别为 `+2.1524158` 与 `+1.9494665`。因此 fresh LQ1 development 再次表明：per-world physical causality 可以成立，而有限 Bernoulli effect magnitude 的跨 world 四项差值不必与 continuous Action mapping 同号。该 observer 保留，但不承担新的 capability gate。

## 合法下一步

不修改 shared runtime、owner、value/Q/planner/memory/topology；不重跑或替换 73702。建立全新 preregistered **ATTR-LQ1F formal confirmation**，fresh `73801..73808`，原样复用 96 episodes、24 paired draws、`0.25` cell floor、全部 exact controls、final Action mapping gates 与 `>=7/8` aggregation。formal target freeze 后才允许运行。

即使 formal 支持，claim 仍只限于 controlled-value robbery fixture 中 distributed early/late ThoughtEvent credit → ordinary sampled Action mapping → later physical custody manifestation；不外推为 general/evolved value、arbitrary-depth correct credit、selected-locus owner、planner/Q/topology 或一般强化学习。
