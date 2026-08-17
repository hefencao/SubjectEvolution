# SG-57 关闭前 ThoughtEvent attribution trace audit（TA-01）

状态：**COMPLETE — DESCRIPTIVE OBSERVER AUDIT**  
证据级别：post-formal / stage-boundary audit；**不替代 SG-44/SG-57 formal，也不扩展 arbitrary-history claim**。

## 目的

在不改变 SG-38/44 Subject path 的前提下，把原来只在最终 aggregate 中可见的 early/late attribution 展开成 runtime-owned ThoughtEvent tick、feedback lag、eligibility 与逐 feedback learned-edge alignment delta。该 audit 只回答“当前 bounded two-locus attribution 的实际时间位置和 credit 分布是什么”，不新增 selector/read-head，也不声称能在任意历史 ThoughtEvent 中检索正确事件。

## 冻结设计

- exact reuse SG-44 的 8 个 formal seeds；
- `exposure-causal` / `defense-causal`；
- `rest-contained` / `signal-contained`；
- controlled-value `intact`；
- 32 records，48 training episodes/record，共 1536 episodes；
- instrumentation 只包裹 observer；同 seed 的 instrumented 与 plain SG-38 record 已做 dict-exact 等价测试。

## 结果

32/32 records 完整，1536/1536 episodes 可恢复 early/late Action-ThoughtEvent identity/tick 与 delayed feedback tick。381 episodes 实际 routed feedback。

### 1. ThoughtEvent lag 是固定 two-locus，而不是任意历史分布

Action-ThoughtEvent 到 feedback 的 lag：

- causal：`1 tick` 768 次、`2 ticks` 768 次；
- noncausal：`0 tick` 768 次、`3 ticks` 768 次。

root/context ThoughtEvent 到 feedback 的 lag：

- causal root：`2` / `3 ticks` 各 768；
- noncausal root：`1` / `4 ticks` 各 768。

因此当前能力边界应继续写成 **bounded early/late two-locus distributed attribution**，而不是 arbitrary-history / arbitrary-tick attribution。

### 2. Credit 是 causal-biased distributed reweighting，不是 one-hot credit

在 381 个 routed-feedback episodes 中：

- causal stage incremental alignment signed sum：`12.9449318051`；
- noncausal stage signed sum：`1.30001535546`；
- 若仅看 net-positive signed credit，causal 占约 `90.87%`；
- 但 causal absolute-change share 只有 `46.32%`，因为 secondary stage 同样发生较大的正/负重排；
- episode-level `causal signed delta > noncausal signed delta`：`251/381 = 65.88%`。

所以不能把 `46.32%` 解释成“归因准确率”，也不能把 `90.87%` 解释成 one-hot causal selection accuracy。它们说明的是：**最终净方向强烈偏向 causal locus，但学习过程中 secondary locus 也承担 substantial signed/anti-aligned redistribution。**

### 3. 最终行为/edge 仍稳定偏向 causal stage

32/32 records：

- final causal physical gain > noncausal physical gain；
- final causal edge alignment > noncausal edge alignment。

跨 32 records 的均值：

- causal physical gain `0.46875` vs noncausal `0.06120`；
- causal edge alignment `0.40453` vs noncausal `0.04063`。

这与 SG-44 的 formal conclusion 一致，同时把“distributed”具体化：逐 feedback credit 并非总由 causal locus占绝对变化多数，但累积后的 signed edge/behavioral reweight 明确随 causal world 定向。

## 独立核对

另用不调用 TA-01 assembler 的 raw-JSON-only 一次性汇总重新计算 lag histogram、signed/absolute credit、episode direction 和 record-level physical/edge direction；结果与 frozen report 数值一致。独立摘要存于：

`studies/d1z_subject_vm_thought_attribution_trace_audit_ta01_v1/final/independent_raw_only_summary.json`

## 结论边界

TA-01 支持：

> 当前 SG-44/57 attribution 是一个可从 runtime-owned ThoughtEvent/eligibility/learned-edge trace 直接审计的、因果偏置的 early/late distributed reweighting mechanism。

TA-01 不支持：

- 任意历史 ThoughtEvent addressing；
- continuous arbitrary-lag credit distribution；
- top-k causal Thought selector；
- knowledge attribution vs feedback plasticity 的贡献比例；
- 论文级一般 causal attribution claim。
