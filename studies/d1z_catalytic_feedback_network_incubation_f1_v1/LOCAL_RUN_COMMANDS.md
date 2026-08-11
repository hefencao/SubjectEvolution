# FB-F1 本地 development 命令

本目录只提供执行入口；两条归因路径的设计权威仍是 `docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md`，不得从本文件反推新的局部实验树。

当前阶段是 **development，不是 formal preregistration**。旧 `scale4_512cycle` 证明 v1 冻结了 ecological mutation supply；v2 恢复 mutation 后又错误复用了 0.75 standing-variation incidence；v3 已把 ecological mutation 降到项目普通长期遗传的 1% per-birth 量级，用户本地 `scale8_1024cycle` 证实实际约 0.4%～1.1% births，但 high/low contest response 仍不分化。源码复审进一步发现 founder 的随机 inherited-linear-policy strategy genes 构成 static/action-frequency shortcut：selection 可绕过 feedback network 直接扫选遗传 Action 偏好。v4 因而只把 strategy slice 置零并在生态期持续审计其保持为零；morphology/physiology、8 Action masks、world physics、plasticity 与两 arm mutation/cost 都不改。64-founder/64-cycle CPU bounded run 已确认 8 Action 全观察到、遗传 logits=0，但 intact/cut response fingerprint 完全相同；output-differential audit 显示平均 Action logit span 仍很小。不得根据结果修改 learning rate、contest consequence、Action 集合或增加 attribution selector。

规模规则已固化在 F1 harness：`founders < 500` 显式使用 CPU；`founders >= 500` 请求 `auto`，有 GPU 时走 hybrid GPU、无 GPU 时自动 CPU fallback。所有多 source 命令必须显式 `--max-workers`。

```bash
RESULT_ROOT="$(se-workspace path result)"

# static-policy shortcut 移除后的主 development：512 founders / 128 objects，1024 cycles = 3072 ordinary world ticks。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1 development \
  --output "$RESULT_ROOT/catalytic_feedback_network_incubation_f1_v4_scale8_1024cycle_development.json" \
  --cycles 1024 \
  --population-scale 8 \
  --seeds 5201 5202 5203 5204 5205 5206 5207 5208 \
  --max-workers 8
```

输出每 8 cycles 保存 alive / founder-lineage / feedback+plasticity phenotype / heritable learning-structure signature diversity / mutation accounting，并记录 feedback coordinate→Action-output 结构审计；每个 arm 还记录 inherited-strategy shortcut audit 和 response Action fingerprint。paired summary 直接比较同一 cycle+stable-entity 的 shared response slots，报告 Action divergence 数与 arm-only slots，因此不要用单个 fingerprint 差异代替 mediation 判断。首先确认 static inherited strategy 全程为零、ecological mutation 仍低频非零；随后看 delayed-interaction feedback path 是否被保留/富集，以及 shared response 是否开始真实分化。GPU long-run 若不保留每 tick logits，output-differential 数值诊断可为空，但 Action paired divergence、structure audit 与 strategy audit 仍有效；需要 logit 细查时用 <500-founder CPU bounded run。

若 1024 cycles 后 inherited shortcut 已排除但仍跨 source 方向混乱，则优先复用 FB-I5/FB-M1 的 feedback-structure interaction/coordinate 审计，定位 consequence path 是否进入 Action-output credit；**不要**机械继续加 tick、调 learning rate、减 contest consequence、缩 Action 空间或恢复任何 selector。只有 1024-cycle 的 source-health/结构多样性已稳定、且方向仍可能只是慢收敛时，才考虑 2048-cycle replication。
