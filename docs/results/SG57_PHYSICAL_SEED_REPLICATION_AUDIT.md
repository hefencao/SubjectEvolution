# SG-57 independent physical-seed replication audit（PSR-01C）

状态：**COMPLETE — STAGE CLOSURE SUPPORTED**  
证据级别：post-formal robustness audit；**不替代或升级 SG-57 formal verdict**。

## 目的

SG-57 formal 每个 selection source 只绑定一个 physical seed。PSR-01C 固定 SG-57 已完成的 8 个 final populations，不重做 selection，以两个结果盲 fresh physical seeds/source 重跑 unchanged SG-38/44 physical geometry，并由不 import experiment/assembler 的 JSON-only assessor独立计算 whole-population signed reweight。

## exhaustive PSR-01 为什么在未解释结果前中止

原 preregistered PSR-01 计划逐实体执行 1448 records。开始执行后仅查看完成数/资源吞吐，在 48/1448 raw records 时停止，**未读取任何 partial effect/outcome**。源码 identity 审计确认该执行对当前 SG-38 是严格冗余：fresh responder 只接收一个 resource0 hereditary scalar，SG-38 只有一个 active value modulation node，而 graph-owned readout 为 `sum(gate*state)/sum(abs(gate))`；单 active node 下 nonzero magnitude精确约掉。

因此结果前另行 preregister PSR-01C：保留完全相同的 frozen population 和 2 fresh seeds/source，只对 population 中实际存在的 positive/zero/negative sign classes各执行一次，再按冻结 class count精确恢复完整 165-entity whole-pop aggregate。旧 48 partial 不进入任何 assessor/evidence。

## 冻结输入

- 8 个 SG-57 formal selection sources；
- final-alive population 总计 165：68 positive、96 zero、1 negative；
- 每 source 两个 fresh physical seeds，与原 SG-57 physical seed 分离；
- 两 worlds：`exposure-causal` / `defense-causal`；
- 两 recodings：`rest-contained` / `signal-contained`；
- 136 sign-class physical records。

## 独立 assessor

`src/se/analysis/subject_vm_sg57_physical_seed_replication_assessor_psr01c.py` 只读取 target/raw JSON：

- 不 import SG-57/SG-44/PSR experiment module；
- positive class 检查 SG-44 causal floor 与 reversal direction；
- zero class必须 exact-null；
- negative class存在时必须 negative direction；
- whole-pop edge/physical aggregate按 frozen class count 精确加权；
- 只有 fixture-healthy cells 才用于判断 aggregate robustness。

## 结果

- 136/136 records complete；
- 8/8 sources support；
- 16 个 fresh physical-seed replicates；
- 32 个 fresh-seed × recoding cells；
- 29/32 fixture-healthy；
- **29/29 healthy cells whole-pop edge/physical aggregate 均 > 0**；
- `negative_healthy_cells = 0`；
- 31/32 cells 的 aggregate 本身为正；唯一 non-positive aggregate 同时 fixture-unhealthy，因此不进入预注册 robustness 判定；
- healthy-cell mean whole-pop edge reweight `0.31579`，physical reweight `0.35880`；最低 healthy cell仍为 edge `0.08962`、physical `0.07440`。

三个 fixture-unhealthy cells 原样保留：

1. source `86853763` / fresh seed `619288258` / `rest-contained`：positive class causal floor fail，但 aggregate仍正；
2. source `575428160` / fresh seed `1399909802` / `signal-contained`：positive class causal floor fail，但 aggregate仍正；
3. source `1235022386` / fresh seed `217337868` / `rest-contained`：positive class reversal direction fail；该 cell whole-pop physical aggregate为负，但属于 frozen contract 定义的 fixture-unhealthy realization。

特别地，SG-57 formal 唯一失败 source `483316320` 在 PSR-01C 的两个 fresh physical seeds × 两 recodings中 **4/4 cells 均 fixture-healthy 且 aggregate positive**。这支持原 SG-57 failed source主要是当时那一个 physical realization 的 fixture-health failure，而不是该 selection population 的特异性 evolved-value integration failure。

## 阶段结论

结合 SG-57 formal 与 TA-01：

> 当前网络已经足以作为阶段性能力边界确认：ordinary lifecycle selection 得到的 bounded resource0 sign composition，在 whole-population 层面接入 SG-44 fixed early/late distributed ThoughtEvent attribution 后，对独立 physical realizations 保持方向稳健；trace 可由 runtime-owned ThoughtEvent/eligibility/learned-edge owner直接审计。

仍不外推为 arbitrary-history attribution、graded value magnitude、完整 evolved graph、一般 value system 或论文级一般 causal attribution。
