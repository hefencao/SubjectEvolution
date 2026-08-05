# ThoughtEvent T17：独立 source 成本边界复现

T17 使用三个新的独立 source（13801～13803），保持 T14/T16 的 480 tick、健康门槛、shared checkpoint 和 identity/zero-content/no-recall 等成本控制，只复测 T16 的安全点 `0.000015625` 与首个更高失败点 `0.00003125`。

本研究只审计尺度边界能否跨 source 复现，不授权自然选择、生态适应度、认知价值、multi-head、retention 或语言结论。
