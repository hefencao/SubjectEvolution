# World-Intent neutral feedback target-switch panel

这是旧 ObjectiveItem recording-only panel 的 paired control：只把输入 schema
切换到 v0.237 已准入的 `objective-entity-relation-objective-item-feedback-input-ports-v1`
（width 86），使同一 bounded item 额外暴露 `world-feedback-present/success/age`。

旧的 width-74 面板不被替换，继续作为 no-feedback control。两者都使用相同
role-neutral graph 规则、seeds、ticks、world owners 与 observer；不预装 X/Y/A/B、
Goal、正确 target、priority、selector 或 solver。target-switch 只在报告外部由
`analyze_target_switch.py` 观察，缺失/歧义 proposer join fail-closed。

该面板不能把 zero switch 解释成能力 negative，也不能把出现 switch 解释成
`X/Y→A→B` 资格；它只是检查已完成的中性 feedback-context 是否让自然暴露更可识别。
