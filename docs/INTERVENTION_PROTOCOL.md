# 干预与娱乐协议专项合同

定位：**只定义 intervention taxonomy、direct-action 禁区与 entertainment 模式边界。** 通用科学推断、probe 隔离和“不能把期望结果写进主体”的长期规则只由 `docs/PROJECT_GOVERNANCE.md` 维护；当前实现状态只由 `docs/PROJECT_STATUS.md` 维护。

## 1. 科学干预的用途

干预用于观察系统响应，不得把期望结果直接写成行动、价值或被验证能力。所有干预必须通过公开的 intervention owner 进入，并在运行元数据中保留类型、目标范围、是否直接控制行动以及允许协议。

这里不重复通用因果推断与 probe 规则；若干预会直接实现当前实验正在验证的能力，按 `docs/PROJECT_GOVERNANCE.md` 的 probe/capability isolation 规则处理。

## 2. 类型化干预

| 类别 | 合同含义 |
|---|---|
| `introduce-existence` | 引入一个受约束、可持续或可复制的新存在；建立后不再由 harness 持续直接控制其宿主 |
| `modify-existence` | 修改或切断既有存在的状态、关系或输出能力 |
| `modify-environment` | 修改存在共同面对的外部条件 |
| `modify-rules` | 显式改变世界或演化规则，并作为独立模型身份记录 |
| `direct-action` | 在 ordinary policy 之后直接替换/覆盖行动；只允许 entertainment，不构成科学主体能力证据 |

道德、规范、模因等若作为“存在”进入模型，至少需要独立身份、跨承载体持续、复制/传播路径、可变异状态、维持/传播约束，并且只能通过公开 observation/control 边界影响承载体。固定 reward、固定 moral logit 或宿主命令不满足这个合同。

## 3. `scientific` 与 `entertainment`

`run.experiment_mode="scientific"` 下，不允许 sampled Action 替换或启发式方向覆盖冒充主体能力。物理 Action 语义、可行性、环境动力学、继承/突变机制等模型规则可以固定，但必须进入配置/运行身份并保持来源可审计。

显式选择 `run.experiment_mode="entertainment"` 后，可以启用面向玩法、演示或压力测试的直接控制机制。它们必须保留 `direct_action_control` 或等价 provenance，并且结果不得并入 scientific baseline。

## 4. 文档边界

- 长期科学/推断/probe 治理：`docs/PROJECT_GOVERNANCE.md`；
- 当前 intervention owner 与系统依赖位置：`docs/ARCHITECTURE.md`；
- 当前项目状态：`docs/PROJECT_STATUS.md`；
- 冻结干预实验结果：`docs/results/`。

本文不维护项目当前阶段、下一实验、Git/测试流程或任何正式面板数字。
