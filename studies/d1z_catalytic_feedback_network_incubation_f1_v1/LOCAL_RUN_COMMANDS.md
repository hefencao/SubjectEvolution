# FB-F1 本地 development 命令

本目录只提供执行入口；两条归因路径的设计权威仍是 `docs/THOUGHT_EVENT_LANGUAGE_COGNITION.md`，不得从本文件反推新的局部实验树。

当前阶段是 **development，不是 formal preregistration**。旧 `scale4_512cycle` 证明 v1 冻结了 ecological mutation supply；随后用户本地 `scale8_1024cycle` 又证明 v2 的另一时标错误：虽然 mutation supply 恢复，但直接沿用 standing-variation 的 0.75 级 mutation incidence，使约半数以上 ecological births 改写 feedback/plasticity learning structure，长期方向仍混杂且 high/low contest response 基本不分化。observer-only leverage audit 已确认 contained 相对 exposed 有真实 carrier-retention / ordinary-resource 优势，所以当前不改世界物理。v3 保持三代 outcome-free standing variation 的高率 bootstrap，但 ecological feedback/plasticity mutation incidence 改用项目普通长期 inherited-policy 的 1% per-birth 量级；两 arm 仍共享同一 mutation/eligibility/update-cost，write-cut 只在每个 ordinary step 后清除 acquired delta。不得根据结果修改 learning rate、contest consequence、Action 集合或增加 attribution selector。

规模规则已固化在 F1 harness：`founders < 500` 显式使用 CPU；`founders >= 500` 请求 `auto`，有 GPU 时走 hybrid GPU、无 GPU 时自动 CPU fallback。所有多 source 命令必须显式 `--max-workers`。

```bash
RESULT_ROOT="$(se-workspace path result)"

# mutation-timescale 修复后的主 development：512 founders / 128 objects，1024 cycles = 3072 ordinary world ticks。
PYTHONPATH=src python -m se.experiments.catalytic_feedback_network_incubation_f1 development \
  --output "$RESULT_ROOT/catalytic_feedback_network_incubation_f1_v3_scale8_1024cycle_development.json" \
  --cycles 1024 \
  --population-scale 8 \
  --seeds 5201 5202 5203 5204 5205 5206 5207 5208 \
  --max-workers 8
```

输出每 8 cycles 保存一次 alive / founder-lineage / feedback+plasticity phenotype / heritable learning-structure signature diversity / mutation accounting 轨迹。首先确认 ecological mutation 不再覆盖大部分出生、但长程仍有持续非零 mutation supply；随后判断选择是否能保留/放大学习结构，以及 high/low contest 下 response 是否开始产生可重复分化。founder-lineage bottleneck 继续记录，但不能与 learning-structure diversity 混为同一个指标。

若 1024 cycles 后仍跨 source 方向混乱，则审查 feedback identifiability、有效 experience 分布与 feedback-network 训练结构；**不要**机械继续加 tick、调 learning rate、减 contest consequence、缩 Action 空间或恢复任何 selector。只有 1024-cycle 的 source-health/结构多样性已稳定、且方向仍可能只是慢收敛时，才考虑 2048-cycle replication。
