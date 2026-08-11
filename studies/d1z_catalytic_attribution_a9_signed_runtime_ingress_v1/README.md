# CAT-A9：普通 runtime signed consequence ingress

CAT-A8 已资格化两维低语义 signed relation-material consequence content，但 A8 experiment 仍手工把 signed batch 送入 A6 reception owner。CAT-A9 只检查这条 content 是否可以由普通 `Simulation` / SUBJ-OI1 runtime 自动 materialize、enqueue、next-tick reception 并跨 clone/checkpoint 保持，同时继续兼容 CAT-A7 historical binding。

本阶段不定义 credit 正负/大小，不消费 requester damage、failure reason、evaluator conditioning ID、reward/value/fitness，也不接 Subject Graph、policy 或 live-write。默认 A6 carrier 仍是 legacy absolute magnitude；只有显式 signed `carrier_schema` 才启用 CAT-A8 content，默认 canonical config identity 保持不变。

source independence 以 contained contested-access stochastic outcome trajectory 为预注册 fingerprint，并要求正式 8 source 全部唯一；不得在结果后更换 fingerprint observable。
