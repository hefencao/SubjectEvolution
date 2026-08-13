# Historical — v0.4 GPU 混合执行阶段

> non-normative 历史快照：只用于追溯当时实现/计划/验证，不是当前架构、状态、流程或下一步 authority。当前权威位置见 `docs/PROJECT_GOVERNANCE.md` 的文档职责矩阵。

本阶段将已对照的 GPU 基础层接入运行时：无状态随机键、环境/信息场、规则网格、观察构建、演化策略批处理和采集冲突计划。`--backend gpu` 是显式的混合模式：环境/信息场由设备权威演进，实体与社会状态目前由 CPU 提交。CPU 参考路径是语义对照，但提交执行器不永久绑定 CPU。它不是“悄悄回退”的自动优化，也不是完整设备驻留世界循环。

## 后端选择

GPU实现以可选的 CuPy 后端提供。没有安装 CuPy 或没有可用 CUDA 设备时：

- `cpu` 后端继续使用 NumPy；
- `auto` 后端安全回退到 NumPy；
- 明确要求 `gpu` 时给出可操作的错误，而不是悄悄改变实验模式。

这避免在 CPU/GPU 对照实验中误把回退执行当作 GPU 结果。

安装时应选择与目标 CUDA Toolkit **主版本**匹配的 **CuPy ≥ 12** Conda 包或 wheel；项目不把某个 CUDA 版本硬编码为强制依赖。CUDA 13.x 使用 `cupy-cuda13x`，CUDA 12.x 使用 `cupy-cuda12x`，且两种 CuPy wheel 不能并存。该版本要求保证严格阶段所需的 `lexsort` 和 `ufunc.reduceat` 可用。

在本工作区的 WSL2 / CUDA Toolkit 13.3 环境中，需先使动态链接器能定位 Toolkit：

```bash
conda activate se
python -m pip install -U cupy-cuda13x
export CUDA_PATH=/usr/local/cuda-13.3
export CUDA_HOME="$CUDA_PATH"
export LD_LIBRARY_PATH="$CUDA_PATH/targets/x86_64-linux/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
```

若 CUDA 安装位置不同，改用该位置；建议将变量放入 `se` 环境的激活脚本。CPU 模式不依赖这些变量。

## 已迁移语义

| 阶段 | GPU组件 | 对照规则 |
|---|---|---|
| 1 | 无状态键、Uniform、Bernoulli、Normal、Categorical | 相同随机键应给出相同离散结果；浮点分布按容差比较 |
| 2 | 四资源场、危险场、三通道信息场 | 固定配置和 tick 下比较字段、年龄及采集分配 |
| 3 | cell ID、稳定排序、cell 边界、局部伙伴采样 | 稳定 ID 不变；固定种子下伙伴槽位一致 |
| 4 | 场/伙伴观察、感知噪声、信息分类 | 观察 schema 不变；CPU 固定槽与 GPU 紧凑槽均消费同一个稀疏 `DirectMessageObservationPlan` |
| 5 | 可遗传策略矩阵、动作采样与方向选择 | 相同种子小场景动作一致；浮点状态按容差比较 |
| 6（采集子集） | `GpuActionConflictResolver` 的采集行定位、`(cell_id, entity_id)` 稳定排序和公平分配 | 只读快照输入、返回主机 `HarvestResolution`；资源只在后续设备字段提交阶段扣减 |
| 7（CPU计划边界） | `ShareResolution → RelationUpdatePlan` | 后端无关、规范事件顺序；固定关系槽仍由 CPU 提交 |
| 8（CPU计划边界） | `BirthRequestPlan → BirthAllocationPlan`、`DeathEventPlan` | 出生计划记录容量仲裁版本、候选/槽位数和稳定父 ID；槽池版本固定分配快照；死亡先记录事件、主体图更新后再统一回收槽位 |
| 8.5（观察边界） | `DirectMessageObservationPlan`、整步传输计数 | CPU 保留固定注意力槽；GPU 仅上传实际事件并只为实际接收者保留原容量归约宽度 |
| 9（CPU计划边界） | `GroupDetectionSnapshot → GroupLabelPlan` | 标签规划器只读快照并输出规范群体聚合/成员分段；社会状态与候选主体图分别提交同一计划 |
| 10（设备镜像边界） | `EntityDeviceCommitPlan → DeviceEntityState` | CPU 提交最终值形成版本化补丁；设备拒绝陈旧计划，高密度连续复制、低密度升序散射 |

