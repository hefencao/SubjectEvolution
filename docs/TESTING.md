# 测试分层合同

本文档是**测试体系的唯一权威**。分支/promotion/replay 不在这里维护。

## 1. Suite ownership

- `core`：共享 runtime、checkpoint/config、组件/API、工程与治理工具。`FULL` 只运行该 suite。
- `research`：特定 study、冻结 target、formal panel、`se.experiments.*` 研究 runner。只在对应研究变化时显式运行。
- `hardware`：真实设备/驱动 parity，由 RELEASE 单独触发。
- `all`：只用于测试体系维护。

分类权威是 `scripts/test_tiers.py`。新增测试默认 `core`；只有明确 study/protocol-specific 或真实硬件依赖时才能移出 core。不得为了让 FULL 通过而把 shared runtime/checkpoint/config 回归降到 research。

## 2. Focused pytest 的边界

允许为定位问题运行少量明确相关的 pytest 文件。但 focused pytest：

- 只证明这些直接回归；
- 不能通过不断追加文件替代 FULL；
- shared-runtime 变更最终必须经 `se-validate --profile full --baseline-ref <BASELINE>`；
- `se-validate` impact guard 会拒绝不合法降级。

## 3. FULL core runner

`FULL` 使用 `scripts/run_test_shards.py`，而不是单进程裸全仓 pytest。

当前合同：

- suite=`core`；
- shard 内再切为最多 6 files/process 的 pytest batch；
- batch 串行执行，避免进程级状态跨 batch 累积；
- 每个 batch 由薄 pytest wrapper 在正常 pytest session-finish hooks 完成、真实 exitstatus 已确定后 flush 并立即退出，避免已完成测试被历史 post-session / interpreter-shutdown state 拖到 hard deadline；outer runner 仍负责 process-group descendants 清理；
- core batch hard deadline=`90s`；
- 每个 batch 使用独立 process group/session，timeout 或 parent 退出后清理 descendants；
- exact-patch replay 回归保持 core；为满足 90s 单 batch deadline，多个 replay 场景按文件拆分且每个 replay test file 强制单文件独立 process；不得删减场景或提高 timeout 代替拆分；
- Git-heavy promotion handoff 回归同样保持 core，并以单文件 isolated process 运行，避免与前置混合 batch 累计占用同一个 90s deadline；
- report 在新执行 batch 后原子 checkpoint；
- `--resume` 只有在 source fingerprint、suite、shards、batch size、timeout 一致时复用。

## 4. Bounded FULL

外层聊天工具、CI step 或远程 shell 可能比单个 pytest batch 更早限制父进程运行时间，因此 `se-validate --profile full` 默认**每次最多执行 1 个新 core batch**并 resume 同一 report。

单次 slice 尚未完成时必须返回：

```text
complete=false
passed=false
resumable=true
```

这不是失败，也不是 FULL 通过。重复同一 `se-validate --profile full --baseline-ref <BASELINE>`，直到 report 同时：

```text
complete=true
passed=true
```

才算 FULL 完成。

不得为了加快而：

- 去掉 90s batch deadline；
- 把多个 FULL slice 塞进一个外层长命令；
- 改成裸全仓 pytest；
- 因 outer timeout 丢弃已有 resume report 从头重跑。

## 5. Research / hardware

research/hardware 默认 batch deadline 可更长（当前 900s），但长程 simulation 本身不应伪装成 pytest。多 source 正式实验应使用对应 study runner，并显式 `--max-workers`；worker 数不得进入 scientific identity。
