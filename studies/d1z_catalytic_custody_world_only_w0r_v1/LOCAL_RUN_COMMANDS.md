# CAT-W0R 本地复现命令

W0R 只修复 CAT-W0 的 source independence；复现必须保持冻结 target，不得修改物理参数、64 episode、双 orientation、四策略、tick offset 或 7/8 门。

```bash
TARGET="protocols/targets/catalytic_custody_world_only_w0r_v1.json"
RESULT_ROOT="$(se-workspace path result)/d1z_catalytic_custody_world_only_w0r_v1/final"
mkdir -p "$RESULT_ROOT"

PYTHONPATH=src python -m se.experiments.catalytic_custody_world_only_w0r verify-target \
  --target "$TARGET"

PYTHONPATH=src python -m se.experiments.catalytic_custody_world_only_w0r run \
  --target "$TARGET" \
  --output-root "$RESULT_ROOT"
```

正式 W0R 只资格化 independent world-only physical leverage；不得解释为 feedback、learning、fitness 或 turnover 资格。
