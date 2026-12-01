# Capstone On vs Off with PDD + Keystone Attention + Fresh audio

User review (2026-11-28): Capstone On + Keystone Front + Attention + Fresh audio
every continuation is the user's **best result so far**. This is the preferred
baseline for the subsequently requested Context Noise comparison; see
`CONTINUATION_PREFERENCES.md`.

Completed 2026-11-28 on the existing portable ComfyUI, API version **0.42.1**.
The requested Capstone-on run regenerated segments **2–8** from the shared
finalized root. Project `5d4d066a-c571-4972-a1f1-d9f2de972df0`; previous Capstone-off project
`f6be1ff9-0042-4a4a-ae08-d2db63bdd6c6` is preserved.

Both chains use native **8-step PDD-ACC**, Keystone Front and Attention on every
continuation, Fresh audio every join, and 39-frame carried video context.
Context Noise, base-model handoff, Drift Control, Color Stable, refinement,
Anti-Burn and seam correction are off. Prompts, seeds, reference assets,
configuration, audio mode and duration match per scene segment. **Capstone is
the only treatment setting changed.** Segment 2 has the same predecessor in
both runs; later segments follow their own newly accepted predecessor, so this
is a cumulative chain comparison rather than same-predecessor rerolls at every
join. The seed remains `3481251534111988`.

## Runtime evidence

| Segment | Attention calls verified | Capstone removed | Protected AV | Sampling seconds | Wall ΔE76 Off | Wall ΔE76 On |
|---|---|---|---|---|---|---|
| 2 | 8 / 8 | Yes | Pass | 79.75 | 1.16 | 1.43 |
| 3 | 8 / 8 | Yes | Pass | 79.69 | 1.33 | 1.60 |
| 4 | 8 / 8 | Yes | Pass | 79.06 | 1.42 | 1.71 |
| 5 | 8 / 8 | Yes | Pass | 83.39 | 1.52 | 1.77 |
| 6 | 8 / 8 | Yes | Pass | 80.30 | 1.70 | 1.79 |
| 7 | 8 / 8 | Yes | Pass | 80.47 | 1.91 | 1.79 |
| 8 | 8 / 8 | Yes | Pass | 81.93 | 2.10 | 1.78 |

All **56 PDD model calls** verified Attention on all 13 selected lighting
blocks. Capstone ran in every model call of every continuation: root source
latent **35** (source frame **119**) was appended at destination **47**, then
cropped before returning to the sampler. It never entered saved sampler state.
Keystone source latent **0** temporarily occupied destination **0**; the true
carried head was restored exactly before preservation checking and saving.
Anchor root: `effe67fe-6e23-44ce-97d5-5202c2082c9d`, SHA-256
`24f1266aa99c5915be62faa7fc13e1e15476821b5408f973763d189d9e5a2582`.

All saved continuation archives retain video `[1,24,47,36,64]`, audio
`[1,32,2,263]`, 119 delivered frames and the original overlap trim. Fresh audio
protects/copies zero predecessor audio latents and regenerates all 263 target
audio latents. Joined length is **957 frames / 39.875 seconds** with audio.
Mean sampling time **80.66 s**; minimum observed idle
between generations **22.35 s**, exceeding
the required 10 seconds.

## Review limits

Decoded contact samples and the actual delivered join were reviewed before
each finalization. Face, skin, torso, dark shorts and gym appearance remain
recognizable and consistent in those samples; a small join pose step remains.
Listening and normal-speed continuous-motion acceptance are **pending**.
The wall ROI `[650,210,700,270]` metric is descriptive CIELab D65 distance of
delivered-frame mean RGB from the root, not an identity or full-scene score.
No overall winner is established by that metric alone. This render does not
validate dialogue; the prompt uses gym ambience/breathing.

## Review videos

Capstone **On**:
`E:\ComfyUI_windows_portable_42\ComfyUI\output\Audio_Reset_Comparison_Videos\pdd_keystone_attention_capstone_fresh_every.mp4`

Capstone **Off**:
`E:\ComfyUI_windows_portable_42\ComfyUI\output\Audio_Reset_Comparison_Videos\pdd_keystone_attention_fresh_every.mp4`

On SHA-256: `18ddfa5a21fd6832c1c284db1d6a9ce6c6c7e085505ee76c37a7988d3dbe0ccc`.
Adjacent JSON files retain every snapshot, source binding and receipt.
