# 测试分层合同

测试文件继续统一放在 `tests/`，但不再把每个历史实验回归都塞入每轮 FULL。运行所有测试并不等于更强的共享运行时验证；大量 study-specific smoke/formal fixture 只应在对应研究发生变化时运行。

- `core`：共享 runtime、checkpoint/config、组件/单元合同、工程与治理工具。`se-validate --profile full` 只运行该 suite。
- `research`：特定 D1～D4、Catalytic、ThoughtEvent/ThoughtChain、Communication、后期 Stage3C 审计等研究/协议测试。使用对应 `PARAMETER/SCOPED` 的显式 `--test`，或维护测试仓库时运行 `python scripts/run_test_shards.py --suite research --shards <N>`。
- `hardware`：真实设备/驱动 parity。FULL 不运行；RELEASE 由 parity 步骤单独负责。
- `all`：仅用于测试体系维护，显式运行全部文件。

FULL runner 还会把每个 shard 切成最多 12 个文件的隔离 pytest batch，避免历史测试的进程级状态在长 shard 内累积；不会并行这些 batch。每个 core batch 有 90 秒硬 deadline，并在独立 process group/session 中运行：超时必须终止整个 pytest 进程组、记录 `timed_out=true`/return code 124 后立即使 FULL 失败；即使 pytest parent 正常退出，也会清理该 process group 中遗留的子进程，避免污染下一 batch。FULL report 在每个通过 batch 后原子增量落盘；`--resume` 仅在 source fingerprint、suite、shard count、batch size 与 timeout 全部一致时复用已通过 batch，因此外层终端/执行窗口中断后可继续而不是从头重跑。research/hardware 的默认 batch deadline 为 900 秒，长程实验本身不应伪装成 pytest。

分类权威在 `scripts/test_tiers.py`。新增测试默认归入 `core`；只有明确 study/protocol-specific 或真实硬件依赖时才能加入其他 tier。不得为了让 FULL 通过而把共享 runtime/checkpoint/config 回归移入 `research`。
