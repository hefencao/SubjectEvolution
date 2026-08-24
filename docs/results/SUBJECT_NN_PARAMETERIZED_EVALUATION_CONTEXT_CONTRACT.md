# SUBJECT-NN parameterized evaluation-context contract

## Result

The frozen target is
`e1ddc72511fa8422a9ab522801c5e9f36b84de9dbc5b4b0b2c38b95a6a15bbc7`.

The study-local runner and focused test both pass (`3 passed`). A supplied
bounded `SHARE` proposal reaches the existing ordinary resolver, commits a
non-zero physical energy delta, and preserves:

- target entity `1002`;
- argument coordinate `0` and value `1.0`;
- objective event delta `+1.0`;
- exact E4 match on row `0`, target `1002`, coordinate `0`, with match reason
  `matched` and score `+1.0`.

The fail-closed controls also pass: stale, dead and remapped targets resolve to
`INVALID_TARGET`; duplicate E4 candidates return
`ambiguous_binding_matches`; row drift returns `no_matching_emission`; and
legacy policy-only SHARE is equivalent to the padded no-argument form.

## Interpretation boundary

This is a supplied-fixture owner/transport contract validation. It establishes
that the existing narrow `SHARE` world owner can carry a target+argument
context when that context is already provided. It does not establish that the
natural network produces the joint context, does not test E6 learning or
lifetime selection, and does not authorize catalytic screening.

The runner records no observer feedback, performs no candidate selection or
ranking, and injects no Goal, value, reward, correct target, semantic stop or
second memory.
