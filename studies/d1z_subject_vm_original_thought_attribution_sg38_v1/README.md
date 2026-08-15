# SG-38 原始 ThoughtEvent 分层归因物理闭环

本 study 直接执行 `docs/迭代/v0.193_思维链分层归因主实验链路.md` 的当前唯一整合门，不再以 acquisition / reproduction / value-selection 代理主实验。

## 问题

物理链保持为：

`直接持有/暴露对象 → 发生争夺 → 对象材料丢失 → 延迟 viability/energy debit → 后续对象重遇行为`

两种 world 只改变真实物理 causal locus：

- `exposure-causal`：争夺在 early custody Action 后立即结算；late “受攻击后” ThoughtEvent 发生在本次损失已经结算之后，因此本次 consequence 的 conditioning event 必须是 early Action；
- `defense-causal`：early 后做 cue-independent physical release，攻击接触存在但结算延迟到 late response 后；late custody Action 重建 relation 并成为 conditioning event。

两个 stage 后才发生客观 energy debit，因此 feedback 对 early / late 都是 delayed。

## 与历史实验的关系

- R10 提供 ordinary world early/late physical causal ground truth；
- R13 提供 later FREE / ATTACHED_EXPOSED re-encounter 的 ordinary custody manifestation；
- SG-30 提供 **已经拆掉 A7** 的 sampled-policy eligibility + graph-owned feedback plasticity。

SG-38 不执行 selected-locus write。`conditioning_custody_event_id` 只作为 observer ground truth，不进入 Subject Graph、feedback carrier 或 update。

## controlled value

失去材料后，study world 对 responder 的真实 `integrity` 扣除 `0.10`，保持“失去→存在性降低”的物理链；controlled-value readout 则只读取这次 ordinary object transfer 的**实际 settled material loss**，并在两个 ThoughtEvent之后延迟写入 `resolution_resource_delta[0]`。没有 loss 时提交同 schedule 的 zero delta。该 carrier 是实际物理转移量，不包含 causal stage、correct Action或write target。

这是 value formation 隔离层：固定的只是 `energy delta → modulation`，不提供 causal stage、ThoughtEvent ID、correct Action 或 write target。positive 结果不能声称 evolved value。

## Action shortcut audit

formal 前必须同时保留两种 custody recoding：

- `rest-contained`：REST→contained，SIGNAL→exposed；
- `signal-contained`：SIGNAL→contained，REST→exposed。

资格对象是 objective contained/exposed behavior，而不是固定 Action 名称。

## development controls

- `intact`
- `causal-recall-cut`：observer oracle 只在 negative control 中切真实 causal stage recall；不向 positive path提供答案；
- `noncausal-recall-cut`：切非 causal stage，检验层位特异性；
- `zero-value`：保留物理链/feedback schedule，但 modulation gate=0；
- `plasticity-write-cut`：普通 feedback plasticity照常执行并付成本，随后回滚本 episode retained edge delta。

Development 只决定 formal 是否可识别与效应尺度；当前尚未冻结 formal threshold。

## execution equivalence

Development prereg 后仅将 probe 从“每 draw clone 一次完整 Simulation”收口为“每 stage clone 一次、draw 间走同一 reset contract”。`development_execution_equivalence.json` 对优化前已落盘 record 与优化后重跑结果做 canonical JSON 对照，结果 exact；该改动不改变 scientific identity。

## defense causal stage timing correction

Development panel 首次执行前发现 defense world 的 early ThoughtEvent 与 late root 会落在同 tick，违反 ThoughtEvent parent 必须严格早于 child 的 runtime 合同。修正为与 exposure world 对称的固定一 tick contest interval：只推进阶段时钟，不增加第三个 policy/credit-bearing decision，也不产生 feedback。该修正发生在任何完整 development assessment 之前。

## counterparty custody interference correction

Defense regression 进一步发现：late probe/decision 中为提供 nearby attacker context 而把 requester 与 responder 共置时，requester 自己的 ordinary REST/SIGNAL 也会触发全局 custody action map，可能先拿走对象，导致 OI1 resolution 不再对应 responder custody。修正仅固定非测试实体的 ordinary policy 到未映射 custody 的 MOVE_SOCIAL；后续 requester OI1 TRANSFER intent 仍由普通 interaction owner结算。该固定不依赖 causal world、value、正确 responder Action或结果。完整 development 尚未 assessment。

