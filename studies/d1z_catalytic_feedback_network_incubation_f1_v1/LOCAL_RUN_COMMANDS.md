# FB-F1 本地 development 命令

本目录只提供执行入口；两条归因路径的设计权威仍是 `docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md`，不得从本文件反推新的局部实验树。

当前阶段是 **development，不是 formal preregistration**。不要根据结果修改 learning rate、contest consequence、Action 集合或增加 attribution selector。256-founder scale 的 5201～5204 已证明绝对样本/谱系宽度前置可用；其旧 intact-vs-cut 方向因 acquired delta 曾与 inherited base 共字段而只保留作压力诊断。当前长程必须在 non-Lamarckian 分离后的实现上重新运行，并同时扩展 source/horizon。

```bash
RESULT_ROOT="$(se-workspace path result)"

# 诊断长程：512 cycles = 1536 ordinary world ticks。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1 development \
  --output "$RESULT_ROOT/catalytic_feedback_network_incubation_f1_scale4_512cycle_development.json" \
  --cycles 512 \
  --population-scale 4 \
  --seeds 5201 5202 5203 5204 5205 5206 5207 5208 \
  --max-workers 8
```

若 512-cycle 仍保持 source-health，主长程直接跑 1024 cycles；不要根据 512-cycle 中间方向挑 seed 或修改 learning/contest 参数：

```bash
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1 development \
  --output "$RESULT_ROOT/catalytic_feedback_network_incubation_f1_scale4_1024cycle_development.json" \
  --cycles 1024 \
  --population-scale 4 \
  --seeds 5201 5202 5203 5204 5205 5206 5207 5208 \
  --max-workers 8
```

1024 cycles 对应 3072 个 ordinary world ticks。若 1024-cycle 仍只有方向混乱而无跨 source 的稳定选择结构，再审查 feedback-network 可识别性/训练分布；不要机械继续调 learning rate、增加 selector 或缩 Action 空间。
