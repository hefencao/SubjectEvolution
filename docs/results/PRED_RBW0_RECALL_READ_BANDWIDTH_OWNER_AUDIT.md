# PRED-RBW0 ThoughtEvent recall read-bandwidth owner/source audit

状态：**OWNER/SOURCE AUDIT — NEW ROUTE ADMISSION JUSTIFIED**。本文只记录为什么需要一个新的 opt-in recall ingress schema；不把实现 smoke 当成科学资格。

## 观察

PRED-CTX0 已证明 current normalized fact 可以在同一 live activation 前选择相关 strict-prior ThoughtEvent，但当前 forward recall 的读取带宽仍被三层合同限制：

1. `SubjectVMThoughtEventRecallConfig` 的 legacy validator 要求 `max_ingress_paths == 1`；
2. `SubjectVMStorage` 会按该上限 neutralize excess recall paths；
3. `SubjectVMRuntime.activate()` 对超过一个 recall ingress path 显式报错。

与此同时，ThoughtEvent arena 保存的是完整 continuous graph-produced token；`node_recall_port/node_recall_gate` 本身也是逐 node 的通用 port/gate 结构，activation executor 已天然支持多个 node 各自读取不同 token coordinate。真实缺口因此不是新的 memory owner，也不是 token 不存在，而是 legacy T3/PRED-CTX0 schema 把读取带宽冻结在 single path。

## 为什么已有机制不足

- retained graph state 只能补充持续内部状态，不能让一个已选历史 token 的多个 latent coordinates 同时回到当前 graph；
- PRED-CTX0 只改变 memory selection/addressing，仍继承 single ingress；
- delayed token-similarity association 解决的是历史 token selection/query，不解决 selected token 的 live ingress bandwidth；
- 每 branch 新建 recall network 会破坏 ThoughtEvent arena 的单一 memory ownership。

因此需要的最小新机制是 **同一 selected ThoughtEvent 的 bounded multi-coordinate ingress route**。

## Owner 边界

- ThoughtEvent arena 继续唯一拥有历史 token、event identity 与 selection；
- SubjectVMStorage 继续拥有 `node_recall_port/node_recall_gate`；
- activation executor 继续拥有实际 node accumulator ingress；
- 新 schema 只放宽 bounded path count，不引入 goal/desire/value semantic coordinate；
- legacy `single-latest-prior...` 与 `single-fact-addressed...` schema 保持严格 single-path；
- multi-coordinate parent DAG 仍只记录一个 historical event identity。由于多条 signed gate 无法无损压成一个 scalar，new schema 的 `parent_weight` 只作为 non-zero lineage sentinel；逐 path gate/contribution 仍由 graph storage/contribution trace 审计。

## 不在本门内

- multi-history merge；
- branch-conditioned latent token query；
- predictor failure recall；
- cognitive microsteps/planner；
- Goal owner；
- relational Objective Facts / Fact Adapter；
- general value/Q；
- `TOPO-T0`。
