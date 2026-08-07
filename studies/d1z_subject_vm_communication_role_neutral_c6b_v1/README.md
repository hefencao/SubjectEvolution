# COMM-C6b role-neutral direct-only runtime prerequisite

C6a 使用 `15301～15306` 与低幅 one-hot carrier，角色中立发送、legacy policy 隔离、成本和旧语义上下文不变性均通过，但现有物理 receiver detection 并不保证低幅 carrier 全部被接收，因此 0/6 seed 未满足 receiver exactness；receiver physics 与资格门均未修改。

C6b 使用完全不重叠的 `15311～15316`，carrier 幅度固定为 C3 已资格的 bounded `2.0`，其余合同不变。该短面板只资格化 opt-in role-neutral direct-only runtime：普通 `SIGNAL` 不再附带 designer-authored resource/danger/social public broadcast；direct carrier 不再折叠到 inherited policy 的语义 summary，也不再经过 legacy classification rotation，而是复用现有 Subject VM `signal-0/1/2` ports。

当前 receiver target 仍由 `fixed-first-sampled-partner-v1` 选择，因此 target selection 明确不是 subject-owned。C5R 仍需用户本地独立复制；在 C5R 与 subject-owned target selection 都完成前，不授权 evolved communication、language、fitness/natural-selection 或 ST-0 结论。
