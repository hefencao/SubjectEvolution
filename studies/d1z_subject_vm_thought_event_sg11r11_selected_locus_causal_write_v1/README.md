# SG-11R11：归因选中真实 ThoughtEvent 的因果写入显化

R10 已证明普通延迟 consequence 会在 `exposure-causal / defense-causal` 两个物理世界中分别回到 early / late 的真实 ThoughtEvent locus。R11 不再新增归因 scorer，而是问下一层：**被 A7 选中的真实 ThoughtEvent，能否成为一次真实 Subject Graph guarded write 的精确历史来源？**

## 写入所有权

R11 不使用旧 SG-11B panel score。A7 只给出 causal Action event identity；该 identity 必须与真实 ThoughtEvent 同 event-id。随后只读取该 event 已由普通 Subject VM trace 提交的：

- local eligibility；
- exact target binding；
- graph-produced family proposal。

它们进入既有 update-safety、shadow transaction 与 guarded live-write ledger。A9 signed consequence、requester damage、failure reason、evaluator conditioning event ID、reward/value/fitness 均不进入 update sign/magnitude。

普通 REST readout node 本身被赋予已有 `LOCAL_ELIGIBILITY_FLAG`；eligibility 仍由普通 activation 产生，study helper 不直接写 eligibility/binding/proposal metadata。

## 三个 arm

- `intact-write`：A7 selected event 的 historical provenance 准备并提交 guarded write，随后按既有 rollback window 精确回滚。
- `plasticity-disabled`：与 intact 保持同一 selected-event preparation，但 exact-event request 禁止 ledger mutation。
- `selected-provenance-cut`：只在物理世界预先决定的 causal stage 切掉 modulation-request trace contribution；unselected locus 的 ordinary provenance 可以继续存在，但不得 fallback。

## 双层显化

`exposure-causal` 必须由 A7 选择 early ThoughtEvent；`defense-causal` 必须选择 late ThoughtEvent。两者各自保留独立历史 eligibility/proposal，所以其 shadow candidate delta 必须不同。actual ledger event identity 必须精确等于 A7 selected ThoughtEvent event-id，而不是 latest/unselected event。

## 解释边界

通过只资格化：`real ThoughtEvent locus -> ordinary historical proposal/eligibility/target -> bounded guarded write`。它仍不证明该写入形成了持久因果知识，也不证明后续 policy/Action 已改变；credit 的“正负/大小”、reward/value、遗传 acquired content 与催化选择仍未授权。下一层才应检验这一 selected-locus write 是否能显化为后续普通行为变化。

## 正式结果

正式 8-source panel：`7/8` source 通过，冻结要求为 `7/8`，因此结果为 `QUALIFIED-SELECTED-THOUGHTEVENT-CAUSAL-GUARDED-WRITE`。A7 精确 real-ThoughtEvent locus、ordinary committed provenance、selected-provenance cut no-fallback、rollback 与 no-value/no-SG-11B 输入均为 8/8；actual guarded write、selected/unselected graph-produced candidate delta 与 plasticity-disabled paired preparation 为 7/8。唯一未通过 source 的 cue=-1 ordinary graph proposal×eligibility 候选低于既有 `min_abs_delta=0.005`，update-safety 正确返回 `update-not-proposed`；未修改阈值、seed、target 或 gate。`--max-workers 8` 与 `4` 去掉 execution metadata 后 scientific payload exact。

该资格只证明 **A7 selected real ThoughtEvent → 该 locus 自身 ordinary historical eligibility/target/proposal → bounded guarded write**。它尚不证明该写入在后续 ordinary policy/Action 中产生学习显化，也不授权 consequence-value credit、reward、RL、遗传或催化选择。下一门为 R12：检验 selected-locus write 是否因果改变后续普通行为。
