# SG-30 controlled-value graph-native temporal attribution

SG-30 服从 `docs/迭代/v0.193_主体图统一能力实验重新对齐.md`，但按当前实验目的暂时绕过 de-novo value formation：**直接使用 controlled-value middleware，把 value interpretation 的不确定性隔离掉，只验证统一 Subject Graph 的归因能力。**

它不是 R10～R13 的 A7-selected write 重跑。A7、ThoughtEvent causal resolver、candidate/current-field、target binder、correct-Action write、observer causal truth 全部不进入 subject path。

## 半程问题

每个 episode 有两个互相独立、都依赖 ordinary ThoughtEvent recall 的 temporal stage：`stage-a` 与 `stage-b`。两个 stage 都执行普通 8-Action categorical policy，并把 sampled-policy causal eligibility 留在同一 Subject Graph 中。两个 stage 都结束后才产生一次 delayed Objective-Fact。

study world 只在 source 条件层固定：该 delayed consequence 由 `stage-a` 还是 `stage-b` 的已经提交 Action 与该 stage 的普通 cue 共同决定。这个 `causal_stage` bit 不进入 observation、ThoughtEvent、graph、feedback carrier 或 eligibility。相同 seed / recoding / arm 的两个 causal world 在**第一次 delayed consequence 生成前**必须有 exact 相同的 cue、sampled Action 与 eligibility 历史。第一次 feedback 之后，两 world 因合法 lifetime learning 进入不同内部状态，后续 history 允许且预期分叉；不得把这种学习后分叉误判为 causal-stage 泄漏。

因此本门真正问的是：在 value sign 已由 controlled middleware 提供后，existing eligibility + feedback plasticity 能否通过多 episode 的真实相关结构，把 retained learning 集中到 causal temporal locus，而不是固定偏向最近 stage。

## 表征与 shortcut audit

- stage 只用两个对称 ordinary signal coordinate / Thought token coordinate 把两个 temporal locus 预先分开；仍保持现有 `max_ingress_paths=1`，按固定 episode phase 一次只开放一个 recall ingress。该 routing 在两个 causal world 完全相同，不表示哪个 stage causal；
- 两个 stage 的 cue 每 episode 构成 exact 2×2 balanced cross-product，互不预测；
- 所有 8 个 Action 始终可选；仅对一个对称 Action pair 加相同 exposure bias；
- formal 必须同时使用两套互不相交 recoding：`MOVE_RESOURCE/MOVE_SOCIAL` 与 `REST/SIGNAL`；
- consequence law 使用 `cue × sampled-Action polarity`，不向主体写入 correct Action；pair 外 Action 给 neutral consequence；
- controlled-value middleware 只把 Objective-Fact `resolution_resource_delta[0]` 作为固定 graph-owned modulation；它不是 evolved value authority。

## controls

- `intact`：完整 temporal history + delayed feedback；
- `feedback-holder-shuffle`：只按 source/episode/entity identity 做严格 derangement，保持 consequence multiset，破坏 holder 对应；
- `zero-recall-content`：保留 ThoughtEvent/recall 成本与时序，只把 recall content 归零；
- `plasticity-write-cut`：先执行普通 feedback plasticity/cost，再回滚本 episode acquired edge delta。

## 允许的结论边界

若 formal 通过，只资格化 **controlled-value 条件下、预分离 temporal graph loci 上的 bounded autonomous attribution**：主体没有收到 causal-stage 答案，但 lifetime learning 能稳定集中到实际决定 delayed consequence 的 thought-mediated temporal stage。

仍不资格：

- de-novo / evolved value；
- 任意历史 ThoughtEvent event-id 的通用自主选择；
- R14～R16 candidate/current-field；
- unrestricted multi-history causal reasoning；
- 一般强化学习或自然生态行为效用。

Development 只用于冻结 formal effect-size 门，不是正式证据。

## execution

每个 `seed × recoding × arm × causal-stage` record 独立原子落盘；execution plan 同时绑定 experiment source SHA，只有同一 source/config/parameters/target identity 才可 resume 已完成 record。`--max-workers` 仅控制并发，不改变 subject/episode/source/arm 数。

## development / formal preregistration

Development sources `33001, 33002` 均显示 early/late causal stage 可分离学习：intact causal gain 约 `0.482–0.488`，development 最大 `|noncausal gain|≈0.158`、holder-shuffle `|gain|≈0.083`，zero-recall/write-cut retained gain 为0；两个 causal world 的 first-feedback prehistory exact。development 仅用于效应尺度观察。

Formal 在查看任何 formal source 前冻结为8个独立 source；每个 source 的两套 Action recoding 与 A/B causal world 都必须同时通过：causal gain `>=0.20`、attribution margin `>=0.15`、causal edge alignment `>=0.25`、`|noncausal gain|<=0.20`、holder-shuffle/zero-recall `|causal gain|<=0.15`、write-cut retained gain/alignment exact zero；最终要求 `>=7/8` source。
