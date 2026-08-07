# COMM-C1/C2 receiver ingress

本轮遵循“先完成思维链，再做communication；ST-0只作为未来备选”的阶段顺序。实现只拆 receiver 端：

```text
Pending physical direct message
→ ReceivedSignalEventBatch
→ legacy three-channel adapter
→ InformationObservation.signals
→ current Subject Graph / policy
```

`ReceivedSignalEventBatch` 的 carrier coordinates 没有 runtime 语义所有权。当前 actor SIGNAL 仍沿用历史 resource/danger/social emitter，故本轮只资格化接收接口，不把这些历史payload提升为语言或通用通信表示。C3 应新增有界、可计费、默认关闭的内部状态→carrier projection；只有 C3 与 receiver graph ingress 都资格后才允许 communication off/on factorial。
