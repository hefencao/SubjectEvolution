# CAT-S1：固定机会预算的受控催化选择梯度

CAT-S1 是 CAT-S0 正式 negative 之后的新独立预注册阶段，不修改 CAT-S0 的 seed、门限、结果或 assessment。

CAT-S0 的 9 个冻结 source gate 中有 8 个是 8/8，通过失败集中在 `always-exposed` 的 240-cycle 长程衰退门（3/8）。源码与正式结果联合审查发现两个 helper confound：pressure entity 没有资源/繁殖但仍支付普通 maintenance，导致 nominal 3/4 contest 在长程中因 requester 自身饥饿而衰减；同时 helper 对每个 alive focal 注入一次 material opportunity，使出生自动增加世界总资源供给。

CAT-S1 不通过调 CAT-S0 gate 或 access/cost 参数来 rescue。它保留 CAT-S0 的 0.95/0.12 access、0.02 containment maintenance、0.03 requester integrity consequence、0.05 material、0.012 base maintenance、3/4 contest 与 120/240 horizon，仅重构受控 helper：

- 每 cycle 最多固定 32 个 opportunity slot，总供给不随 focal population 增长；
- pressure 初始 energy 固定为 5.0，因此单独的 240-cycle base maintenance 不能使其死亡；
- pressure 不 respawn、不动态 rescue，成功 response 造成的真实 integrity consequence 仍可使 requester 死亡；
- focal 超过 32 时，32 个 opportunity 由固定 hash rank 在 alive focal 中选择，不增加 opportunity 总数；
- 所有 access、material、energy/fertility、birth/death 仍走既有 runtime owner，没有 scalar reward。

development seed 1777/1888 已在 formal target 冻结前披露并排除。两者都出现相同方向：context-effective 明显繁殖并通过 requester consequence 淘汰 pressure；frozen-random 在 240 cycle 仍保留多数 founder 但几乎不繁殖；always-contained 不繁殖；always-exposed 240 cycle 仅余 7/32 且 0 birth，而 pressure 保持 32/32。

即使 CAT-S1 qualified，也只说明固定总供给的受控 lifecycle substrate 存在催化梯度，不授权 ordinary role-symmetric ecology、feedback-dependent behavior 或 chronic feedback selection。
