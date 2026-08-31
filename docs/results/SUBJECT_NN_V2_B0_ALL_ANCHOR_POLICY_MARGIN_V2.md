# Subject NN v2 B0 all-anchor policy-margin V2 result

Fresh355 completed as a valid compact margin diagnostic: 32/32 offset0 evaluable, 0 censor, 0 invalid. There were **0/32 sampled categorical Action divergences** at offset0 or anywhere in the fixed 16-tick window. Two worlds developed treated-owner canonical-intent differences at offsets 12 and 14, but both retained the same sampled Action and target; only continuous `argument_values` differed.

The main result is continuous. At offset0, median max CDF displacement was about `1.63e-5` while median nearest fixed-draw categorical boundary distance was about `5.03e-2`. On a boundary-matched basis, the median fraction of a decision gap actually closed was only `3.73e-5` (0.0037%); the maximum was 16.3%, with no boundary crossing. Across the full bounded window, median per-world maximum closure was about 0.46%; the two closest worlds reached roughly 67.9% and 57.4% without crossing.

A mask-aware descriptive audit separates offset0 into 6/32 worlds with no logit manifestation, 2/32 with changes only on currently masked Actions (therefore no probability/CDF change), and 24/32 with genuine valid-Action distribution shifts that still did not cross the categorical boundary. This makes unmasked max-logit magnitude an unsafe proxy for behavioral gain; CDF/TV/margin are the relevant surfaces.

Interpretation: first persistent sampled-policy learning writes often have real but small immediate action-differential policy gain relative to the current categorical margin. This narrows the next problem to production credit/write magnitude, dynamic locus-to-output gain, activation phase/delay and Action-mask alignment. It does **not** authorize learning-rate or temperature tuning, B2 relaxation, Selection qualification, latent ownership, correlated mutation or catalytic screening.

Frozen identities:

- prereg commit: `2bd7008be1c90a55bd8def8a1558095152af5273`
- target canonical SHA: `6fa5272d477e8edf62c9b85d7ef95b7f2549cf2aff9f8094f14ef2ddf68c280a`
- target file SHA: `7209017dbc473c94b5625afb72fa4bd46d7dead5b1f917fb3716688d1a50280f`
- panel canonical SHA: `a89b66eee43c866e8f2f8c7c5123e25bab599ac98e1172e4ed0acb5080d55f42`
- panel file SHA: `d06f841fbd23eca99e39650068218283c0878a231ed543004b86383dbca53119`
- artifact-manifest canonical SHA: `02e4bca9761d88c42d486a2c5bc650827a344edbc42d50e2fab824de9832d455`
- artifact-manifest file SHA: `932fdd609f3a67e559065eae287fba37522e7ae775f089460fa849b5a6552f94`
