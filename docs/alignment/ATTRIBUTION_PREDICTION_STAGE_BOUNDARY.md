# Attribution / prediction stage boundary

> **ACTIVE ALIGNMENT AUTHORITY.** Cross-iteration boundary preventing attribution qualification from silently expanding into prediction/generalization/topology claims. The legacy iteration source remains for history.

## 1. 本文档职责

本文档冻结当前阶段与后续网络结构阶段的职责边界，避免为了某个实验 gate 过门而提前向 Subject Graph 增加预测层、泛化层或新的拓扑机制。

历史 SG-38 formal target 已绑定 `v0.193_思维链分层归因主实验链路.md` 的 SHA，因此那份历史 authority 不做事后修改；本文件从 SG-44 起拥有新的语义与阶段边界。

## 2. 当前阶段的根目标：测清现有网络的能力边界

当前 ATTR 阶段的目标不是把网络改成某个 benchmark 的最优形态，而是回答：

> **在不增加新的预测层、泛化层、多历史 attention/read-head 或拓扑重构机制时，现有 Subject Graph + ThoughtEvent + graph-owned value/modulation + eligibility/plasticity 到底能完成多大程度的思维链归因？**

因此当前阶段原则：

1. 不为了通过实验增加新网络层；
2. 不把 probe 的离散读数误写成主体内部必须离散选择某个 ThoughtEvent；
3. 不以 secondary/nonprimary credit 非零本身判失败；
4. 优先通过 observer、intervention 与 world causal reversal 测现有表示的能力边界；
5. 当前 negative 应定位“现有网络边界在哪里”，而不是自动触发 architecture expansion；
6. 只有能力边界已经明确，并且后续泛化/预测目标也需要同一结构时，才讨论新增通用网络 substrate。

## 3. “归因到哪一层”的正确语义

实验中的 early / late probe 是 observer 对分布式内部状态的读数，而不是主体内部的 winner-take-all selector。

更准确的能力语义是：

```text
多个 ThoughtEvent token / 历史网络形态 / retained graph states
                ↓
        同时保留不同 credit 权重
                ↓
当前价值评估、上下文与这些历史权重共同参与 graph computation
                ↓
              Action routing
```

因此：

- 一个结果可以由多个历史因共同贡献；
- 每个因可有不同权重；
- secondary cause 非零不自动等于串扰；
- 当 world 的真实 causal structure 改变时，**相对权重和行为贡献应该跟着重排**；
- intervention 应显示与当前 world 更相关的历史层位具有更大的功能贡献；
- probe 所说“归因到 early / late”只是 dominant / relative contribution 的可审计读法。

## 4. 对 SG-38～43 的重新定位

### SG-38

SG-38 原始物理链与 controls 仍是有效 evidence。旧 formal 的 `0/8` 只能保留为：

> `NOT-QUALIFIED` **under the historical exclusivity-oriented gate**。

它不能继续被解释成“原始思维链归因能力失败”，因为旧门把较大的 noncausal/secondary gain 本身视为失败。

已有 frozen SG-38 records 显示：

- causal physical gain / causal edge alignment 32/32 过旧正式 floor；
- causal-recall cut、other-stage cut、zero-value、write-cut 与物理 owner controls健康；
- world 从 exposure-causal 改为 defense-causal 时，需要用**early-vs-late 相对 credit / behavior 的跨 world 重排**重新判断能力边界。

### SG-39～43

SG-39～43 的 raw mathematical/engineering results全部保留，但它们属于：

> **在旧 exclusivity gate 下，对“如何把 secondary credit 压小”的诊断旁支。**

这些结果不能自动解释为网络更聪明，也不能继续授权 shared runtime 修改：

- SG-39：经验增加并不会自动使旧 noncausal metric趋零；
- SG-40：prior-mean centering不足；
- SG-41/42：step normalization/exponent存在 causal-signal vs sparsification tradeoff；
- SG-43：zero-target counterevidence在旧门下显著 sparsify secondary credit，但这可能同时删除合法次级因，因此其旧 prereg `formal_authorization=true` **从本语义修正起暂停，不再授权 formal/production**。

它们仍可用于理解当前 Hebbian/additive plasticity，但不再作为 ATTR 主线优化目标。

## 5. SG-44：当前能力边界的正确实验

SG-44 不修改任何 Subject Graph runtime。它继续使用 SG-38 的真实抢夺世界与 controls，只改变 observer qualification semantic：

### 5.1 credit distribution reconstruction

对同一 seed + custody recoding：

- exposure-causal：early 是 causal，late 是 secondary；
- defense-causal：late 是 causal，early 是 secondary。

由 frozen edge alignment 重建：

```text
E_edge = early_edge - late_edge in exposure-causal
D_edge = early_edge - late_edge in defense-causal
edge_reweight = E_edge - D_edge
```

