# ATTR-IE0 internal cognitive eligibility participation — development result

状态：**DEVELOPMENT_SUPPORTED 4/4**。

canonical target：`a8faa9a6c9c4f46523190eaf176171cf64436143d3501c2591b7d2e125b26d6b`。authoritative preregistration source：`4188ca1cb8b779f95aaee2441f429f065cac2ef0`。`725xx` 全部 diagnostic-only；formal development 只使用 target-freeze 后 fresh `72601..72604`。

## 结果

4 个 fresh seed 全部 `SUPPORTED`，independent raw-only assessor 同样 4/4 all-gates。总计 64 rows：

- earlier ordinary activation 的 edge-A eligibility 在 intact / internal-eligibility-cut 两臂都存在且 exact paired；
- deeper internal activation 的 edge-B eligibility 只在 intact 存在；
- internal activation 的 feedback-plasticity batch 始终为 `None`；
- delayed feedback 之前两臂 learned edge delta 均 exact-zero；
- 一次后续 delayed feedback 后，edge A 在 64/64 rows 的两臂得到 exact 相同 learned update；
- edge B 在 intact 64/64 rows 得到 learned update，在 cut 0/64 rows 得到 update；
- intact 每 row delayed feedback 更新 2 个 edge，cut 每 row只更新 1 个 edge。

## 有界结论

可以资格：

> 更深 bounded internal cognition 可以继续形成现有 Subject Graph local eligibility carrier，并在之后的一次 delayed feedback 中参与已有 SG-38/SG-44 distributed feedback-plasticity credit；internal microstep 自身仍不执行 feedback-plasticity learned write。

这关闭的是 MS0 粗 `enable_learning_writes` 把“eligibility formation”与“feedback learned update”一起关闭的 wiring gap。

不能资格：

- ThoughtEvent DAG 本身直接计算 credit；
- arbitrary-depth 正确 credit magnitude/sign；
- robbery 场景中 early/late/internal depth 已经自动分化出正确后续行为；
- learned microstep use/stop；
- general value/reward/Q/planner；
- R11 selected-locus exact historical write 成为 ordinary production attribution owner；
- 新 memory 或 topology claim。

## 下一 review

下一步应回到原始 robbery layered-attribution chain，优先复用 SG-38/SG-44 的 controlled-value/physical fixture：让 IT0 internal cognition depth 与已有 early/late locus 共存，检查 physical outcome 的 delayed feedback 是否能在**不增加 selector**的情况下，对不同 depth 的 distributed eligibility产生可区分重权，并最终改变不同后续 Action。首先做 source-first assay design，避免再发明 attribution substrate。
