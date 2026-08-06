# SG-03：treatment-free pre-source admission

本研究先在单一 `read-only-control` admission history 中按冻结规则发现首个 ledger-backed source candidate，并保存该事件前一步的完整 checkpoint。随后才从同一 checkpoint 分裂为 guarded-live 与 read-only-control，保证 source 前不存在两臂 treatment-history 差异。

source event 必须在四个 replay 分支中逐项复现；后续 32 tick matched/disjoint recurrence 只用于非标量三态 retention evidence contract。`KEEP_ELIGIBLE` 也只允许另立 bounded persistence qualification，不授权永久 retention。
