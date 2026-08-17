# BIND-G0 first development run — invalid observer audit

Frozen target: `60f7432cf42e7a9847ac827eb35c096fe3c415f4ecb2ee000923561a73566458`

The first 8-seed execution completed and its frozen numerical gates were positive (8/8; assembler report SHA-256 `b6d9baf42cb3e69b7bb41eb31332adba87f0139a46539de8b71ee6d1eb41b01`; independent assessment SHA-256 `ec9c782676e09eb4c80a5d81a6a0e7e71aa7252560627adf28a3e82041c172df`). These numbers are **not qualified evidence**.

Before promotion, review found that raw records populated `node_learned_delta_zero_all_arms` as a constant `true` rather than measuring runtime state. The production configuration makes node writes unreachable (`write_enabled=false`), but the preregistered support condition required an observed exact-zero audit, and the raw-only assessor could not independently recover it from the record. Therefore the run is frozen as **INVALID_OBSERVER_AUDIT**.

No scientific threshold, target exposure, arm definition, learning rate, horizon, seed panel, or claim boundary may change in the replacement. The only permitted repair is to record actual runtime state needed by the existing exact-zero/nondeclared-write gates, freeze a new source identity/target, and rerun the complete 8-seed panel. `TOPO-T0` remains blocked.
