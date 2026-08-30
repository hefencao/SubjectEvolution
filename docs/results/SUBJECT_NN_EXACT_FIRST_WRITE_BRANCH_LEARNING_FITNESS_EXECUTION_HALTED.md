# SUBJECT-NN exact first-write Learning→fitness execution halted

v0.318 frozen target 的唯一正式 execution **因 study-local post-finalize cleanup path defect 中止**；没有 scientific panel，也没有 independent assessment。

- target：`97d9bf1ad5f24db2ae5a9cc4658489bc8943fd0a463a9d2c2c7419b96dbbc96b`
- source commit：`9072f8d19e37`
- seeds：`97901..97916`
- execution：`--max-workers 16` / seed subprocess isolation
- runner rc：`1`
- final dirs：仅 `seed_97901`
- partial dirs：`_partial_seed_97902..97916`
- panel / artifact manifest：均不存在
- assessor：未调用，且按 frozen contract 禁止调用

根因：`run_probe.py` 在 seed raw artifact 写完后先 `partial.rename(final)`，然后 `finally` 才关闭 Simulation。`metrics.close()` 仍使用旧 `_partial_seed_97901/source_run` 路径写 `summary.json`，因目录已被 rename 而抛 `FileNotFoundError`。该异常发生在 post-finalize cleanup，不是 SubjectVM scientific invariant 或 B0–B5 verdict。

`979xx` 永久不得 resume/rerun/补齐。下一单元必须先修 study-local close-before-rename 顺序，再以新 target + fresh seeds 执行。Selection/catalytic 继续 HOLD；exact-branch Learning→fitness mediation 未决。

机械 provenance 与完整边界见 `docs/迭代/v0.319_exact_first_write_branch_Learning_to_fitness执行中止.md`。
