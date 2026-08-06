# SG-03 treatment-free pre-source admission 冻结结果

单一 read-only admission history 在 3/3 source 中找到冻结规则下的 ledger-backed candidate，并从 source 前一步的同一 full checkpoint 分裂 live/control。四个 replay 分支中的 source event、context、association、modulation、binding、eligibility 与 bounded delta 全部精确复现；live commit、control reservation 与 rollback 也全部成立。因此上一轮的 pre-source branch-history contamination 已被消除。

固定 32-tick post-source schedule 下，seed 12401 达到完整 `KEEP_ELIGIBLE` support；12307/12308 各只有 1 次 matched/post-rollback re-encounter，且没有 source-attributed nonzero expression，结果为 `UNRESOLVED`。整个 panel 为 `UNRESOLVED`，不授权延长窗口、bounded persistence 或 permanent retention。
