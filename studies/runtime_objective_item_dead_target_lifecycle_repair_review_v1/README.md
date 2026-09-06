# ObjectiveItem dead-target lifecycle repair review v1

Zero-Simulation source-first review of the shared lifecycle blocker found by v0.649. The selected repair stays inside the existing working-set owner and existing `SubjectVMRuntime.release_deaths()` transaction: use exact stable `(entity_id, subject_id)` deaths to invalidate live-owner ObjectiveItems that target those identities, then cascade already-defined parent-missing invalidation. Do not weaken validation, add an F1 hook, rebind identities, or alter retention/readback/selection semantics.
