# SG-34 user-local formal run

从本轮交付 authority / replay 后的项目根目录运行。formal target 已冻结；不要改 seed、placement、arm、gate、300 tick、48 founders、1/48 rare frequency 或 qualification。

```bash
TARGET="protocols/targets/subject_vm_rare_value_invasion_frequency_sg34_v1.json"
OUT="$(se-workspace path result)/subject_vm_rare_value_invasion_frequency_sg34_formal"

python studies/d1z_subject_vm_rare_value_invasion_frequency_sg34_v1/run_formal_fresh_processes.py \
  --project . \
  --target "$TARGET" \
  --output-root "$OUT" \
  --max-workers 24
```

`--max-workers` 只是执行 metadata，不进入 scientific target identity；可按本机 CPU 调整。脚本对每个 `seed × placement × arm` 原子落盘并校验已有 JSON，中断后重复同一命令即可。

若使用本轮附带的 partial resume cache，先把 cache 中 `arms/` 合并到 `$OUT/arms/`，再执行同一命令。partial cache 只用于 resume，**不是 evidence**，不得对未配齐 panel 做 assessment。

只有 **192/192 worlds** 全部有效后脚本才会生成：

- `$OUT/execution.json`
- `$OUT/sg34_formal_report.json`
- `$OUT/sg34_formal_assessment.json`

完成后打包这三个文件与整个 `$OUT/arms/` 返回；不要修改 target 或重新 assemble 另一套门。
