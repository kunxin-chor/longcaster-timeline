# Context Noise comparison against the user's preferred PDD chain

Completed 2026-11-28 on portable ComfyUI reporting **0.42.1**. New project
`91d75c39-a4fa-474e-8f83-f46af90596ec` regenerates segments 2–8 from the same finalized root.
The preferred Context Noise-off project `5d4d066a-c571-4972-a1f1-d9f2de972df0` remains intact.

Both chains use native **8-step PDD-ACC**, Keystone Front + Keystone Attention
and Capstone on every continuation, Fresh audio every join, 39-frame video
context, the same prompts, seeds, references, model configuration and duration.
**Context Noise is the only treatment setting changed.** Handoff, Drift
Control, Color Stable, refinement, Anti-Burn and seam correction remain off.
The seed is `3481251534111988`. Segment 2 uses the same predecessor; later
segments use each chain's newly finalized predecessor, so later states differ
as a consequence of the treatment.

## Context Noise and initial interface fix

Strength **1**, linear fade, skip Keystone latent 0. The temporary sampler
video mask for carried latents 0–11 is:
`[0,1,.9,.8,.7,.6,.5,.4,.3,.2,.1,0]`.
The true carried twelve-latent video prefix and hard mask are restored after
sampling, before checking and saving. The delivered 39-frame overlap and trim
are unchanged. Audio is independently Fresh throughout.

The first attempt failed before saving a take because H3 rounds fractional
model-mask labels upward to 1/256. The validator was corrected to compare that
exact native model label grid while leaving the sampler's ramp untouched.
The fix was checked against the installed MiniMaxH3 mask functions and all
**166 backend tests passed**. After the user restarted ComfyUI, segment 2 was
retried with the original frozen source bindings, seed, ordinal and settings.

## GPU checks

| Segment | Attention calls | Original video restored / AV | Audio | Sampling seconds | Wall ΔE76 Noise Off | Wall ΔE76 Noise On |
|---|---|---|---|---|---|---|
| 2 | 8 / 8 | Pass | Fresh | 76.69 | 1.43 | 1.43 |
| 3 | 8 / 8 | Pass | Fresh | 85.14 | 1.60 | 1.68 |
| 4 | 8 / 8 | Pass | Fresh | 78.24 | 1.71 | 1.76 |
| 5 | 8 / 8 | Pass | Fresh | 76.94 | 1.77 | 1.79 |
| 6 | 8 / 8 | Pass | Fresh | 78.95 | 1.79 | 1.80 |
| 7 | 8 / 8 | Pass | Fresh | 78.10 | 1.79 | 1.78 |
| 8 | 8 / 8 | Pass | Fresh | 77.46 | 1.78 | 1.79 |

All **56 model calls** verified Attention on every selected lighting block.
Capstone source latent 35 was appended at destination 47 during model calls
and cropped out before returning to the sampler. Keystone source latent 0
occupied destination 0 during sampling. All 12 original carried video latents
were restored exactly after Context Noise treatment. Saved continuation
archives retained video `[1,24,47,36,64]` and audio `[1,32,2,263]`; all 263 audio
latents were regenerated, with zero predecessor audio copied/protected.
Each continuation delivers 119 frames after the existing 39-frame trim.
Root plus seven continuations is **957 frames / 39.875 seconds** with audio.

Mean sampling time **78.79 seconds**. Minimum observed
rest between generations **25.05 seconds**
(at least 10 seconds required). Decoded samples and delivered joins were
reviewed before proceeding to each next generation.

## Acceptance and videos

Listening and normal-speed continuous-motion acceptance remain **pending**.
Decoded frame samples retained recognizable face, skin, torso, dark shorts
and gym appearance. A small join pose step remains. The final wall metric is
1.79 with Noise On versus 1.78 with Noise Off, effectively unchanged for this
descriptive measure; this does not establish a motion or audio advantage.
The user-preferred baseline remains Noise Off until the user reviews this run.
The wall ROI `[650,210,700,270]` metric is descriptive CIELab D65 distance of
delivered-frame mean RGB from the root; it is not an identity/full-scene score
and cannot establish an overall winner by itself. The prompt contains gym
ambience/breathing, not dialogue.

Context Noise **On**:
`E:\ComfyUI_windows_portable_42\ComfyUI\output\Audio_Reset_Comparison_Videos\pdd_keystone_attention_capstone_noise_fresh_every.mp4`

Preferred Context Noise **Off**:
`E:\ComfyUI_windows_portable_42\ComfyUI\output\Audio_Reset_Comparison_Videos\pdd_keystone_attention_capstone_fresh_every.mp4`

New video SHA-256: `fe8592f77929e5c83091d4f40ebb12134fe77d8016e93a91b403820b813dc5f1`.
The adjacent JSON file contains all snapshots and receipts, including both
sampler ramp and quantized model-mask labels, hook counts and restoration span.
