# SG-11R13：归因层位 → 物理重遇行为显化

## 科学问题

R10 已证明 delayed consequence 可在两种物理因果结构中分别选择较早/较晚的真实 ThoughtEvent；R11/R12 又证明 selected locus 的历史 graph provenance 可以形成 guarded write，并改变后续普通 policy / sampled Action。仍缺的一步正是原始显化问题：**归因到不同思维链层位后，是否真的在对象再次出现时改变可观察的物理行为，而不只改变 logit 或 Action 枚举？**

R13 不新增归因 owner、reward、value 或 synthetic actuator。它复用 R10/R11 链路，只在 write 后提供一个匹配的物理重遇窗口，然后由普通 policy 采样 canonical Action、由普通 SUBJ-OA1 处理对象 custody transition。

## 两个层位对应的可观察窗口

- `exposure-causal`：R10/A7 选择 early ThoughtEvent。probe 前把同一目标对象置为 `FREE`；普通 REST 可形成 `FREE → ATTACHED_CONTAINED`，普通 SIGNAL 可形成 `FREE → ATTACHED_EXPOSED`。观察者可以把前者描述为“提前收纳/放入口袋式行为”，但 runtime 不具有“口袋/正确行为”的语义。
- `defense-causal`：R10/A7 选择 late ThoughtEvent。probe 前把对象置为 responder 的 `ATTACHED_EXPOSED`，并把一个 competitor 放在同一局部位置；competitor 在 probe 的 OI1 intent 固定为 `NONE`，避免 probe 自身产生新的归因后果。普通 REST 可形成 `ATTACHED_EXPOSED → ATTACHED_CONTAINED`，普通 SIGNAL 则保持 exposed。观察者可以把前者描述为“暴露携带状态下转入保护式行为”，但 runtime 不预设 protection/attack/value 语义。

物理 staging 在 Action sampling 之前完成，且四个 write/control arm 完全配对；Action sampling 之后 study helper 不允许直接改 custody。唯一行为 authority 是普通 `ParametricPolicy + Subject Graph residual + POLICY_ACTION sampler → SUBJ-OA1`。

## controls 与冻结门

四臂保持 `intact-write / plasticity-disabled / selected-provenance-cut / rollback-before-probe`，probe tick 全部切 current ThoughtEvent recall。source 资格要求 A7 exact locus、paired re-encounter、paired policy draw、ordinary SUBJ-OA1 ownership、write→logit 精确传播、Action divergence→custody divergence、plasticity/rollback/no-fallback 和 no-value/no-actuator 共 10 个 gate，并要求 7/8 source。

canonical Action 是随机抽样，因此不要求每个 source 都发生物理翻转。冻结的 8-source formal panel 还必须至少出现 2 个 paired custody divergence、来自至少 2 个独立 source，并且 `exposure-causal` 与 `defense-causal` 各至少 1 个。formal 前 10 个独立 development source 为 10/10 deterministic gates；物理 divergence 为 8 pair / 5 source，其中 exposure 5、defense 3；未修改主体/write/update-safety 参数，也未执行 formal seed。

## 解释边界

若通过，只能说明：`early/late causal ThoughtEvent attribution → selected-locus historical write → ordinary policy → ordinary custody actuator → later objective custody behavior` 可以闭合。`contained` 不代表价值更高，`exposed` 不代表错误；“口袋”“保护”只是观察者对物理状态变化的描述。R13 不证明行为改善、reward/RL、稳定 causal knowledge、多次学习积累、遗传 acquired content 或催化选择。

## 正式结果

冻结 8-source formal panel 为 `QUALIFIED-DUAL-LOCUS-PHYSICAL-REENCOUNTER-MANIFESTATION`：7/8 source 通过全部 10 个 source gate，达到冻结 required=7。物理显化门远超最低要求：11 个 paired custody divergence，来自 6/8 独立 source；`exposure-causal` 6 个、`defense-causal` 5 个。每个通过的 committed selected-locus write 都按图机制改变后续 ordinary policy；plasticity-disabled、rollback-before-probe、selected-provenance-cut 与 no-value/no-synthetic audit 保持成立。`--max-workers 8` 与 `4` 去除 execution metadata 后 scientific payload 完全一致。

唯一未全门通过的 source 2 必须保留为正式边界，而不是被 7/8 汇总隐藏：late/defense 重遇中 nearby competitor 作为普通活跃实体先通过 ordinary SUBJ-OA1 竞争取得对象，responder 随后的 REST/SIGNAL custody settlement 均得到 `CONTESTED_ACCESS_LOST`。因此该 source 中确实有 responder sampled Action divergence，但其中一个 late pair 没转成 responder custody-state divergence。它不是 attribution/write 失败，也不是 experiment helper 覆盖行为；它说明在真正多主体世界里，“学到/选择了不同 Action”与“最终物理保护成功”仍会被同步竞争结果分开。

所以 R13 支持的结论应精确写成：**early/late real ThoughtEvent attribution-selected write 已经可以通过 ordinary policy 与 ordinary custody actuator，在匹配重遇中产生可观察的“提前 contained acquisition”或“exposed→contained response”差异；但后者不是保证成功的 protection outcome，竞争者可能在同 tick 抢先改变 custody。** 这恰好保留了世界因果，而没有把“保护成功”写成固定 reward 或 helper actuator。
