# SUBJECT_HEREDITY_JOINT_REPRODUCTION_DESCENDANT_ANCESTRY_FITNESS_V1_EXECUTION_HALTED

- status: `HALTED_MECHANICAL_CHECKPOINT_RESOLVER_IDENTITY_ASSESSMENT_FORBIDDEN`
- frozen target canonical: `80e212a194cf14dbdf84fe418293f4709667f9832d9c272f842e69a23054818c`
- target file SHA256: `54012618cf9ff65e247352f5809907d1e93441b18010d69c26d78e00bff8d0eb`
- fresh identity: `410101..410132` (**permanently retired**)
- formal invocation: exactly once, `--max-workers 16`
- started: `410101..410116`
- final seed dirs: **0**
- partial seed dirs: **16**
- `seed_result.json`: **0**
- `execution.json`: absent
- independent `assessment.json`: absent / forbidden
- Simulation step calls before halt: **0**
- operator halt manifest canonical: `6db9640c98df96aa08732a46363cf8238f22bfe2b7681519a9b26dca750dd6c8`
- operator halt manifest file SHA256: `53d723a9d4528ee6c39cfaf13ffe73db336c6e494085d226f4ec3d261428303f`

## What happened

The first 16 child processes all failed at the initial rolling `save_full_checkpoint()` before any `Simulation.step()`. Their stderr files are byte-identical (`7fbb02677713fbde79d9be92f01a8c92ab4457596e9a3ceb6d14beea7f5ad7de`) and report:

`full checkpoints currently support only the built-in deterministic CPU/GPU conflict resolvers`

The preregistered study injected a study-local `RecordingConflictResolver` into `Simulation` so it could observe the pre-capacity valid-reproduction order. The checkpoint owner intentionally accepts only built-in `DeterministicActionConflictResolver` / `GpuActionConflictResolver` instances. Therefore the failure is a **study observer/checkpoint compatibility defect** before the first world step, not a joint-reproduction effect and not a scientific negative.

## Frozen boundary

No partial scientific raw is interpreted. The independent assessor was not invoked. The 410xxx target, result root and log identity may not be resumed, rerun, overwritten, assessed, pooled or reused. Seed replacement, horizon extension and run-until-k are forbidden.

The only legal next path is the separate zero-Simulation source-first repair review and, if admitted, a study-local checkpoint-compatible observer repair plus historical/nonfresh mechanical preflight. Any future scientific execution requires a new target, new fresh family, new result root and new log directory. Selection/V7 remain HOLD.
