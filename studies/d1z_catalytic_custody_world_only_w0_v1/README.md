# CAT-W0：催化 custody 世界物理可行性

CAT-W0 只检验 ENV-E3A / ENV-E2 已有客观物理是否存在可供后续选择利用的 **context-dependent energy/material tradeoff**。它不训练 Subject、不运行慢性演化，也不声称 feedback learning。

开发阶段曾用旧 ENV-E3 配置 seed `54002` 做实现烟雾；该 seed 明确排除于正式独立 panel。正式 panel 的 8 个 source、两种 role orientation、64 个微 episode、物理成本与方向门已在 `protocols/targets/catalytic_custody_world_only_w0_v1.json` 冻结。

正式运行：

```bash
PYTHONPATH=src python -m se.experiments.catalytic_custody_world_only_w0 verify-target \
  --target protocols/targets/catalytic_custody_world_only_w0_v1.json

PYTHONPATH=src python -m se.experiments.catalytic_custody_world_only_w0 run \
  --target protocols/targets/catalytic_custody_world_only_w0_v1.json \
  --output-root studies/d1z_catalytic_custody_world_only_w0_v1/final
```

资格仅授权“世界物理中存在上下文权衡”，不能授权 feedback、learning、fitness 或 chronic selection 结论。
