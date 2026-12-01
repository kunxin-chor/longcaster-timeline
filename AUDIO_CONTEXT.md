# Per-join audio context

Implemented 2026-11-25. Testing was initially deferred at the user's request.
The subsequently authorized late-join GPU comparison passed on patched FL2VA
and native PDD; see [GPU results and review videos](AUDIO_GPU_ACCEPTANCE.md).
Listening and full-speed visual acceptance remain pending, including dialogue.

Motion latent continuation offers **Carry previous audio** and
**Fresh audio for this join** (default for newly prepared REF2VA Motion latent
extensions as of 2026-11-28). Existing explicit saved choices remain intact.
Fresh stays selected on this target's retry/replacement;
explicitly select Carry or Fresh before another generation for an A/B reroll.
Each job freezes its own audio policy and original finalized predecessor.
The previous finalized take remains selected until a replacement is finalized.
The next extension defaults to Fresh. Selecting Carry uses the newly selected
take's audio tail.

Fresh currently requires REF2VA conditioning, Motion latent and 39-frame video
context. This includes the experimental FL2VA base plus REF2VA-patch path.
It supports the Keystone + Capstone setting independently. Drift Control,
Color Stable and refinement must be off; unsupported combinations fail in
the backend and are blocked by the UI. Non-latent continuation methods retain
their existing audio behavior. There is no automatic reset cadence, clip-1
audio anchor or crossfade.

## Sampling and delivery

Carry retains the existing native handover. Fresh retains its protected
12-latent / 39-frame video prefix but initializes **all** sampled audio to zero
with an all-one audio denoise mask. No predecessor audio values enter the
sampling target. The reviewed MMH3 handover implementation rejects zero
audio-handover frames, so Fresh supplies a disposable, identically shaped zero
audio stream to the adapter and releases its full target mask afterward.
The adapter still computes native AV target lengths and copies video normally.
Source archive tensors are unchanged.

PDD handoff checks the full audio mask before both phases and restores only
zero-mask positions. Fresh therefore restores zero audio values at the split;
the generated base-phase audio proceeds into the PDD phase. Keystone remains
substituted until both phases complete, as before. Restoration and mask guards
fail visibly if an incompatible path protects audio.

The full sample is decoded and existing delivery trim is unchanged. Audio and
video both start delivery after the same 39-frame / 1.625-second overlap
(78,000 samples at 48 kHz). No seam ownership or delivered duration changes.
The receipt records effective audio mode, frozen predecessor, protected video
and audio spans, regenerated audio span, original audio shape and delivery
offset. Fresh checks video-prefix preservation plus regenerated-audio shape
and finiteness; it does not claim audio equality with the predecessor.

## Deferred acceptance

Restart ComfyUI to load the backend before using the new control. A frontend
capability check blocks Fresh on a server that has not loaded this change.
Do not interpret the earlier Carry-only GPU results as Fresh verification.
The instance previously used for GPU tests reported 0.42.1 despite the portable
installation's 0.42.0 name; exact-version Fresh verification is still pending.

When testing is authorized:

1. Branch a test project from a saved finalized take immediately before the
   degraded join, or segment 3 for a shorter test. Reuse saved takes; there is
   no need to regenerate the clean prefix.
2. Generate Carry, then explicitly select Fresh and reroll the same target.
   Keep predecessor, seed, prompt, reference assets, model, sampler, duration,
   39-frame overlap and picture anchors identical. Review before finalizing.
3. Compare receipts: same frozen predecessor and anchor policy, protected video
   pass, Fresh audio reported as regenerated, full audio mask, same shape and
   trim. Repeat standard REF2VA, plain 8-step PDD and split handoff separately.
4. Listen for the reported artifact, timbre/voice changes and audible seam;
   watch lip sync, motion and appearance because AV sampling is joint.
5. If Fresh is accepted, finalize it, prepare the next extension and explicitly select
   Carry, and verify that it carries from that accepted Fresh take. Test
   dialogue separately from ambience and footsteps.

Sources used as rationale, with no upstream reset code copied:
[Geiru hold_audio](https://github.com/roycho87/geiru_context_suite#geiru-context-and-geiru-anchoring),
[U46 fresh-audio experiments](https://github.com/matlowai/h3-long-video-research/blob/main/studies/u46_extend.md),
and [reviewed MMH3 continuation adapter](https://github.com/einhorn13/mmh3_media/blob/86b96deb52ed3c753789b5bf846f58e0b0c2feba/mmh3_media/continuation.py).
Those experiments do not establish dialogue continuity for this PDD chain.
