# Reciprocal supply / mixed parentage / ancestry source-first review v1

本 bundle 是 `REVIEW_LOCAL_RECIPROCAL_REPRODUCTION_SUPPLY_SCALE_MIXED_PARENTAGE_ANCESTRY_SOURCE_FIRST` 的 zero-Simulation 可复验载体。

它 checksum-bind v0.471 的 frozen opportunity summary，只把 primary `NONZERO` 作为预注册分类，并把观察到的稀疏尺度当作描述性约束；不增加结果后“足够/不足”阈值，也不扩 pairing radius、donor pool、population density 或 world geometry。

源码审计覆盖 ordinary accepted birth producer、现有 all-or-none two-parent sidecar、EntityState immediate parentage、SubjectVM birth heredity dispatch、committed `last_birth_allocation` 和 legacy Selection/progress owner。正式设计选择：

- mixed 1/2-parent：稀疏 request-indexed two-parent override sidecar；
- ancestry：从 committed BirthAllocationPlan 物化 bounded per-birth ancestry event；
- natural pairing producer、Selection/V7、environment/mate policy 均继续 HOLD。

下一工程单元只补这两个通用 prerequisite，不接入 natural mate producer。
