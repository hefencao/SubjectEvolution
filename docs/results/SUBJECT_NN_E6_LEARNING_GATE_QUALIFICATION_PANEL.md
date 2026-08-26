# SUBJECT-NN E6 learning gate qualification panel

状态：**COMPLETE_LEARNING_CHANNEL_SUBSTANCE_OBSERVED_4_OF_16_PREREGISTERED_THRESHOLD_NOT_MET**
——Learning 门保持**未决**。4 个独立新鲜种子对首次给出"E6 身份绑定信用通道产生
世界层行为差异"的直接证据；但可重复性判据 L1（≥8/16）未达，按冻结合同不作门
关闭声明、不追加轮次救结果。

## 冻结身份

- Git 标题：`[EVOLVE-SUBJECT] subject-nn: qualify learning gate on fresh seed pairs`
- study：`SUBJECT-NN-E6-LEARNING-GATE-QUALIFICATION`
- target canonical SHA-256：`27992092e9f4cbddc7120d0b0ac26bb5c6becffa44b0cdae7cf0df4b825db7f1`
  （最终版；此前两次冻结因布线修正作废，均发生在任何 fresh run 之前）
- panel report SHA-256：`41c91a0f9eb021d78427307665041c8f2434eedadce1a92f59f14064d970c0c7`
- panel：seeds `94001..94116` × 2 臂 × 1024 ticks；intact=完整治理配置；
  `e6_binding_cut`=仅 `emission_credit_binding_enabled=False`（lifecycle schema
  同步回落 DISABLED），其余全部相同

## 仪表更正记录

第一次运行尝试因臂分离失败作废：外层配置覆盖被 runner 内部二次 patch 覆盖，
两臂实际同配置（matched 完全相等被 L2 检查当场发现）。修正为参数直传并以
单种子 smoke 确认分离（intact matched=24 / cut=0）后才重新冻结并正式运行。
作废运行的数据未被读取用于任何结论。

## 结果

| 判据 | 结果 |
|---|---|
| L1 可重复性（≥8/16 identified） | **FAIL：4/16** |
| L2 通道隔离 | PASS（cut 臂 matched/staged/consumed 全零，16/16） |
| L3 行为显化 | PASS within identified：4/4 对出现累计 ordinary successes 差异 |
| L4 无答案注入 | PASS |

identified 对明细：

| seed | intact binding | first_divergent_tick | success diff | identified |
|---|---:|---:|---:|:---:|
| 94005 | yes | 158 | yes | yes |
| 94010 | yes | 99 | yes | yes |
| 94011 | yes | 165 | yes | yes |
| 94012 | yes | 723 | yes | yes |

（另有 5 对 intact binding>0 但 1024 ticks 内未发散；7 对 binding=0 自然为零。）

## 边界判读

- **实质新证据**：E6 身份绑定信用通道在 4 个互不相同的新鲜 substrate 上产生
  cut 可隔离、行为显化的轨迹差异——这是"消费的 support 改变世界结果"的首批
  直接因果证据（此前 v0.269/0.275 只针对全通道 plasticity 且仅 observer 层）。
- **门状态**：L1 预注册阈值未达 → Learning 门保持未决；不得以"4/16 也算"事后
  放宽；不得追加轮次或换种子重试本判据。
- 后续合法方向（另行预注册）：观察者侧分析 identified 与非 identified substrate
  的结构差异（如 joint 密度、消费时点分布），形成对"何种前提使该通道生效"的
  可检验解释后，才允许新判据的新面板。

Selection 门与催化筛选状态不变（HOLD）。
