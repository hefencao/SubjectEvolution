# SG-36 formal local run

从当前项目 authority 根目录执行。正式面板请直接整轮运行，不依赖 resume cache：

```bash
TARGET="protocols/targets/subject_vm_birth_state_value_bridge_sg36_v1.json"
OUT="$(se-workspace path result)/subject_vm_birth_state_value_bridge_sg36_formal"

rm -rf "$OUT"

python studies/d1z_subject_vm_birth_state_value_bridge_sg36_v1/run_formal_fresh_processes.py \
  --project . \
  --target "$TARGET" \
  --output-root "$OUT" \
  --max-workers 24
```

`--max-workers` 仅是执行参数，可按本机 CPU / 内存调整；不得修改 target、formal seeds、8 birth placements、三臂、300-tick followup 或 qualification gate。

runner 只在 192/192 target-valid worlds 全部完成后生成 formal report / assessment。运行完成后请把整个 `$OUT` 打包上传。
