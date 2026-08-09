# Project-level configs

This directory contains reusable project-level simulation presets. Configuration files contain scientific data only and do not embed Python import paths.

Study-specific candidate configs are colocated with their design under `studies/<study>/protocol/`. Their exact execution order belongs in that study's numbered `commands/` directory rather than in this README.

For any run, the output root belongs under `runs/`. Each single run writes `run_plan.json` before stepping; each multi-seed run writes `multi_seed_plan.json`. Checkpoint cadence controls recovery artifacts, not report freshness.

D0 files use `env` in filenames while JSON fields retain the full `environment_*` terminology.

## Resource and processing presets

- `mvp_short_d3c_external_recycling_longrun.json`: conservative pre-harvest intake plus identity-preserving external residue recycling.
- `mvp_short_d3d_persistent_resource_renewal_longrun.json`: role-free persistent moving renewal targets with separately audited numerical inventory settlement.
- `mvp_short_d3e_spatial_processing_longrun.json`: phase-shifted abiotic processing support with explicit per-unit execution cost.

## Large-population GPU presets

- `mvp_d3i_gpu_scale4_longrun.json`: density-preserving scale-4 source run.
- `mvp_d3i_gpu_scale8_longrun.json`: density-preserving scale-8 source run.

Both retain aggregate mechanism and cost counters while suppressing selected dense observational logs. These switches do not change scientific semantics. Checkpoint storage must be measured on the target environment, and GPU results require the target parity gate.

## Demographic source audit presets

- `mvp_d3j_gpu_scale4_demographic_audit.json`: fixed pilot.
- `mvp_d3k_gpu_scale4_settled_regime_audit.json`: unprotected continuation for post-bottleneck source assessment.
- `mvp_d3l_gpu_scale4_regime_resolution.json`: fixed regime-resolution run.
- `mvp_d3m_gpu_scale4_memory_stability.json`: memory-stability repetition with bounded unused-cache policy.

## Tiered exploration

The reusable smoke preset remains `mvp_d3n_exploration_smoke.json`. Candidate-specific screen, replication, confirmation, and robustness configs now live inside the owning study directory so their scientific design, frozen evidence, and commands cannot drift apart.

## Subject Graph VM Stage-1 smoke

`mvp_short_subject_vm_stage1_smoke.json` enables only the inert Stage-1 fixed-capacity container on a short CPU-friendly run. It is for lifecycle/checkpoint neutrality verification, not emergence, cognition or subjecthood experiments.

### `mvp_short_composable_abiotic_environment_v1.json`

ENV-01 v6 短程机制配置：以统一零均值 component grammar 构造 terrain、signal openness 与 hazard；仅用于机制/CPU-device/checkpoint/provenance 验证，不构成 environmental plurality 资格。

### `mvp_short_minimal_material_closure_v1.json`

ENV-E1 world-only 最小物质闭环机制配置：三个 sparse objects、五个 material coordinates 与五条既有 `transfer / transform / decay` edge 形成单一强连通 material cycle；用于守恒、checkpoint、scheduler 与 observer-side closure accounting 验证。它不启用 subject-object interaction，不按 population/alive/outcome 调节供给，也不构成 environmental plurality 资格。

### `mvp_short_spatial_niche_composition_v1.json`

ENV-F world-only 时空生态机会机制配置：在 ENV-E1 强连通 material cycle 上叠加 `abiotic-process-window-gates-v1`，按 source/transfer-target object cell 采样 composable terrain/hazard，令既有 process 在不同 tick/位置具有不同物理可用窗口。Gate 不创建或销毁 material，不读取 subject/population/alive/outcome，也不构成 ecological niche differentiation 或 environmental plurality 的正式资格。
### `mvp_short_subject_object_endogenous_intent_v1.json`

SUBJ-OI1 主体侧低语义对象交互 intent owner 机制配置：在 ENV-D observation + ENV-E2 resolver 上启用 append-only inherited linear router，产生 `NONE / CONTACT / TRANSFER / DEPOSIT` intent；stable object ID、raw object material、reward/utility、lineage/group/population/outcome 均不是输入，Subject Graph consumer 仍关闭。代表 run 只用于机制/provenance/checkpoint 验证，不构成 object-use、planning、learning、fitness 或 selection 资格。
- `mvp_short_object_custody_contested_access_v1.json`：ENV-E3 代表配置；在 SUBJ-OM1 world 上启用 identity-preserving object custody、contained exposure/detection 与 detection→agility contested-access。初始对象全部 free，normal run 不自动产生 custody transition。