所有高竞争字段写入采用稳定 `(cell_id, 原始顺序)` 排序和分段归约。每个 cell 最后只写一次，避免 GPU 浮点 `atomicAdd` 的非确定累加顺序。信号发射以 `SignalEmissionPlan` 的有序单通道批次提交：高频事件可以追加到低频**目标通道**的待发队列；到期时该通道按到达顺序合并为一次传输与严格归约。未到期通道不会创建零填充列，也不会跨越主机/设备边界。默认 `[1,1,1]` 是无队列直通，字段扩散/衰减仍每 tick 执行；较长周期是显式信号交付延迟，而非隐式跳过字段更新。

GPU 的 SplitMix64 键生成使用单个 CuPy 元素核融合上下文混合、draw index 和最终器；其 `uint64` 输出由 GPU/CPU 位级测试固定。设备观察和策略调用的概率、标准差和动作 mask 都已由配置或前置计算保证有效，因此内部调用避免重复的主机同步校验；公共采样 API 默认仍执行输入校验。

GPU数组仅包含原本的世界字段。策略仍只读取既有观察结构，不能读取 cell 排序、中间归约或设备诊断数据。

## 混合边界

设备侧：环境与信息场的权威更新、信号场发射、采集计划（稳定键排序与公平分配）、资源提交、规则网格、伙伴采样、场与伙伴观察、策略 logits/采样/方向。

CPU侧：延迟消息队列的所有权及批量解码、行动意图、位置/能量提交、分享/关系事件计划与固定槽应用、生命周期提交、群体计划与主体图提交、CSV 和检查点。直接消息以 NumPy 数组批次排队并形成规范稀疏 `DirectMessageObservationPlan`；CPU 参考可按需物化 `active × capacity` 固定槽，GPU 当前只上传 receiver row、slot 和 payload，在设备上为实际接收者构造紧凑固定槽。分享结算输出自包含 `ShareResolution`，关系事件以规范 `RelationUpdatePlan` 按拥有者局部顺序分轮提交。繁殖接受输出带父实体/主体来源的 `BirthRequestPlan`，版本化槽池生成确定的 `BirthAllocationPlan`；死亡在主体失活和槽位回收前生成带组合死因与最终状态的 `DeathEventPlan`。群体规划器读取 `GroupDetectionSnapshot` 并输出含实体标签、群体聚合和一次分段成员表的 `GroupLabelPlan`；社会状态与主体图各自验证后提交。CPU 提交后的观察相关最终值由 `EntityDeviceCommitPlan` 同步到持久 `DeviceEntityState`，稳定 ID/genotype 只随生命周期稀疏更新，群体字段只在重算或生命周期变化时更新。批量 `run()` 在结束前才同步完整环境/信息字段镜像。

行动冲突不属于某个设备后端：`execution.py` 接收只读 `ActionResolutionSnapshot` 和意图批次，输出不修改世界的 `ActionResolutionPlan`。CPU 运行使用严格 CPU 排序；GPU 运行默认以 `GpuActionConflictResolver` 仅替换采集子计划，并继续复用 CPU 的分享和繁殖规则。`run.gpu_harvest_conflict_planner=false` 可切回 CPU 键构建以做部署剖析；两条路径都只返回计划，提交器只接受计划中的已解析结果。当前资源提交器位于设备、实体提交器位于 CPU；未来可移动提交器，但不得合并解析与写入或绕过版本/单写者校验。

控制仲裁同样独立于设备后端：`control.py` 先记录控制来源、承载体和策略决策，再由仲裁器生成可进入意图阶段的单一决策。意图可保留完整贡献主体与权重。当前身体策略走单提案快速路径；社会、谱系、制度、Hero/RL 或外部控制器可以实现加权、优先级、否决或竞价仲裁，但不能跳过意图/解析/提交边界。

`control.heuristic_social_guidance` 会为已采样的资源移动覆盖方向，因此只允许 `entertainment` 协议。它不读取 GPU 内部真值，也不增加设备字段或观察回传；元数据和轨迹仍记录规则及实际应用次数，但结果不得并入科学基线。

