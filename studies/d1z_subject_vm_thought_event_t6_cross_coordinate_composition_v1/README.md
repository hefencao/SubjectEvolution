# ThoughtEvent T6：跨 coordinate 历史—当前组合审计

本研究保持 T3～T5 的单一 `latest-prior` selector、统一 ThoughtEvent arena 与真实 parent DAG 不变，审计一个历史 ThoughtEvent coordinate 与一个独立当前 observation 能否经普通 Subject Graph 路径组合为不同 coordinate 的 child ThoughtEvent。

正式图路径为：`parent coordinate 31 → recall transform → history edge` 与 `current signal-1 → observation transform → current edge` 汇入 `tanh integrator → child coordinate 29`。对照包括 no-composition、history-only、current-only zero-history 等成本控制、历史内容置换与 history-routing shuffle。

该研究只资格化固定图中的一次跨 coordinate 历史—当前组合；不授权多个历史 parent、完整思维链、分布式认知、multi-head、retention 或语言。
