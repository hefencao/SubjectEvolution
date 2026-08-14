# SG-15 development HOLD

SG-15 在 development seed `26001` 已因 reproduction opportunity selection leverage 不足而冻结，不存在 formal target，也不应继续跑第二 development seed。

远程执行时使用逐 arm shard：

```bash
PYTHONPATH=src python -m se.experiments.subject_vm_multiopportunity_value_system_sg15 run-arm \
  --seed 26001 --arm controlled-value-intact --output <ARM_JSON>
```

四臂齐全后用 `assemble-source` 做严格身份汇总。该命令仅用于复核冻结 development evidence，不用于继续调参。
