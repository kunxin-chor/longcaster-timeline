# PDD-ACC + Keystone Attention + Fresh audio GPU run

Follow-up: the [matched Capstone-on chain](KEYSTONE_CAPSTONE_ATTENTION_GPU.md)
also completed through segment 8, preserving this Capstone-off chain for review.

Completed 2026-11-28 on the existing portable ComfyUI instance, which reports
**0.42.1** (installation directory named `ComfyUI_windows_portable_42`).
This is GPU execution evidence, separate from the 165 backend / 14 UI tests
reported in KEYSTONE_ATTENTION.md.

Project: `f6be1ff9-0042-4a4a-ae08-d2db63bdd6c6` — PDD 8-step - Keystone Attention + Fresh
audio every join - segments 2-8. The original finalized segment 1 was reused;
all seven continuations were newly generated and reviewed before finalizing.
Existing comparison projects and the authorized original were preserved.

## Fixed configuration

* Native REF2VA PDD-ACC, **8 steps**, plain Euler, trained PDD sigma output;
  base-model handoff **off**. REF2VA pruned INT8 model, PDD Ref2VA Acc 8-step
  adapter, Kitchen attention; video/audio sigma shifts 12/3.
* **Keystone Front and Keystone Attention every continuation**; balance 20,
  context-slice redistribution, lighting blocks 31-33, 36-44 and 47.
* **Fresh audio every continuation**, including the sampled overlap. No old
  audio latent was copied, protected, or restored.
* Capstone, Context Noise, Drift Control, Color Stable, refinement, Anti-Burn
  and seam correction **off**. 39-frame carried video context, 1024×576.
* Same scene root, reference assets, authored prompt templates and seeds as
  the accepted Fresh-every test. Continuation seed `3481251534111988`.
* Anchor root `effe67fe-6e23-44ce-97d5-5202c2082c9d`, archive SHA-256
  `24f1266aa99c5915be62faa7fc13e1e15476821b5408f973763d189d9e5a2582`.
  Motion comes from each newly finalized predecessor; source bindings are frozen.

## Actual runtime checks

| Segment | Verified Attention calls | Protected video / AV | Audio | Sampling seconds | Wall ΔE76 vs root |
|---|---|---|---|---|---|
| 2 | 8 / 8 | Pass | Fresh | 78.87 | 1.16 |
| 3 | 8 / 8 | Pass | Fresh | 76.69 | 1.33 |
| 4 | 8 / 8 | Pass | Fresh | 77.54 | 1.42 |
| 5 | 8 / 8 | Pass | Fresh | 77.02 | 1.52 |
| 6 | 8 / 8 | Pass | Fresh | 76.56 | 1.70 |
| 7 | 8 / 8 | Pass | Fresh | 76.73 | 1.91 |
| 8 | 8 / 8 | Pass | Fresh | 76.29 | 2.10 |

All **56 PDD model calls** verified every selected lighting block. Each take
records 32 balanced head-group calls per lighting block (8 steps × 4 groups),
416 total balanced calls; those are subdivisions of the eight model calls.
The true carried first latent was restored exactly after sampling and before
the original-prefix check/save. The protected video check passed on all takes.
Capstone remained disabled and introduced no temporary output slot.

Every continuation archive retained video `[1,24,47,36,64]` and audio
`[1,32,2,263]`. The first 12 video latents were protected; zero audio latents
were protected and all 263 audio latents were regenerated. The existing
delivery trim remained frames 39–157, giving **119 new frames per join**.
Audio delivery used the matching trim. Root + seven continuations is
**957 frames / 39.875 seconds** with audio.

Mean sampling time: **77.10 s**; range
**76.29–78.87 s**. Minimum recorded rest after completion
observation before the next submission: **20.54 s**
(required at least 10 s). Rest also included decoded review time.

## Review and limits

Decoded contact frames and each actual delivered join were inspected before
proceeding. The subject's recognizable face, skin, torso, dark shorts and gym
appearance remain consistent in those samples. A small join pose step remains;
sampled frame review does not establish normal-speed motion acceptance.
Listening, audible seams and continuous motion acceptance remain **pending**.
The prompt is ambience/breathing, not dialogue; this does not validate dialogue.

The fixed wall metric is descriptive CIELab D65 distance from delivered-frame
mean RGB in ROI `[650,210,700,270]`; it is not an identity or full-scene score.
The earlier accepted Fresh-every chain ended at wall ΔE76 2.87; this run ends
at 2.10. This is **not an isolated Attention A/B**:
the earlier chain had Capstone on, while this one has Capstone off. Do not
attribute that difference solely to Attention. The prepared Attention-Off
single-join PDD project has not been rendered in this request. Standard REF2VA
and base-to-PDD Attention GPU comparisons also remain pending.

## Joined video and receipts

`E:\ComfyUI_windows_portable_42\ComfyUI\output\Audio_Reset_Comparison_Videos\pdd_keystone_attention_fresh_every.mp4`

SHA-256: `0885b6c4743c530ee096691add880e8d364f87d42d476f8f46314d5dc579c6eb`.
The adjacent `pdd_keystone_attention_fresh_every.json` contains every take's
snapshot and execution receipt. Compare with the earlier
`audio_pdd_fresh_every.mp4` in the same directory, keeping the Capstone
difference above in mind.
