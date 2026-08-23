# ObjectiveItem continuation recording-only panel

这是一个独立的、study-local recording-only 面板，用来检查现有通用
`ObjectiveItem` owner 是否在有限的 role-neutral 随机 Subject Graph 中真正暴露
结构 continuation。它复用已有 ordered fact-carry panel 的 world、candidate、
residual、recall、arbitration 与 observer 接缝，只把 activation input schema
切换到已经准入的 `objective-item` ABI，并为 item reference 配置四个中性 token
port。

面板不预装 X/Y/A/B、Goal、energy-good、正确 target、priority、selector 或
solver。首个 candidate 是否写入一个 owner-issued item、后续 graph 是否引用
该 item、以及 parent provenance 是否继续存在，全部由随机 graph 与普通 runtime
自然决定。空、静默、冲突、stale、失败和无法 join 的记录照常保留。

面板报告完成后，可用 `analyze_target_switch.py` 做独立 observer-only 诊断：它只接受
唯一 `intent_id → ObjectiveEvent.entity_id` proposer join，并检查同一稳定 proposer
在 ordinary targeted failure 后是否于更晚 tick 发出不同非零 target。它不向
SubjectVM/world 回流，也不把 switch 或 zero switch 当资格门。

另有 `analyze_candidate_trajectory.py` 观察更宽的 graph candidate 面：ordinary 与
non-ordinary candidate 都保留，按显式 policy/intent provenance 连接 proposer，并独立
记录 target transition、negative residual 与 residual sidecar unavailable。该分析只描述
局部结构迹象，不把 transition 解释成 Goal、solver 或自然 `X/Y→A→B`。

旧的 v0.232 ordered panel 与 R3/E2/E3/E4/E5/R5、v0.224 SHARE/pre-mask 等
窄实现不被替换；它们仍作为 fallback/control/对照。
