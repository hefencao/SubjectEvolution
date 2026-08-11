# SG-11R12：selected-locus write → 后续普通 policy / Action 显化

## 科学问题

R11 已资格化：A7 选中的真实 ThoughtEvent event-id 可以只依赖该 event 当时普通 Subject Graph 已提交的 eligibility / target / graph proposal，经既有 update-safety、shadow transaction 与 guarded live-write 形成真实 graph mutation。R12 只向前推进一层：**该 mutation 在仍存活时，是否会因果改变之后的普通 policy 分布，并在冻结的独立 formal panel 中实际显化为普通 sampled Action 差异？**

这不是 reward / value / reinforcement utility 实验。write 的方向与幅度仍完全来自历史 Subject Graph provenance；delayed signed consequence 只参与 A7 的 causal event 选择，不进入 write sign/magnitude。

## 为什么 probe 要切 current recall

如果写入后仍继续把 root cue 通过 recall 输入 Subject Graph，那么后续 REST/SIGNAL 差异可能只是“当前还在回忆 cue”，而不是历史 write 的影响。因此四个 arm 在唯一 post-write probe tick 都关闭 recall ingress。除此之外不覆盖 Action、不覆盖 logit、不注入额外 sampler draw，也不绕过 Subject Graph。

probe 仍由普通 `ParametricPolicy + Subject Graph residual + counter-based POLICY_ACTION sampler` 产生 canonical Action。

## 四个 arm

- `intact-write`：selected-locus write 保持到 probe 之后，再按既有 ledger 精确 rollback。
- `plasticity-disabled`：selected historical preparation 保持一致，但 request 禁止 graph mutation。
- `selected-provenance-cut`：只切物理世界预先确定的 causal ThoughtEvent locus provenance；unselected locus 即使仍合法也不得 fallback。
- `rollback-before-probe`：先真正 commit 同一个 selected-locus write，再在 probe 前调用既有 exact rollback；probe 必须回到 no-write distribution / Action。

## development 设计修订披露

最初 development-only 版本把“每个 source 至少出现一次 paired sampled Action flip”作为 source gate。两个 development source 都出现精确的 write→ordinary-policy logit/probability shift，rollback/cut/plasticity controls 也全部成立，但只有一个 source 的单次冻结 random draw 跨过分类边界。该 gate 因而在 formal preregistration 前被判定为把随机抽样运气混入 source 资格。

没有修改 graph、write、update-safety、temperature、output gate、seed 生成或任何主体机制参数。冻结 formal 设计改为：

1. source 资格要求确定性的 write→ordinary policy distribution causal shift 与全部 paired controls，继续要求 7/8 source；
2. sampled ordinary Action 仍必须实际显化，但作为整个 8-source 独立 formal panel 的预注册门：至少 2 个 paired Action divergence，且来自至少 2 个独立 source；
3. 不增加 helper sampler slot，不挑选 random draw，不按 formal 结果改 gate。

## 解释边界

若资格，仅说明：`attribution-selected real ThoughtEvent → own historical graph provenance → guarded write → later ordinary policy distribution → sampled ordinary Action manifestation` 这条传播链存在。

仍不证明：

- write 是“正确”知识；
- reward/value 或固定 scalar reinforcement；
- 行为改善 / utility；
- 多次更新积累成稳定 causal knowledge；
- acquired content 的遗传；
- 催化选择或 chronic selection。

## 正式结果

冻结的 8-source formal panel 结果为 `QUALIFIED-POST-WRITE-ORDINARY-POLICY-MANIFESTATION`：

- 8/8 source 通过全部 7 个确定性 source gate，冻结要求为 7/8；
- 30/32 world×cue pair 形成 actual guarded commit；剩余 2 个 pair 位于同一 source 的 cue=-1，existing update-safety 未形成可执行 update，结果保留；
- 每个 committed pair 的 post-write Subject-VM REST/SIGNAL logit shift 都与 `output_gate × bounded_delta` 的图机制预测精确一致；
- `plasticity-disabled` 保留同一 selected historical preparation 但 graph 不变；
- `rollback-before-probe` 在 probe 前精确回到 no-write distribution 与同一 sampled Action；
- `selected-provenance-cut` 在 unselected provenance 仍存在时保持 no-fallback，并恢复 no-write policy；
- sampled ordinary Action divergence 为 11 个 pair，来自 6/8 独立 source，超过冻结的 `>=2 pair / >=2 source` formal-panel 门；
- ordinary contested-access fingerprint 与 post-write policy random-key fingerprint 均 8/8 source 唯一；
- `--max-workers 8` 与 `4` 去除 `execution` metadata 后 scientific payload 逐字段一致。

这关闭的是**归因写入到后续普通行为生成的因果传播桥**，不是 reinforcement utility。两个 formal source 即使 policy distribution 已改变也没有 sampled Action flip，说明“参数/概率改变”和“某一次随机动作翻转”仍必须区分；R12 的 formal-panel Action 门正是为了避免把单 source 抽样运气伪装成能力门。
