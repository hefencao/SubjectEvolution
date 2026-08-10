# CAT-W0 本地复现命令

CAT-W0 已完成；以下命令只用于复现冻结的 world-only panel，不得修改 target、seed、episode、物理成本或方向门。

```bash
TARGET="protocols/targets/catalytic_custody_world_only_w0_v1.json"
RESULT_ROOT="$(se-workspace path result)/d1z_catalytic_custody_world_only_w0_v1/final"
mkdir -p "$RESULT_ROOT"

PYTHONPATH=src python -m se.experiments.catalytic_custody_world_only_w0 verify-target \
  --target "$TARGET"

PYTHONPATH=src python -m se.experiments.catalytic_custody_world_only_w0 run \
  --target "$TARGET" \
  --output-root "$RESULT_ROOT"
```

原 CAT-W0 assessment 已冻结为 `INVALID-INDEPENDENT-SOURCE-PANEL`；复现不得把 runner 的 8/8 方向输出重新解释为独立复制。独立性修复属于后续 CAT-W0R。
