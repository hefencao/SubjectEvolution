# COMM-C1/C2：中立 SignalEvent receiver seam 与 legacy adapter

六个 seed、每 seed 8 个 direct physical messages 的正式受控面板已资格。每条被接收事件在旧三通道 classification 之前形成 `ReceivedSignalEventBatch`，保留独立 event key、sender/receiver stable ID、emit tick、scheduled receive tick、实际 observation tick、carrier coordinates、transport confidence、reception confidence 与 receiver quality。

source replacement 会改变全部 SignalEvent key；legacy classification 只修改 adapter 的 payload copy，不修改 neutral carrier batch。event key 不参与历史 receiver/source/emit attention 排序，也不进入现有 Subject VM 16-port objective input，因此不是新的 action owner。CPU旧消息摘要、regional branch过滤、checkpoint/replay、knowledge/reconnaissance与CPU/GPU parity合同回归保持通过。

该结果不资格化 sender 侧 ThoughtEvent/node-state 投影、sender physical cost、structured sensory ingress、语言或 communication ecological benefit。下一阶段是 C3 bounded carrier emission projection 与显式物理成本。
