# SUBJECT-NN E6 Exposure gate QUALIFIED (development grade)

状态：**EXPOSURE_GATE_SUBSTANCE_QUALIFIED_DEVELOPMENT_GRADE**。依据 v0.285 预注册
面板（Q1 7/16 PASS、Q3/Q4 PASS）与 v0.286 修正恒等式对同一 raw 记录的机械重算
（Q2' 16/16 PASS），判定：**普通随机探索可重复地产生联合、可审计、无答案注入且
能进入下游消费的有效行为上下文——Exposure 门实质成立**。

Learning 门与 Selection 门保持开放；**催化筛选继续 `HOLD`**。

## 判定输入

| 输入 | 值 |
|---|---|
| 资格面板 target | `1ebd27c9136e656a08699dbca36d0a87cb18d2ce52d171dd29e929bae6bf8067` |
| panel report | `b22e5e04ff5a44d08493a1d471de44fe31066813294e3ebb03c549175e6a6383` |
| Q2' 重算 | `c813cd0ab008abfd86ae0e8d39d5174cadc13acee38370942ab82a05a674e0db` |
| seeds | `93001..93016`（全新）× 1024 ticks |
| runtime | epoch ≤0.259.0（含两缺陷修复与 C1 消费实施） |

## Q1–Q4 终判

- **Q1**：7/16 source 完成自然全链（joint>0、matched>0、staged>0、consumed>0），
  另有 3 个大 joint 源全链成立；阈值 4 为保守预注册。
- **Q2'**（修正恒等式）：信封级 `SB−CB−remap_env−all_absent ∈ {0,1}` 与行级
  残差 ≥0 在 **16/16** 成立；残差即终局 pending 信封的 matched 行数（4/2/4…）。
- **Q3**：无答案注入（结构保证）。
- **Q4**：回溯零失败。

## 该资格覆盖与不覆盖

覆盖：随机探索产生联合有效行为上下文这一 Exposure 成分，在独立新鲜样本上
可重复、可审计、无答案注入。

不覆盖（仍开放）：
- Learning 门：消费 support 是否产生可重复、cut 可隔离的行为显化学习；
- Selection 门：该结构是否带来跨代 heredity/fitness 差异；
- 催化筛选启动：须三门全部关闭后另立合同；
- Exposure 的 formal 级（formal_evidence）升级：如需 formal 面板另立预注册。
