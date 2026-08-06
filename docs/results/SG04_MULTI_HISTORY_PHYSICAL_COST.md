# SG-04 multi-history Objective-Fact 物理读取成本

本轮将 top-2 相比 top-1 的额外操作固定为：每个 primary 之后的 distinct historical reference 计 1 个 vector read，并读取 21 个 Objective-Fact 坐标；成本为 `22 units/reference`，能量尺度沿用冻结安全值 `0.0000078125`。

四 source 的 top-1 disabled 与 enabled-sham 世界精确；top-2 count-only 与 physical 分支的 event/action/proposal 在容差内精确，成本计数和逐实体 energy debit 可重建。每 source 在 11 tick 内累计 144 个额外 reference、3168 units、0.02475 energy，32/32 alive 且死亡为零。

该结果只资格化默认关闭的短程物理 debit。它不资格化 turnover，不选择 equal-fact/equal-proposal normalization，也不授权 runtime top-2、多头、retention 或永久写入。
