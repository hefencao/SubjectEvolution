# COMM-C5：固定通信仪器进入真实生态的本地桥接实验

## 1. 目的

COMM-C4b 已资格化一条受控因果链：sender 的 ThoughtEvent 经 C3 role-neutral carrier projection、物理 direct SignalEvent、C1 neutral receiver ingress 和既有 receiver Subject Graph，能够改变 receiver 的真实 categorical policy action。

C5 不再重复这个短程机制问题，而只检查：当这条**已经冻结的科学仪器链**的发送物理能量和错误决策 integrity consequence 真正结算到一个健康的 256-founder birth/death world 后，paired support、机制效应和周转有效性是否仍能维持。

C5 不是语言实验，也不是“通信已自然演化”的实验。sender/receiver role、cue、carrier protocol 和 task schedule 都是 study-only instrumentation。

## 2. source 与 pair support

每个 seed 从已资格的 256-founder source contract 建立共同 checkpoint。branch 前按照 seed + founder lineage stable hash 做结果无关划分：

- 12 个 sender reservoirs；
- 12 个 receiver reservoirs；
- 每个 reservoir 10 个 founder lineages；
- 共注册 240 lineages；
- 剩余 16 lineages 为 background；
- sender reservoir `i` 与 receiver reservoir `i` 构成 pair slot `i`。

每次 task 从 reservoir 中选择当前仍存活后代里 stable entity ID 最小的代表。一个 pair 只有 sender 与 receiver 两侧都有代表才算 completed。

正式机制比较只使用**同 seed、同 task、全部 12 branches 同时 completed 的 pair-slot 交集**。冻结最低共同 pair support 为 `8/12`，不得在看到结果后下调。

## 3. 因子面板

Conditions：

1. `receiver-current-visible`：receiver 当前直接可见 cue；communication 内容不决定 action，但 sender 侧相同仪器仍执行并结算成本。
2. `sender-only-asymmetric`：receiver 当前没有答案，只能通过固定 C4b communication instrument 获得 cue 信息。

Arms：

- `intact-communication`
- `balanced-opposite-content-equal-cost`
- `zero-content-equal-cost`
- `transport-cut-equal-sender-cost`
- `receiver-cut-equal-sender-transport`
- `no-direct-communication-no-projection-cost`

六个 source `15101～15106`，每 branch `480 tick`，task ticks 为 `64/128/192/256/320/384/448`，checkpoint 为 `120/240/360/480`。

## 4. 真实生态结算

每个 task episode 由 C4b 固定仪器产生 12 个 receiver actions 与 sender physical energy debit。只对当前 completed pair 进行结算：

- ecological sender 支付该 pair 的真实 sender energy debit；
- receiver 正确时 integrity damage = `0`；
- receiver 错误时 integrity damage = `0.75`。

不会把 C4b task resource bundle 或公共 signal field 注入生态 world，不做单一资源补偿，不根据 arm/entity/lineage 做保护或反馈。

## 5. 有效性门

Reactive branches 使用既有 T14 checkpoint health contract，证明固定仪器和成本本身没有破坏健康周转底物。

Asymmetric branches 中 alive、birth/death 和 integrity 可能就是 communication treatment 的结果，因此不强制与 reactive 达到相同 alive 门；只要求：

- 每 checkpoint alive fraction ≥ `0.25`；
- final cumulative births / initial ≥ `0.5`；
- final living descendants / initial ≥ `0.25`；
- final mean generation ≥ `0.3`；
- final founder fraction ≤ `0.75`；
- 每个 task 的全部 12 branches common pair support ≥ `8`。

## 6. 机制门

只在 common pair support 上统计：

- reactive 所有 arms correct fraction ≥ `0.95`；
- asymmetric intact ≥ `0.95`；
- asymmetric balanced-opposite ≤ `0.05`；
- intact/opposite/zero/transport-cut/receiver-cut 五个 sender-side equal-cost arms 的 sender energy debit 必须逐 pair 精确相同。

## 7. 注册生态 consequence

每个 source 中，asymmetric intact 的**注册 task receiver integrity damage**必须分别低于：

- zero-content；
- transport-cut；
- no-direct。

人口、出生、死亡、代际、energy、integrity 和四资源 harvested/requested 均独立报告，不合成 scalar fitness/value score，也不要求统一方向。

## 8. 本地执行与恢复

完整面板为 `72 × 480 tick`，默认由本地执行。runner 每 120 tick 保存 progress checkpoint：

```text
verify-target
→ optional smoke
→ prepare-sources
→ run-all --resume
→ status
→ assemble
→ assess
```

`status` 只有在 source/branch identity、canonical checksum、正式 checkpoint/task panel全部一致时才计为 complete；`assemble` 在 72/72 canonical 前拒绝产生正式 study。

## 9. 禁止外推

C5 即使通过，也只说明**固定 C4b communication instrument 可以在真实生态周转中保持预注册因果 effect 与 consequence accounting**。它不能证明：

- sender/receiver role 自主演化；
- 主体自主决定发送时机或目标；
- carrier protocol 是语言；
- communication 提升一般 fitness；
- 自然选择偏好通信；
- 对象指称、句法或组合语言；
- ST-0 structured sensory ingress。

真正的 communication behavior evolution 必须在 C5 之后单独设计 changed factor 与 controls。