`independent-foraging-override` 的 `independent-foraging-v1` 会直接替换行动，只保留为娱乐版本；旧名 `restore-autonomy` 仅作兼容别名。默认 `scientific` 协议在执行前拒绝它；娱乐模式仍固定 CPU/GPU 的处理队列、接管标志、行动与结果，并在干预记录写入 `kind=direct-action` 和 `direct_action_control=true`。该路径用于演示/压力测试，不用于科学解释。

关系状态仍由 CPU 持有，但不再在每个 tick 对完整固定槽位表做衰减或死链接扫描。分享写入与低频群体检测是关系值的消费边界：系统在那里按累计 tick 数物化几何衰减；只有发生死亡时才清理死目标。该优化不让 GPU 策略读取关系内部真值，也不改变 `Snapshot → Plan → Commit` 的提交边界。

`step_seconds` 是世界 step 本身；`window_seconds_per_tick` 统计上一个报告窗口内的墙钟平均，包含日志和检查点等非 step 工作。应使用后者和 `run_metadata.json` 的 `wall_seconds` 判断实际吞吐。`gpu_h2d_bytes`、`gpu_d2h_bytes` 统计一个 step 在运行时显式边界上传输的数组 payload；`gpu_direct_message_events` 和 `gpu_direct_dense_bytes_avoided` 分别记录稀疏接受事件及相对旧固定全表规避的主机上传字节，不包含 CUDA 驱动协议开销。

## 验证方式

测试套件始终运行 NumPy 对照；检测到可用 CuPy 时还会运行 GPU 对照。建议在目标设备上执行：

```bash
conda activate se
export CUDA_PATH=/usr/local/cuda-13.3
export CUDA_HOME="$CUDA_PATH"
export LD_LIBRARY_PATH="$CUDA_PATH/targets/x86_64-linux/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
python -m pytest -q
```

对环境、信息场和资源提交的独立性能/一致性检查：

```bash
python scripts/verify_gpu_foundation.py --config configs/mvp_small.json
```

运行完整 GPU 路径：

```bash
python -m subject_evolution.cli \
  --config configs/mvp_100k.json \
  --output runs/mvp_100k_gpu \
  --backend gpu
```

本工作区已在 WSL2、NVIDIA GeForce RTX 4070、CUDA Toolkit 13.3 和 `cupy-cuda13x==14.1.1` 上通过完整 CPU/GPU 测试，包含 136 列演化基因组的持久镜像、稀疏继承提交、周期演化评估、繁殖闭环、版本化中性容量仲裁、即时/滞后利益流守恒、真实上下文低频下载、行动一致性、环境反转、娱乐行动覆盖和共享前史分叉。三步 CPU/GPU 同种子场景动作计数一致，字段状态只存在小的 FP32 容差；`--ticks 16` 的字段最大绝对误差为 `2.12e-6`，小于 `5e-6` 容差。新增采集计划测试逐项比较稳定行/单元排序、分配、失败码，并断言设备资源在计划阶段不变；GPU 克隆测试还确认反事实分支重绑定自己的设备运行时。关系维护优化的已预热单 step `cProfile` 由约 `0.112秒` 降至 `0.077秒`；融合随机键使同一剖析中随机相关累计时间从约 `18ms` 降至 `6ms`。三通道稠密共享排序虽然在 131,072 事件微基准中为 `3.19×`，但 300 tick 端到端运行没有提升，且会阻碍异频通道；默认运行时因此采用稀疏、有序的发射计划。默认 `[1,1,1]` cadence 是不入队的直通快路径；`(1,3,2)` 异频 cadence 的端到端 CPU/GPU 对照也已通过。阶段 8.5–10 的 100k/300 tick 数字来自旧固定行为公式，只作为历史迁移记录，不能代表当前演化策略吞吐；当前 100k/5 tick 冒烟在预热后约 `0.081秒/tick`，短窗口不构成性能承诺。字段和策略观察当前仍固定为三通道。每通道传播频率或可变通道数必须作为显式模型配置实现，不能由调度器隐式跳过。

GPU→CPU 提交视图压缩现已暂停：减少传输字节没有在阶段 10 转化为端到端墙钟收益。项目先进入 M4 主体偏移；未来只有在完整剖析证明价值后，才按“行动解析与实体提交完整驻留域”恢复迁移。任何设备提交仍复用已解析、版本化计划，不能让策略核直接改写权威世界。
