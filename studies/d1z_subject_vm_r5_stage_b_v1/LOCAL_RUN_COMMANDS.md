# LOCAL RUN COMMANDS — d1z_subject_vm_r5_stage_b_v1

canonical target：`target.json`（sha256 `2dcd29016b8785a8a0283b9a24c95b1f5e691d8063db8889d050c62e95902d4e`）。
fresh formal seeds `77201..77204` 已由 `DEC-SUBJECT-NN-R5-STAGE-B-TARGET-FREEZE` 授权；gates/seeds/thresholds 不得改动。

## development（已执行，记录在案）

```bash
python studies/d1z_subject_vm_r5_stage_b_v1/run_development.py \
  --output-root <project-external>/r5_stage_b_dev
python studies/d1z_subject_vm_r5_stage_b_v1/independent_assessment.py \
  --records-root <project-external>/r5_stage_b_dev
```

## formal（G6）

```bash
ROOT=<project-external>/r5_stage_b_formal
python studies/d1z_subject_vm_r5_stage_b_v1/run_development.py \
  --output-root "$ROOT" --seeds 77201 77202 77203 77204
python studies/d1z_subject_vm_r5_stage_b_v1/independent_assessment.py \
  --records-root "$ROOT"
```

验收合同：

- `formal_report.all_supported == true` 且 `independent_assessment.all_supported == true`；
- 每个种子 raw record 落盘（`seed_<seed>.json`），assessor 输出 `independent_assessment.json`；
- 结果回收后不得修改 gates/seeds/thresholds；raw runtime/checkpoint 不要求入 Git，轻量 bundle 需足以重跑 assessor。
