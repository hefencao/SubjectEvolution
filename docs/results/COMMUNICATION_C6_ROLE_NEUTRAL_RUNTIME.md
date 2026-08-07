# COMM-C6 角色中立 direct runtime 前置资格

## C6a：未资格，但隔离机制本身通过

C6a 冻结 seed `15301～15306`，每 seed 12 对 sender/receiver，并故意将 legacy `classification_error` 置为 `1.0`。opt-in runtime 已成功实现：

- 普通 `SIGNAL` 不再产生 designer-authored resource/danger/social public batches；
- direct payload 只来自已有、可遗传的 Subject Graph signal projection；
- direct carrier 不进入 inherited policy 的 `resource/danger/social` summary；
- Subject VM 仍使用原 16-port schema，仅将 direct carrier 接到既有 `signal-0/1/2`；
- Subject VM carrier 不经过 legacy semantic classification rotation；
- base signal cost 与 C3 projection physical cost 可重建；
- 大幅改变旧 resource/group/contest 语义上下文不会改变 direct carrier。

C6a 未通过的唯一边界是低幅 `0.25～0.80` one-hot carrier 在现有物理 receiver detection 下并非必然被接收。没有降低 detection 门、修改 channel physics 或放宽 receiver exactness。

## C6b：资格

C6b 改用完全不重叠的 seed `15311～15316`，并只采用 C3 已经资格的 bounded carrier magnitude `2.0`；其余 runtime、receiver physics、资格门和两种语义上下文完全不变。6/6 seed 全部门通过，正式状态：

```text
qualified-c6b-role-neutral-direct-runtime-target-selection-blocked
```

该结果资格化的是**角色中立 direct-only runtime 前置路径**，不是 evolved communication。

## 仍然阻塞的所有权

当前 `SIGNAL` action 本身继续由普通 inherited policy + 已有 Subject VM action-potential path 竞争，carrier projection 也由可遗传 Subject Graph 结构产生；但 receiver target 仍固定为：

```text
fixed-first-sampled-partner-v1
```

即 `partners[:, 0]`。本轮只把它抽成命名 seam，行为没有改变，也没有赋予 Subject Graph target-selection 所有权。下一阶段必须单独资格化 subject-owned receiver-target selector。

C5R 的固定-instrument生态独立复制仍由用户本地执行。C6/C6b 不读取 C5R 正式观测，也不改变 C5/C5R target。只有 C5R 与 subject-owned target selection 两个门都完成后，才允许预注册真正的 evolved-signaling ecological experiment。

GPU 方面，本轮只验证 CPU Subject VM action path 与 NumPy-device receiver ingress parity。现有 GPU policy prepare 尚未拥有 Subject VM action-potential integration，因此不得把 C6b 扩大为 GPU Subject VM 资格。
