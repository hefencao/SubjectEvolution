# SG-11G8 local commands

Formal target: `protocols/targets/subject_vm_reversal_oracle_exposure_isolation_g8_v1.json`。

本地可一次运行完整 panel，并显式指定 worker：

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_reversal_oracle_exposure_isolation_g8 \
  --target protocols/targets/subject_vm_reversal_oracle_exposure_isolation_g8_v1.json \
  --output studies/d1z_subject_vm_reversal_oracle_exposure_isolation_g8_v1/formal \
  --max-workers 8 --overwrite
```

远程短时环境可逐 source 使用 `--source-seed` 保存 target-bound shard，最后用 `--assemble-shards` 严格组装；shard 只改变执行切片，不改变 scientific identity。
