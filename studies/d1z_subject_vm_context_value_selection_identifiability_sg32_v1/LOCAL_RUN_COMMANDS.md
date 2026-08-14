# SG-32 user-local formal run

从本轮交付 authority / replay 后的项目根目录运行。formal target 已冻结；不要改 seed、candidate、gate、300 tick、48 founders、8 focal 或 qualification。

```bash
TARGET="protocols/targets/subject_vm_context_value_selection_identifiability_sg32_v1.json"
OUT="$(se-workspace path result)/subject_vm_context_value_selection_identifiability_sg32_formal"

python studies/d1z_subject_vm_context_value_selection_identifiability_sg32_v1/run_formal_fresh_processes.py \
  --project . \
  --target "$TARGET" \
  --output-root "$OUT" \
  --max-workers 8
```

脚本按 arm 原子落盘并自动跳过已经有效的 JSON；中断后直接重复同一命令即可。`--max-workers` 仅是执行参数，不进入 scientific target identity。

完成后应生成：

- `$OUT/execution.json`
- `$OUT/sg32_formal_report.json`
- `$OUT/sg32_formal_assessment.json`

若使用本轮附带的 partial arm cache，可先把其中 `arms/` 合并到 `$OUT/arms/`，然后执行同一命令；脚本会校验 schema/seed/arm 后只续跑缺失 worlds。partial cache 本身不是 formal assessment，不能据部分结果下结论。
