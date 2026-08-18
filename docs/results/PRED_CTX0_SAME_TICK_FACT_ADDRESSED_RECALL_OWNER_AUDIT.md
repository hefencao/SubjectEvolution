# PRED-CTX0 — same-tick fact-addressed ThoughtEvent recall owner/source audit

状态：**OWNER/SOURCE AUDIT — EXISTING OWNERS SUFFICIENT, ROUTE GAP IDENTIFIED**

## 1. 审查问题

PRED-OE0 已证明 ordinary production prediction 能从连续直接后果经验学习，但不能据此声称 prediction context 已经拥有足够长的历史状态。当前需要先区分：

- 是否缺 memory owner；
- 是否缺 same-tick recall ingress；
- 是否只是已有 memory 与 current fact 之间缺少 pre-activation addressing route；
- 是否必须为了 recall 再执行一轮完整 Subject Graph。

本审查不评价 value，不授权 multi-horizon predictor、planner、Q/action-value owner、relation-value ontology 或 topology evolution。

## 2. 已有 owner

### 2.1 ThoughtEvent memory / recall ingress 已存在

`SubjectVMThoughtEventArena` 已按 subject 保存 bounded strict-prior ThoughtEvent token；`SubjectVMRuntime.activate()` 在 live `execute_activation()` 之前完成 recall selection，并把 recalled token 与本 tick `input_values` 一起送入同一次 activation。

因此现有 production 时序已经是 **same-tick recall ingress**，不存在“必须等下一 tick 才能读取 prior ThoughtEvent”的 owner 缺口。

### 2.2 当前 selector 的真实缺口

现有 `select_latest_prior()` 明确为 deterministic latest-prior selection，并在源码合同中声明 T3 **deliberately has no learned query**。选择只依赖：

- subject row；
- strict-prior tick；
- latest tick / event id tie-break。

它完全不消费本 tick current Objective/Input fact。

所以当前真实路径是：

`latest strict-prior token + current fact -> same-tick Subject Graph`

而不是目标路径：

`current fact -> address strict-prior memory -> selected token + current fact -> same-tick Subject Graph`。

### 2.3 Content-address primitive 已存在但时序位置不对

`select_delayed_association_candidate()` 已提供 bounded deterministic cosine content addressing，可在 historical token 上按 content score + time tie-break 选择候选；它证明项目不缺“内容寻址”这一计算 primitive。

但该 route 的 `current_token` 来自已经执行完 graph activation 后产生的 thought token，因此不能用于 **live graph activation 之前** 的 current-fact-driven recall。直接复用其现有调用时序会回到用户指出的一轮等待/错位问题。

## 3. 最小 route 判定

不需要新增：

- 第二个 memory owner；
- 第二张 cognitive network；
- relation/value selector；
- multi-tick raw-fact queue；
- 每 tick clone 整个 `SubjectVMStorage` 再跑一次完整 graph 的 sandbox predictor。

最小缺口可以由已有 owner 组合：

1. 当前 `build_objective_input_ports()` 已生成 value-neutral、基本归一化的 pre-action current input；
2. ThoughtEvent 仍保存历史 graph-produced token 作为 recall content；
3. 仅给**真正被保留的 ThoughtEvent**附加一个 pre-action input/address key，不建立独立逐 tick fact history；
4. 下一次 activation 前，以本 tick current input 对 strict-prior ThoughtEvent address key 做 deterministic bounded content address；
5. 选中的仍是历史 graph-produced token；
6. token 与本 tick current input 一起进入原有 live graph activation。

目标时序：

`current normalized fact -> ThoughtEvent address -> historical graph token + current normalized fact -> live Subject Graph -> prediction/cognition/policy`

这避免额外的一整轮 graph execution，同时保留“历史内容是整张 Subject Graph 当时产生的 token”。

## 4. 科学边界

address key 只能承担**寻址**，不能承担 value：

- 不加入 friend/enemy/trust/importance/reward 标签；
- 不按 outcome 好坏、survival、Action correctness 加权；
- 不允许 current-tick / future event 被选为 parent；
- 不改变 legacy latest-prior schema 的默认行为；
- 不因为 similarity 高低直接改变 Action 或 prediction value；similarity 只决定读取哪个 strict-prior token。

这也不是“保留一堆 tick 事实”：address key 只附着在已经被 ThoughtEvent arena 保留的稀疏记忆条目上，生命周期与 memory owner 相同。

## 5. Relation / Fact Adapter 并行审查边界

本轮 source audit 同时确认但不合并实现：

- `SocialSystem` 仍以 `trust/familiarity/last_interaction` 等固定低维语义字段拥有关系；Subject VM interaction reception 虽保存 `relation_id/event_id/entity identity`，但这些身份目前刻意不向 Subject Graph 暴露。后续 relational Objective-Fact/address route 有独立缺口，但不与 recall timing 一次重构。
- 16D current input 已由 `build_objective_input_ports()` 做 coordinate-specific neutral scaling；而 21D prediction/feedback Objective-Fact 仍主要是 raw physical delta + global `fact_clip`。因此跨 fact 数值尺度首先属于 consequence Fact Adapter 合同问题，后续单独审查，不在 PRED-CTX0 中修改 prediction/value head。

## 6. Admission 结论

**允许 PRED-CTX0 作为 existing-owner route 进入实现。**

它解决的 unexplained observation 是：已有 same-tick recall ingress 只能 latest-prior，无 current-fact query；已有 content-address primitive 又位于 post-activation 时序，不能满足 pre-activation same-tick recall。

实现必须 default-disabled / opt-in，legacy T3 latest-prior byte/behavior semantics 保持不变。先做直接 timing/address/no-future-leak/legacy-compatibility 测试，再决定是否需要正式长 tick 学习实验。
