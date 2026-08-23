# X/Y→A→B 中性自然轨迹 recording-only panel

该 study 复用已有 ObjectiveItem trajectory runner，只扩大固定 seed/tick horizon，
并在 observer 侧记录 live working-set 的显式 relation event/source/target sidecar、
birth/death lifecycle 与 residual-stage presence。`X/Y→A→B` 是结果描述的简称，不是
运行时角色，也不是生成目标或资格硬门。

所有 candidate 仍按显式 `policy_intent_id`/`intent_id` 与同 tick `ObjectiveEvent.entity_id`
做唯一 proposer join；relation endpoint 只接受 owner 已验证的 stable identity，row/slot
不匹配直接丢弃。缺失 residual 会区分 lifecycle-marked absence 与 unknown absence，不能
由 observer 猜测原因。

正式 panel 使用 preregistered seeds `92101..92116`、每个 source `512` ticks；结果目录
应置于仓库外。既有窄 R3/E2/E3/E4/E5/R5、SHARE/pre-mask、ObjectiveItem continuation、
旧 width-74/feedback panels 与 provenance/lifecycle 实现继续作为 fallback/control/对照。
