# ThoughtEvent T25：精确注册状态 matched replay

T25 保持 T24 的六个 source、五臂控制、安全成本尺度与 480 tick 周转，注册决定策略概率的完整精确状态，并仅在 physical 与 equal-total 实际共有的精确 lineage-state 支持上进行共同随机数重放。

精确注册状态包括 policy-time 16 维 float32 features、继承的 8×16 float32 strategy、authoritative action mask、knowledge/Subject VM residual logits 和 policy temperature。entity ID、tick 与 categorical draw 不进入状态签名；lineage identity 单独注册。

非共同支持不插补、不近邻合并、不降低浮点精度，也不外推。若精确 overlap 不满足预注册门槛，本研究冻结为 overlap precondition failure，而不是将 T24 的粗分箱 common support 提升为精确因果支持。
