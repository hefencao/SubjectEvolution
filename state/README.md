# SubjectEvolution machine state governance

`state/` 是每轮工作的**第一读取状态平面**。它不替代 Markdown，也不把完整历史重新复制一遍；它只索引当前 capability、experiment、hypothesis、decision、evidence 及它们的交叉关系，使新聊天窗口不必从最近几份长文档重新猜测项目状态。

固定第一读取顺序：

1. `state/governance_manifest.json`
2. `state/capability_registry.json`
3. `state/experiment_registry.json`
4. `state/hypothesis_ledger.json`
5. `state/decision_ledger.json`
6. `state/evidence_ledger.json`
7. 再按 manifest 的 `authority_order` 读取 Charter / Governance / Architecture / Status 与当前实验文档。

`state/governance_incidents.json` 独立实现“同类错误第二次出现 → 自动化评估”的规则，不属于五个科学 registry。

操作入口：

```bash
se-workspace governance status --project .
se-workspace governance check --project .
```

`governance status` 用于快速恢复当前/下一状态；`governance check` 验证 registry cross-link、stop-first、解释竞争、新机制进入门槛、target/正式证据、worker flag、重复错误自动化与可选 handoff/delivery naming。
