# 思维链内容到真实策略的前置资格

本轮使用六个 seed、每臂 16 个主体，从单个 root ThoughtEvent 到单次决策建立五臂控制：完整链、切断链、跨主体确定性打乱、零内容等成本和无思维无成本。

完整链在 96/96 个决策中按 root cue 改变 `MOVE_RESOURCE/MOVE_SOCIAL` 的真实 categorical policy；跨主体打乱在 0/96 中保持自身 cue 映射，并精确反转该映射。完整、打乱和零内容的 search/read/ingress 计数成本完全一致；切断链保留 ThoughtEvent emission 但没有 recall；无思维组 ThoughtEvent 与 recall 成本均为零。切断、零内容与无思维的中性 policy distribution 精确一致。

该结果只证明 retained ThoughtEvent 内容可以经普通 Subject Graph action-output port 进入真实 policy。它仍未证明 4～8 tick 延迟、多步链、复杂环境中的功能有效性、长程生态结果或 communication。长 tick 主实验继续被 P2 多步延迟 action bridge 与 P3 temporal-contingency environment 阻塞。
