# SG-04：multi-history Objective-Fact 物理读取成本

本研究只资格化 primary 之后额外历史事实读取的物理结算。成本只依赖 distinct reference 与固定 21 维 Objective-Fact 读取次数，不读取 similarity、内容、proposal、target 或 outcome。

正式 profile 将 top-1 disabled/sham 与 top-2 count-only/physical 分开。即便短程资格通过，也不选择 equal-fact/equal-proposal，不授权 runtime top-2、multi-head、retention 或永久写入。
