# 测试分层合同

测试文件继续统一放在 `tests/`，但不再把每个历史实验回归都塞入每轮 FULL。运行所有测试并不等于更强的共享运行时验证；大量 study-specific smoke/formal fixture 只应在对应研究发生变化时运行。

- `core`：共享 runtime、checkpoint/config、组件/单元合同、工程与治理工具。`se-validate --profile full` 只运行该 suite。
- `research`：特定 D1～D4、Catalytic、ThoughtEvent/ThoughtChain、Communication、后期 Stage3C 审计等研究/协议测试。使用对应 `PARAMETER/SCOPED` 的显式 `--test`，或维护测试仓库时运行 `python scripts/run_test_shards.py --suite research --shards <N>`。
- `hardware`：真实设备/驱动 parity。FULL 不运行；RELEASE 由 parity 步骤单独负责。
- `all`：仅用于测试体系维护，显式运行全部文件。

FULL runner 还会把每个 shard 切成最多 12 个文件的隔离 pytest batch，避免历史测试的进程级状态在长 shard 内累积；不会并行这些 batch。会大量创建临时 Git 仓库/嵌套 replay 子进程的 `test_exact_patch_replay.py` 保持 `core` 身份，但强制单文件独立 pytest process，不能与无关 core 文件共享进程。每个 core batch 有 90 秒硬 deadline，并在独立 process group/session 中运行：超时必须终止整个 pytest 进程组、记录 `timed_out=true`/return code 124 后立即使 FULL 失败；即使 pytest parent 正常退出，也会清理该 process group 中遗留的子进程，避免污染下一 batch。FULL report 在**新执行**的通过 batch 后原子增量落盘；`--resume` 跳过已持久化通过 batch 时只重建内存中的最终报告，不为每个 reused batch 反复重写增长中的 JSON。`--resume` 仍仅在 source fingerprint、suite、shard count、batch size 与 timeout 全部一致时复用结果。对聊天工具、CI step 或远程 shell 这类外层执行窗口受限的环境，可额外传 `--max-new-batches N`：runner 最多执行 N 个**新** batch 后主动写入 `complete=false` checkpoint 并以成功状态退出；随后使用同一命令加 `--resume` 继续。只有最终 report 同时 `complete=true` 且 `passed=true` 才构成 FULL 通过，bounded slice 的退出成功本身不等于验证完成。research/hardware 的默认 batch deadline 为 900 秒，长程实验本身不应伪装成 pytest。

分类权威在 `scripts/test_tiers.py`。新增测试默认归入 `core`；只有明确 study/protocol-specific 或真实硬件依赖时才能加入其他 tier。文件名看起来像通用单测并不足以进入 core：若测试的主要 authority 是某个冻结 target、study workflow、formal panel 或 `se.experiments.*` study runner，而不是共享 runtime/API 合同，应归入 `research` 并由对应研究显式触发。不得为了让 FULL 通过而把共享 runtime/checkpoint/config 回归移入 `research`。

共享 runtime/checkpoint/config/Subject-VM policy eligibility 等 FULL-required owner 一旦变化，`se-validate` 会基于 `--baseline-ref` 自动拒绝 `scoped/integration` 降级；focused pytest 仍可用于定位，但最终必须进入 FULL。`se-validate --profile full` 默认每次只执行 2 个新 core batch 并 resume；`complete=false` 只表示可续跑断点，不是通过。
