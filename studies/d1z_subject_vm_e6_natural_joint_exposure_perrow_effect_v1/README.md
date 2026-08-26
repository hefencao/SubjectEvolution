# SUBJECT-NN natural joint-exposure long-horizon rerun

v0.284 measures the effect of the implemented per-row owner consumption (v0.282 design / v0.283 implementation, epoch 0.259.0)
(epoch 0.257.0 emission-credit clip fix; epoch 0.258.0 item-continuation
invalid-address fix) with corrected instrumentation:

- cumulative counters (`emission_credit_scheduling_accounting`,
  `emission_carrier_lifecycle_accounting`, `emission_carrier_accounting`)
  are snapshotted every tick and analyzed as finals + consecutive-tick delta
  histograms - they are never summed;
- `emission_carrier_lifecycle_accounting` is captured, so lifecycle
  staged/consumed rows and all drop reasons are visible for the first time in
  a natural long-window panel;
- structural joint counting (candidate and operation level) is identical to
  v0.262/v0.264/v0.277.

Same frozen window as the halted panel: seeds 91901..91908, 1024 ticks,
ThoughtEvent capacity 64 / retention 48, E6 binding/consumption/per-match
lifecycle enabled, recording-only.

Outcomes feed the Exposure-gate boundary only: a natural staged->consumed
closure would be reported per source as a boundary-update candidate; Exposure
qualification still requires its own preregistered contract. Catalytic
screening stays HOLD under every outcome.
