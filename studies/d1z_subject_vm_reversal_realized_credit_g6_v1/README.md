# SG-11G6：reversal exposure / realized-credit audit

G6 精确重放冻结 G4 intact trajectory，不改变 Subject Graph、policy、eligibility、feedback 或 world fixture。唯一新增内容是 observer-side episode decomposition，用于区分：

1. mapping reversal 后 reversed-correct Action 是否因已固化 categorical confidence 而暴露稀疏；
2. terminal 新增 sampled-policy credit 本来朝 reversal 正方向时，hidden Thought ticks 的累计 ordinary Action eligibility 是否把 combined credit 削弱/翻转；
3. combined credit 形成后，是否又被 parameter bound、zero update 或 downstream realization 阻塞。

该 study 不做 temperature/decay/horizon/learning-rate rescue，不使用 terminal/latest selector，不把 outcome identity、response window 或 observer counterfactual 写回主体。

## Formal result

冻结 G4 8-source panel 通过 target-bound shard assembler 精确重放，`max G4 trajectory abs diff = 0.0`。正式状态：`QUALIFIED-MIXED-REVERSAL-EXPOSURE-CONFIDENCE-AND-HIDDEN-HISTORY-INTERFERENCE`。

- exposure/confidence source：`7/8`；
- hidden-history interference source：`8/8`；
- downstream realization clean source：`8/8`。

16 个 recoding scheme 的 pre-reversal reversed-correct probability 为 `0.00015～0.22234`（均值约 `0.0488`），phase-2 terminal correct exposure 为 `0～0.36111`（均值约 `0.0916`），old-mapping probability 均值约 `0.7432`。terminal-only linear reversal signal 的正向比例为 `0.8194～0.90625`，加入 hidden accumulated eligibility 后降到 `0.6667～0.7778`；history interference gap 为 `0.1146～0.1771`，positive terminal signal 被 history 翻为 non-positive 的比例为 `0.1458～0.1875`。actual update 与 combined signal 符号一致率为 `0.9931～1.0`，parameter-bound fraction 全为 `0`，因此当前不支持 downstream clipping/boundary 作为主要根因。

这不是 reversal capability qualification，也不授权 temperature rescue、terminal/latest selection 或 fixed temporal mix。下一机制必须一次只解决一个已资格 root-cause class。
