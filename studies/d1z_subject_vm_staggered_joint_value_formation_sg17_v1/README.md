# SG-17：错峰多机会 joint value-system formation

SG-16 已资格化短繁殖季的 reproduction selection leverage。SG-17 保持 `period=4 / duration=1` reproduction season 不变，并把 acquisition 也改成非重叠的 1-tick resource0 pulse：reproduction 在周期 offset 0，acquisition 在 offset 2。resource0 pulse=`22.4`，等于 SG-15/16 `5.6/tick × 4`，因此改变的是机会时序而不是长期总物质预算；窗口外资源立即清零。

两层严格分开：

1. `controlled-joint-*`：acquisition/reproduction 两个 graph-owned readout 都预设正值，只诊断 joint feedback-learning + opportunity identifiability；必须同时让 acquisition success 与 accepted births 相对 write-cut 有实质杠杆。
2. `de-novo-*`：founder 三个 modulation readout gate 全为 0，非零 owner/sign 只能来自 ordinary topology birth mutation + lifecycle selection；Objective-Fact 不编码 good/bad。

如果 controlled joint middleware 自己不过门，不解释 de-novo；先判 fixture/context identifiability。禁止通过 learning rate、readout gate、reproduction threshold、season period、horizon 或 qualification threshold 调参救援。

## Development design correction

初始 seed 28001 只把 4 tick 的 resource supply 压进 1 tick，却保留 `harvest_rate=0.3/tick`，因此 per-entity action throughput 未随时间压缩，write-cut final alive 直接为 0；该 attempt 只用于识别 fixture throughput confound，不作为 value-system evidence。

接受的 development fixture 只做一次物理等价校正：1-tick acquisition window 使用 `harvest_rate=1.2=0.3×4`，与 `resource0=22.4=5.6×4` 一起保持 4-tick cycle 的资源供给和单个成功 HARVEST 的可实现 throughput 都与原连续机会同量纲。没有改变 learning rate、readout gate、reproduction season/threshold/cost 或 qualification threshold。后续 development 使用新 seeds 28011/28012。
