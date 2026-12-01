# User-reviewed continuation preference

2026-11-28: the user reports the best results so far from the PDD chain with
**Keystone Front + Keystone Attention + Capstone**, and **Fresh audio on every
continuation**. Capstone and Attention run on every continuation/model call.

The reviewed run uses native 8-step PDD-ACC, 39-frame video context, Context
Noise off, base-model handoff off, and all competing drift/refinement/Anti-Burn/
seam treatments off. Project: `5d4d066a-c571-4972-a1f1-d9f2de972df0`.
Video: `pdd_keystone_attention_capstone_fresh_every.mp4` in the comparison folder.

The user compared Context Noise On and still prefers this baseline. On
2026-11-28 they requested it as the default for newly prepared REF2VA Motion
latent continuations: Front every join, Attention on, Capstone on, Fresh audio,
and Context Noise off. Model selection and sampler schedules are unchanged.
Existing explicit scene/draft choices and frozen retry bindings are preserved.
Independent starts do not apply anchors or Fresh continuation audio.

The Context Noise comparison completed through segment 8; see
`CONTEXT_NOISE_GPU.md`. Runtime checks passed, but the user prefers Noise Off.
