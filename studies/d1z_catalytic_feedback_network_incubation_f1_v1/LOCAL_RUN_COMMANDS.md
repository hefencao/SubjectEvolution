# FB-F1 本地 development 命令

本目录只提供执行入口；两条归因路径的设计权威仍是 `docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md`，不得从本文件反推新的局部实验树。

当前阶段是 **development，不是 formal preregistration**。不要根据结果修改 learning rate、contest consequence、Action 集合或增加 attribution selector。256-founder scale 已在两个独立 source 上通过绝对样本/谱系宽度前置，但 intact-vs-cut 方向不一致，因此必须先扩展 source/horizon。

```bash
RESULT_ROOT="$(se-workspace path result)"

PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1 development \
  --output "$RESULT_ROOT/catalytic_feedback_network_incubation_f1_scale4_64cycle_development.json" \
  --cycles 64 \
  --population-scale 4 \
  --seeds 5201 5202 5203 5204 \
  --max-workers 4
```

若 64-cycle 多 source 仍保持 source-health，但 intact/cut 方向不稳定，再运行更长 development；该运行仍不是 formal，不得据中途结果挑 seed：

```bash
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1 development \
  --output "$RESULT_ROOT/catalytic_feedback_network_incubation_f1_scale4_128cycle_development.json" \
  --cycles 128 \
  --population-scale 4 \
  --seeds 5201 5202 5203 5204 \
  --max-workers 4
```
