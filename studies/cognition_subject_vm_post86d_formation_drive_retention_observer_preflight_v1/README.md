# post-86D formation → drive → retention observer preflight v1

本 study 是 v0.796 后的 **development-only / nonfresh / apparatus** 单元，不检验任务成功，也不把任何 observer 分类写回主体。

固定 development identity：`seed=7970001`、`256 ticks`、24→64 entities。配置回到普通 **86D Knowledge-OFF U0**：NGLK OFF、GenomeOrganization OFF、legacy-flat input、ordinary topology owner `0.01`。结果为零仍然有效；禁止 seed replacement、window extension、run-until-positive 或机制 rescue。

## 无条件漏斗

分母固定为 **所有 ordinary accepted births**，不能先挑 trace-positive、input-positive 或后续存活个体。

- **F0**：accepted birth。
- **F1 formation**：birth-time structural graph 中，从任一 active direct-input node 沿 expressed/nonzero-gate edges 可达至少一个 active trace node。它是 role-neutral `input → graph → trace` affordance，不读取端口语义、任务、fitness 或 outcome。
- **D drive**：同一 newborn stable entity、同一 birth-time candidate node 在以后 authoritative activation 中真实出现 nonzero direct-input/incoming-edge contribution；另记最终 nonzero trace contribution。
- **R retention/opportunity**：只读 ordinary survival、`REPRODUCE` intent、accepted-parent birth，以及 formed parent 的 child 是否仍有相同 role-neutral input-source/trace-address affordance。它不是 reward 或 Selection qualification。

observer 只 patch 当前 Simulation instance 的 production contribution-trace row selector/stager；真正计算仍由 production activation 完成。baseline 与 observed 必须 final full-checkpoint state/config exact parity，否则 apparatus fail closed。
