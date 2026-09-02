# Local reciprocal pairing scientific activation / estimand source-first review v1

本 bundle 是 `REVIEW_LOCAL_RECIPROCAL_PAIRING_SCIENTIFIC_ACTIVATION_ESTIMAND_SOURCE_FIRST` 的 zero-Simulation 可复验载体。它不启用 pairing、不生成 fresh seed、不运行 world；只冻结下一 preregistration 的因果设计边界。

核心识别策略不是“事后挑出 enabled arm 里发生过 pairing 的 seed”，而是 **common untreated prehistory → first prospective opportunity → exact checkpoint branch**：每个 fresh source 先仅运行 canonical disabled world；study-only observer 对 resolver 已接受 birth 请求调用与 production 相同的 pure pairing transform，但把原请求返回 runtime。无机会时该 step 成为下一共同状态；首次出现 prospective pair 时，丢弃这次 scout step，从它的 tick-start checkpoint 分出 enabled/disabled 两臂并重跑 landmark step。

landmark tick 上所有将获得 two-parent override 的 newborn request rows 在两臂形成同一固定 cohort。每个 landmark newborn 初始 ancestry credit=1，其他实体=0；之后单亲 child 复制 parent credit，两亲 child 取两 parent credit 的 0.5/0.5。primary 是固定 follow-up 后 alive entities 的 cohort genetic ancestry credit 总和 / landmark founder count；不读取 legacy `lineage_id`，不把 physical-parent success 当 recombinant fitness。

冻结规划：32 个 outcome-independent fresh source；common exposure window 1024 steps；若 exposed，landmark 重跑后再固定跟踪 1024 steps；无 exposure 不补 seed、不扩窗口。至少 8 个 common-exposure source 才评估 effect sign；达到 support 后要求 primary delta `enabled-disabled` 在 `ceil(0.75*n_exposed)` source 为正且中位数 >0，不设 development-result 调出来的 effect-size floor。任何 PASS 也只是 development-grade descendant-ancestry effect，不自动资格化 Selection/V7。