如果 world causal structure 从 early 转到 late，`edge_reweight > 0` 表示内部 credit distribution发生正确方向重排。

physical behavior 同理：

```text
physical_reweight =
    (early_behavior - late_behavior)_exposure
  - (early_behavior - late_behavior)_defense
```

### 5.2 qualification 不要求 secondary=0

SG-44 不再要求：

- noncausal edge ≈ 0；
- noncausal physical gain ≈ 0；
- attribution margin 单 world 必须超过 exclusivity threshold。

仍要求：

- 每个 world 的 causal physical gain 与 causal edge 至少达到 SG-30/38 已冻结的基本表达 floor；
- world reversal 后 edge distribution 与 physical contribution 都按正确方向重排；
- 两种 REST/SIGNAL recoding 都成立；
- causal-stage cut 破坏对应 causal contribution；
- other-stage cut 保留 causal contribution；
- zero-value / write-cut collapse；
- A7 / causal-stage identity / correct Action / write target 不进入主体。

这测的是**现有网络能否分布式地表示并功能性区分历史因的相对贡献**，而不是逼网络做离散历史选择。

## 6. 预测层与泛化学习：明确后置

显式 prediction layer 暂不进入 ATTR-01。

原因不是认为预测不重要，而是预测层将同时涉及：

- 哪些 graph node / subgraph 承担预测表示；
- prediction target 如何跨 Objective-Fact / context 复用；
- learned representation 如何在新任务迁移；
- topology growth / pruning / rewiring 如何形成可复用中间结构；
- ThoughtEvent 与长期抽象表示如何共享或分离；
- 泛化学习如何避免固定任务语义写死进图。

这些问题与“泛化学习 + 拓扑结构”高度耦合，应在现有归因能力边界冻结后统一设计。若当前 ATTR 实验已经证明 existing graph 能完成一定程度的 distributed credit assignment，就更没有理由为了当前 benchmark 提前插入 prediction layer。

## 7. 阶段推进规则

1. 先完成 SG-44 distributed-attribution formal，冻结现有网络能力边界；
2. SG-44 positive 只说明当前图已有 bounded distributed attribution，不代表预测/泛化完成；
3. SG-44 negative 先说明现有表示在哪类 causal reversal / intervention 上失效，不自动新增层；
4. ATTR-01 能力边界冻结后，才恢复 VAL-01 与后续 PRED/GEN/TOPO 设计；
5. PRED/GEN 阶段如新增预测结构，应以**跨任务泛化和拓扑复用**为目标，而不是只为抢夺 benchmark 过门。

## 8. SG-57 后的阶段边界

SG-57 已在结果前冻结的 7/8 source gate 下资格 whole-population evolved resource0 sign-carrier → SG-44 physical ThoughtEvent compositional integration。至此 ATTR + bounded evolved-value integration 的当前能力边界冻结；后续架构工作不再以“让抢夺归因 benchmark 过门”为理由修改归因网络。

PRED / GEN / TOPO 现恢复授权，但仍必须遵循：先 P0 ownership/storage contract，再 P1 fixed-topology neutral consequence prediction，再 G0 informed cross-binding transfer，最后才是 T0 birth-time topology variation。


## 9. LQ1/LQ1F 是归因边界精炼，不是重新授权架构扩张

ATTR-LQ1 development `7/8` 与其 LQ1F formal confirmation只精炼 controlled-value robbery fixture 内部的 measurement/identifiability：把 distributed stage credit、final sampled Action mapping、per-world physical manifestation拆开验证。无论 formal正负，都不得以 cross-world finite Bernoulli effect magnitude 的符号为理由新增 prediction/Q/planner/topology owner；fresh formal `73801..73808` 只允许在既有图与既有 policy path 上确认当前能力边界。

## ATTR-LQ1F formal boundary after intermediate ThoughtEvent attribution review

Post-IT0 attribution review has now reached a bounded negative rather than a new owner requirement. ATTR-IE0 remains sufficient evidence that deeper internal cognition can leave existing local eligibility consumed by later delayed feedback. LQ1F does **not** formally qualify a stronger mapping from retained ordinary context to unique original early/late decision time, because that persistent context remains causally active in later ordinary policy decisions and is legitimately re-marked.

Prediction work therefore must not interpret a persistent retained-state eligibility mark as a unique historical ThoughtEvent label. Conversely, this negative does not require prediction to wait for a new attribution network before using already-qualified Shared Recall/microstep/internal ThoughtEvent substrates. Any later learned-depth/stop or natural-task training study must keep the distinction explicit:

- current persistent-state causal contribution;
- historical internal/ThoughtEvent provenance;
- delayed-feedback local eligibility;

are related but not interchangeable identities. No successor experiment is authorized by the LQ1F result itself.
