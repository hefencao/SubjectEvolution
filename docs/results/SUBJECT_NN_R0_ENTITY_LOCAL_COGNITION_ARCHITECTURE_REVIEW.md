# SUBJECT-NN-R0 entity-local cognition architecture review

证据类别：**ARCHITECTURE SOURCE REVIEW**。本记录没有运行能力实验，不是 development/formal evidence。

## 审查问题

现有 production Subject Graph 能否在不获得正确实体、Action 或价值答案的情况下完成：持久 reproduction Goal → energy feasibility residual → recall/address A 与 A—B relation → reject insufficient A → address viable B → parameterized ordinary interaction → world feedback → 深链训练压缩？

## Source findings

1. `src/se/policy.py` 在 categorical sample 前应用 feasibility mask。资源不足的 `REPRODUCE` 不成为 sampled intent，也没有把 unmet intent / signed energy residual 返回 Subject Graph；因此 Goal-solving chain 在入口处断裂。
2. `src/se/subject_vm/prediction.py` 的 candidate projection 以 canonical Action 为 candidate，且只覆盖 feasibility 已允许的 Action。projection/commitment 不携带 target、resource coordinate 或其它 bounded Action arguments；read-only candidate interpretation 也没有进入 production cognition loop。
3. `InformationObservation` 已持有 `partner_energy` 与 `partner_mask`，但 `build_objective_input_ports` 的固定 SubjectVM ingress 不消费这些结构。普通图无法比较 A/B 当前 resource support。
4. stable partner/target identity 没有进入普通 Subject Graph working state；graph-owned target projection 当前只服务 `SIGNAL`。SHARE、REPRODUCE 与一般 interaction 没有 graph-owned generic target reference。
5. `src/se/subject_vm/recall_request.py` 把 request token threshold 化为 `requested: bool`，每实体只有一个 query。Shared Recall 一次只返回一个 event，request 只能排除一个 event ID，ThoughtEvent core 没有供图使用的 bounded entity/relation working-set reference。
6. `src/se/runtime/subject_vm_activation.py` 的 MS0/MR0 loop 只对 `requested=true` rows 继续；`request is None` 或 requested count 为零写成 `stopped_no_request`。这是一条 scheduler 分支，不是 Goal completion evidence。
7. `src/se/subject_vm/activation.py` 对 Thought token / Action contribution 按 output port 聚合，不能保留多个 graph output 的 causal emission order；配置虽允许多宽 `node_state_width`，现执行路径只使用 state coordinate 0。
8. existing node/edge plasticity 与 PRED-PC0 step-local transport可作为学习底座，但 production runtime 尚未把 addressed multi-operation solving trajectory 与后来可行 candidate/world feedback组成可验证的 depth-compression loop。

## 结论

结论是 **ARCHITECTURE GAPS IDENTIFIED / COMPLETE CHAIN NOT IMPLEMENTED**。当前瓶颈不是是否再加一个 assessor，也不应通过数值 priority slots 或 adapter argmax 解决。最小恢复方向是：

```text
ordered cognition operation carrier
-> bounded entity/relation working set
-> Action + target + bounded arguments candidate
-> pre-mask prediction / feasibility residual return
-> ordered recall/prediction/policy loop
-> trajectory credit and depth-compression qualification
```

其中 graph emission/cognition ordinal 的顺序承担 priority；低成本 cognition 由 fixed budget/world boundary 截断，不新增 semantic stop。每个 runtime 切片仍须单独通过 existing-mechanism inadequacy gate，不能由本 source review 自动视为 admitted。

## Claim boundary

本证据只支持重新排序研发与冻结架构验收合同。它不支持实体已会选择 A/B、一般 solver/planning、内生 value、Goal 语义、深链压缩、social knowledge correctness、Desire 或 topology evolution。