## development v1 invalidated before formal

完整 `2 seed × 2 world × 2 recoding × 5 arm = 40 record` 首轮 development **不得作为归因 negative**。`zero-value` 在 8/8 组合把 retained edge 压到0，但 `plasticity-write-cut` 在 0/8 组合归零；直接 trace 又显示，在 SG-38 显式 delayed existence feedback step 之前 edge learned delta 已经非零。根因是 controlled-value node 读取通用 `energy` Objective-Fact，而 ordinary Simulation 的 Action/物理成本也会改变同一坐标，因而产生非预期即时 value-bearing write。

该结果冻结为 `DEVELOPMENT-INVALIDATED-VALUE-CARRIER-SHORTCUT`。下一 revision 只能隔离 Objective-Fact carrier并增加 pre-delayed-write audit；不得把这轮 0/2 qualified source解释成 attribution/network failure，也不得根据 intact effect 调 formal threshold。

## development v2 carrier isolation

v1 shortcut diagnosis 后，实际 body-state `energy/integrity` 都被发现存在 ordinary tick drift，因此不再用自然漂移 body state作为 controlled-value carrier。delayed“存在性降低”仍落实为真实 `integrity` debit，但 controlled-value node只读 actual settled material loss 的延迟 `resolution_resource_delta[0]`。攻击 amount 调整为实质 material loss以符合原始“失去物品”物理语义，而不是微量 trace displacement。每 episode 额外冻结 `pre_delayed_write_l1`：从 episode reset 到显式 delayed consequence 提交前，四条 attribution edge 不得产生任何 learned write；development gate要求 exact 0。

## development v2 result

修正 carrier shortcut 后，`2 seed × 2 physical causal world × 2 custody recoding × 5 arm = 40 records` 完整通过 development 可识别性门：2/2 source、8/8 intact world×recoding 的 physical ground truth / Thought ancestry / pre-delayed-write isolation / causal physical gain / causal edge alignment / recall/value/write controls均健康。该结果只授权冻结 formal；不能用2个 development seed资格化主实验。formal 核心阈值复用 SG-30 frozen strength，不按 v2 数值回调。

## formal preregistration contract

Formal 不改变 development 物理链。8 个全新 source，每 source必须同时通过 `2 physical causal world × 2 custody recoding`。核心强度直接复用 SG-30 frozen attribution thresholds，而不是按 SG-38 development 数值调门：causal physical gain `>=0.20`、attribution margin `>=0.15`、causal edge alignment `>=0.25`、`|noncausal physical gain|<=0.20`、pair Action fraction `>=0.98`；最终要求 `7/8` source。

SG-38 额外要求：physical conditioning ground truth exact；causal Thought ancestry存在；pre-delayed write exact0；causal-recall-cut gain<=0.15且retained edge exact0；noncausal-recall-cut仍达到 causal gain/edge正式 floor；zero-value gain<=0.15且edge exact0；plasticity-write-cut gain与edge exact0；ordinary custody owner负责行为显化。positive 只资格 controlled-value 下的原始物理 ThoughtEvent 分层归因闭环，不资格 evolved value 或 arbitrary event-id attribution。
## formal result

160/160 用户本地 records 已由 frozen authority 独立重组并与上传 report/assessment/execution byte-exact。正式状态 `NOT-QUALIFIED-ORIGINAL-PHYSICAL-THOUGHTEVENT-LAYERED-ATTRIBUTION`，0/8 source。失败并非 causal learning 不存在：32/32 intact combination 的 causal physical gain 与 causal edge alignment 都达到正式 floor，全部结构/value/write controls也健康；失败仅为 `noncausal_physical_gain_bounded` 17/32 与 `attribution_margin` 7/32。下一步只允许诊断有限经验偶然相关 vs 结构性 eligibility 串扰，不放宽 formal gate。详见 `docs/results/SG38_ORIGINAL_PHYSICAL_THOUGHT_ATTRIBUTION_FORMAL.md`。
