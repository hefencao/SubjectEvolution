# FB-F1 本地 development 命令

本目录只提供执行入口；两条归因路径的设计权威仍是 `docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md`，不得从本文件反推新的局部实验树。

当前阶段是 **development，不是 formal preregistration**。上传的旧 `scale4_512cycle` 结果已经证明：256-founder 长程会出现 2～27 alive 的极深瓶颈、1～3 founder-lineage 近固定，而且生态出生期 feedback/plasticity mutation 全为 0；因此旧 panel 只是在一次性 standing variation 上长期淘汰/漂变，不能再当作“反馈网络持续演化”实验。当前实现已恢复 ecological birth 的 identity-derived learning-structure mutation，并把 write-cut 改成保留同一 mutation/eligibility/update-cost、只在每个 ordinary step 后清除 acquired delta。不得根据结果修改 learning rate、contest consequence、Action 集合或增加 attribution selector。

规模规则已固化在 F1 harness：`founders < 500` 显式使用 CPU；`founders >= 500` 请求 `auto`，有 GPU 时走 hybrid GPU、无 GPU 时自动 CPU fallback。所有多 source 命令必须显式 `--max-workers`。

```bash
RESULT_ROOT="$(se-workspace path result)"

# 新的主 development：512 founders / 128 objects，1024 cycles = 3072 ordinary world ticks。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1 development \
  --output "$RESULT_ROOT/catalytic_feedback_network_incubation_f1_v2_scale8_1024cycle_development.json" \
  --cycles 1024 \
  --population-scale 8 \
  --seeds 5201 5202 5203 5204 5205 5206 5207 5208 \
  --max-workers 8
```

输出每 8 cycles 保存一次 alive / founder-lineage / feedback+plasticity phenotype / heritable learning-structure signature diversity / mutation accounting 轨迹。首先判断最低点是否仍把搜索池压到近单一谱系，以及 ongoing mutation 是否维持可用 learning-structure variation；只有 source-health 与 mutation-supply 同时成立，才解释 intact-vs-cut 的长期方向。

若 1024 cycles 后仍跨 source 方向混乱，则审查 feedback identifiability、有效 experience 分布与 feedback-network 训练结构；**不要**机械继续加 tick、调 learning rate、减 contest consequence、缩 Action 空间或恢复任何 selector。只有 1024-cycle 的 source-health/结构多样性已稳定、且方向仍可能只是慢收敛时，才考虑 2048-cycle replication。
