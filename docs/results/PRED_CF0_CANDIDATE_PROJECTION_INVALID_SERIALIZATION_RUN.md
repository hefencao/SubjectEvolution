# PRED-CF0 first formal invocation — invalid serialization run

## Status

`INVALID_DEVELOPMENT_EXECUTION_SERIALIZATION`

The first invocation under frozen target `a00292c3f8ded39d49d3436481e58f29c7c7dde3738be509e64d3e173f73b336` did not produce a valid development record. `run_record()` reached record hashing with a NumPy boolean in the gate map, and Python JSON serialization raised `TypeError: Object of type bool is not JSON serializable` before any `seed_*.json` was written.

The external output directory contained an empty `raw/` directory after the failed invocation. Therefore this invocation is not positive, negative, or partial scientific evidence and must not be assembled or qualified.

## Repair boundary

Only record serialization is repaired by converting gate values to native Python `bool` before hashing/writing. No scientific parameter is changed:

- development seeds remain `68101..68108`;
- four contexts and leave-one-context-out assignment remain unchanged;
- A0/A1 relation remains unchanged;
- ordinary BIND training remains 64 epochs on the other three contexts;
- held-out direct outcome exposure remains zero;
- candidate feasibility, physical action-node-slot permutation and candidate-disabled controls remain unchanged;
- all support/stop thresholds remain unchanged.

A replacement target with a new source identity is required and must explicitly supersede `a00292c3...`. Formal development may resume only after that replacement target is frozen and committed.
