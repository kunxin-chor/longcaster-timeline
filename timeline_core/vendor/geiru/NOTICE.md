LongCaster's `timeline_core/keystone.py` adapts the anchor extraction and
model-call append/crop algorithm from roycho87's Geiru Context Suite,
`clown_keyframe.py` and `nodes.py`, revision `cfeb43b`.

Source: https://github.com/roycho87/geiru_context_suite/tree/cfeb43b

Upstream is licensed under GNU GPL version 3 (included here). Preserve this
notice and license when distributing the adaptation; distribution of a
combined derivative must comply with GPL-3.0, including corresponding source.

Modified for LongCaster on 2026-11-24: strict shape/mask/hook checks, frozen
archive bindings, unchanged hard AV overlap, and restoration after all sampler
phases instead of upstream's per-OUTER_SAMPLE restoration.

Updated 2026-11-27: optional Keystone Attention and Context Noise are based on
revision `d7da1cd8a4e685546fff099c5cf70c5bfbe23fc5`:
https://github.com/roycho87/geiru_context_suite/tree/d7da1cd8a4e685546fff099c5cf70c5bfbe23fc5

`keystone_attention.py` in this directory is the upstream file, modified only
to accept a LongCaster observer callback and invoke it when attention is
actually rebalanced. LongCaster's adapter adds strict compatibility and hook
execution checks. `timeline_core/keystone.py` adapts the linear mask ramp from
`clown_context_noise.py` (strength 1, skip first), restores all twelve original
video context latents after sampling, and rejects fractional masks with the
existing binary-only PDD base handoff. No optional overlap regeneration or
Late Lock is included. The same GPL-3.0 terms apply to these adaptations.

Reverified 2026-11-28 against the specifically requested `cfeb43b` attention
implementation:
https://github.com/roycho87/geiru_context_suite/blob/cfeb43b/keystone_attention.py
It is identical to our vendored algorithm except for the observer additions
described above. The Front marker is attached to the actual continuation
latent, shared by both handoff models, and stripped after final restoration.
LongCaster additionally requires every selected lighting block to execute in
every model call, with independent phase evidence and errors on bypass.
