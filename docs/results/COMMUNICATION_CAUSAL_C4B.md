# COMM-C4b：完整 ThoughtEvent → SignalEvent → receiver action 因果链资格

C4b 使用独立 seed `15041～15046`，保持 C4 v1 的 carrier、receiver graph、projection cost、transport、pair 数和所有资格门不变。唯一变化是把 generic shuffle 替换为 study-only balanced opposite-content intervention。

每个 seed 中 6 个 low 与 6 个 high cue 内容进行双向一一交换：全局 content multiset 精确不变，12/12 sender 的 own-cue mapping 被破坏；ThoughtEvent recall/search/read、C3 projection 与 physical transport 成本保持一致。该操作不进入 runtime，也不代表自然通信过程。

正式结果：reactive 六臂均 `1.0`；asymmetric intact `1.0`，balanced-opposite `0.0`，zero-content、transport-cut、receiver-cut、no-direct 均 `0.5`。intact-minus-opposite 与 delayed-minus-reactive interaction 均为 `1.0`。content multiset/inversion、equal-cost sender projection、physical transport 与 receiver cuts 全部精确。

因此只资格化受控条件下的完整通信机制因果链：sender-only ThoughtEvent content 可经 C3 role-neutral carrier projection、物理 direct SignalEvent、C1 neutral receiver ingress 和既有 Subject Graph/policy 改变 receiver 的真实 categorical action。固定二值 amplitude protocol 不是演化语言；不证明通信具有生态/fitness收益，不证明自然选择，不实现 ST-0，也不资格化对象指称、语法或组合语言。
