# CAT-W0R：W0 source-independence correction

W0R 只修复 CAT-W0 的 source pseudo-replication。W0 的物理参数、64 episode、双 orientation、四策略与 7/8 方向门全部保持不变；唯一新增的是结果前冻结且真实进入 contested-access draw key 的 source-specific world-tick offset，以及 draw fingerprint 独立性硬门。

```bash
PYTHONPATH=src python -m se.experiments.catalytic_custody_world_only_w0r verify-target \
  --target protocols/targets/catalytic_custody_world_only_w0r_v1.json

PYTHONPATH=src python -m se.experiments.catalytic_custody_world_only_w0r run \
  --target protocols/targets/catalytic_custody_world_only_w0r_v1.json \
  --output-root studies/d1z_catalytic_custody_world_only_w0r_v1/final
```

通过仍只资格化独立抽样的 world-only physical leverage，不资格化 feedback、learning、fitness 或 turnover。
