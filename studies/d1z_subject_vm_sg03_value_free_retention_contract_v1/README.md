# SG-03：value-free retention evidence contract

本研究只离线评估证据是否足以申请后续有限持续性实验。它不修改 Subject VM，不执行 keep/revert，不写入永久参数，也不把 Objective-Fact 坐标标记为正负价值。

合同输出为三态：

- `KEEP_ELIGIBLE`：只允许另立 bounded persistence qualification；
- `REVERT_REQUIRED`：完整性、rollback、边界或上下文隔离明确失败；
- `UNRESOLVED`：支持不足或混合，禁止默认 keep。
