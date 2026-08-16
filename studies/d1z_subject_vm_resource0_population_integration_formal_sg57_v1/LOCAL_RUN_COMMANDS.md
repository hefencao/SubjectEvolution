# SG-57 local formal run

```bash
OUT="$(se-workspace path result)/resource0_population_physical_integration_sg57_formal"

python studies/d1z_subject_vm_resource0_population_integration_formal_sg57_v1/run_formal_resumable_processes.py \
  run \
  --project . \
  --output-root "$OUT" \
  --selection-max-workers 4 \
  --physical-max-workers 24
```

Selection 必须先完整 16/16。physical record 数由 8 个 fresh intact final populations 的实际 alive/positive-carrier 数按 frozen formula 推导；不是固定 donor panel。中断后重复同一命令，已完成且 target-SHA 匹配的 records 会跳过。partial 不得 assemble/解释。

完整后：

```bash
python studies/d1z_subject_vm_resource0_population_integration_formal_sg57_v1/run_formal_resumable_processes.py \
  pack-final \
  --project . \
  --output-root "$OUT"
```
