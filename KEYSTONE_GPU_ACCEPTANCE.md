# Keystone + Capstone GPU acceptance

Status, 2026-11-25: standard and native 8-step PDD comparisons completed through
segment 8. Split-handoff control/anchor smoke tests passed. The additional
FL2VA plus REF2VA-patch comparison requested by the user also completed through
segment 8. The ComfyUI queue is idle. Full-speed/audio acceptance remains pending.
Automated checks and learned-model results are reported separately.
No visual winner has been established.

## Automated checks

157 backend tests passed with the portable ComfyUI Python. The frontend build
passed; all 73 frontend cases passed across the full run and targeted reruns.
These include frozen retry bindings, every-third cadence, call-local Capstone
removal, original-head restoration, plain PDD hooks and split-handoff lifetime.
Browser fixtures and mocked models do not establish visual quality.

## Controlled GPU setup

Installed portable environment retained, RTX 4090. Although the installation
was supplied as 0.42.0, the live `/system_stats` endpoint reports **0.42.1**.
GPU results therefore establish execution on that running instance, not a
separately installed pristine 0.42.0 release. The authorized
pull-up project was used only as a read-only source. Each arm is a new project.
Every arm shares finalized root take `effe67fe-6e23-44ce-97d5-5202c2082c9d`,
archive SHA-256
`24f1266aa99c5915be62faa7fc13e1e15476821b5408f973763d189d9e5a2582`.
The root was originally generated with FastH3 Omni; subsequent continuations
are fresh renders with the specified test configuration. This common root is
a limitation when interpreting results as a wholly standard-REF2VA sequence.

All continuation arms use the same authored pull-up prompts and sound prompt,
seed `3481251534111988`, person and gym reference assets, 1024x576 resolution,
5 requested seconds, 39-frame Motion latent context and existing audio carry.
Drift Control, Color Stable, refinement, Anti-Burn and seam correction are off.
Root reference SHA-256 values:

* Person: `56db478502852265b1e6c9436821c6914f58b85c79493e999a05216b33e84ce0`
* Gym: `4b70895e195ff2107e0e1737ac32c51eab833ec4a7f1a29b8e11a3b17be37eac`

Standard graph: pruned INT8 convrot REF2VA model, INT8 convrot Qwen3VL text
encoder, FP16 video VAE, FP32 audio VAE, Euler/simple 20 steps, sigma shifts
video 12/audio 3, Comfy Kitchen attention. PDD uses the same base assets with
`MiniMax-H3-Ref2VA-Acc-8Step.safetensors`, native 8-step schedule, LoRA and head
strength 1, and handoff off. Split handoff is a separate configuration.

Each decoded segment and its actual delivery join are inspected before
finalization and before the next render. At least 10 seconds idle is enforced
between completed jobs; GPU temperature and thermal-throttling flags are
sampled. Hardware settings are unchanged. Sampled-frame review cannot replace
normal-speed playback and listening to audio joins; that acceptance is pending.

## Test projects

All are under `E:\ComfyUI_windows_portable_42\ComfyUI\output\LongCasterTimeline`.

| Arm | Project ID |
| --- | --- |
| Standard control | `372933ab-2440-4eef-82c5-883319f1c594` |
| Standard every continuation | `457a24e5-ec57-470b-bd97-60d68a2f10da` |
| Plain PDD control | `b135ddfe-e6bd-4c6d-ab4f-2e0eb6dcef7f` |
| Plain PDD every continuation | `0bb52458-ffde-40c4-85a5-24fccc448e53` |
| Handoff control | `ea88f52b-dce0-4ea7-be54-f6b98bed763d` |
| Handoff every continuation | `b2787d44-09de-425c-99bb-e8323f4a3254` |
| FL2VA + REF patch control | `8160deaa-951b-4e41-90f5-97eabe629e43` |
| FL2VA + REF patch every continuation | `75518d71-1cd6-4aac-aac7-7590bb230a86` |

## Results

Standard comparison completed through segment 8 in both arms: 14 fresh GPU
continuations, each reviewed as decoded samples and adjacent delivery-join
frames before finalization. Face/hair, skin tone, torso, shorts and static gym
remain consistent in both arms. A small pose dip occurs at joins in both. No
additional anchor-specific pose rewind was apparent in this sampled review,
so an every-third GPU arm has not been triggered. Periodic pull-up motion may
hide pose bias; normal-speed playback and audio review remain pending.

The fixed gym-wall patch `[650,210,700,270]` has root-relative CIELab deltaE76
2.18 in control segment 8 and 1.58 with anchors. Earlier segments have similarly
small differences, sometimes favoring control. This descriptive patch statistic
is not an identity metric or evidence of a reliable visual improvement.
Neither arm showed enough drift to establish a decisive winner. The every-
continuation setting remains the candidate for the separate PDD comparison.

| Scene segment | Plain carry wall deltaE76 | Anchors wall deltaE76 |
| --- | ---: | ---: |
| 1 (common root) | 0 | 0 |
| 2 | 1.43 | 1.57 |
| 3 | 1.55 | 1.74 |
| 4 | 1.59 | 1.78 |
| 5 | 1.64 | 1.73 |
| 6 | 1.76 | 1.71 |
| 7 | 2.00 | 1.67 |
| 8 | 2.18 | 1.58 |

This indicates a slight wall-color shift, with the later trend favoring anchors.
No obvious accumulated identity drift was detected in sampled frames; this is
a visual observation, not a face-embedding measurement. A single fixed-color
patch and one seed cannot establish general efficacy. Initial change from the
Omni-generated root also includes the shared switch to standard REF2VA.

Both assembled scenes contain 957 frames / 39.875 seconds. Open each test
project's scene preview for full playback. Sampled GPU core readings reached
76 degrees C; queried hardware/software thermal-throttling flags were inactive.
Idle readings returned to approximately 39-44 degrees C. Sampling is intermittent,
so these values do not establish an unobserved peak temperature.
Across all 44 takes, the shortest recorded idle interval, measured from
completion observation to the next submission, was 16.15 seconds, exceeding
the requested 10 seconds.

All seven anchored standard takes report 20 model calls, source latent indices
0 and 35 (Capstone source frame 119), temporary Capstone destination 47,
successful head restoration/removal and protected AV context pass. Actual
archives have video shape `[1,24,47,36,64]` and audio `[1,32,2,263]`, with 158
decoded original frames, 39 trimmed context frames and 119 delivered frames.
The root remains 124 frames. These match the untreated continuation contract.
Restoration verifies exact equality for the temporarily replaced first video
latent. The complete protected AV prefix passes LongCaster's existing FP32
tolerance; native sampler/audio scaling can introduce sub-micro-unit round-trip
differences in the remaining prefix. Receipts retain both exact-equality and
tolerance results, rather than treating a tolerance pass as bitwise equality.

Receipts in each take retain actual source IDs, archive hashes, configuration,
model calls and context comparisons. Session-local review sheets, metrics and
notes are under `.test-tmp/`; the projects retain the rendered media and take
receipts. See [experiment instructions](KEYSTONE_CAPSTONE.md) for in-app review.

## Native PDD and handoff results

Both native 8-step PDD arms completed segment 8, with seven new continuations
per arm. All seven anchored takes recorded eight calls through recognized PDD
hooks, restoration/removal, protected AV pass and the same saved shapes and
119-frame delivery as control. Sampled-frame and join review found consistent
face/hair, skin, torso, shorts and gym in both arms. Both retain a small join
pose dip; no added obvious anchor-induced rewind was detected.

| Segment | PDD control wall deltaE76 | PDD anchors wall deltaE76 |
| --- | ---: | ---: |
| 1 | 0 | 0 |
| 2 | 1.54 | 1.58 |
| 3 | 1.94 | 1.90 |
| 4 | 2.29 | 2.13 |
| 5 | 2.65 | 2.40 |
| 6 | 3.06 | 2.58 |
| 7 | 3.43 | 2.75 |
| 8 | 3.87 | 2.90 |

The fixed wall patch accumulates less color shift with anchors in this run.
The difference is modest, one seed and one patch; no robust identity or motion
quality advantage is established. Full-speed and audio acceptance is pending.

Separate base-to-PDD smoke tests generated segment 2 in each handoff arm.
The anchored receipt records `base: 8`, `pdd: 2`, recognized standard/PDD paths,
final head restoration, Capstone removal and protected AV pass. Actual archive
shapes and delivered duration match plain continuation. Decoded samples and
joins resemble control. This verifies execution across the split, not long-chain
handoff quality; the remaining planned handoff segments are unrendered.

The additional FL2VA test uses `minimax_h3_fl2va_pruned_int8_convrot.safetensors`
with `minimax_h3_ref_patch.safetensors` at strength 1.0 through
`MiniMaxH3RefPatchLoader`, standard 20-step Euler/simple scheduling. It uses
REF2VA conditioning with the experimental patch, not Hybrid Windows.
HyperFlow, Omni and SMD are excluded from all newly generated test paths.

## FL2VA plus REF2VA patch results

Both arms completed segment 8, each containing the common root and seven new
continuations. All seven anchored takes recorded 20 calls, final restoration,
Capstone removal and protected AV pass. Actual saved shapes and 119-frame
delivery match control. Both assembled scenes contain 957 frames / 39.875 s.

| Segment | Patch control wall deltaE76 | Patch anchors wall deltaE76 |
| --- | ---: | ---: |
| 1 | 0 | 0 |
| 2 | 0.89 | 0.86 |
| 3 | 1.25 | 1.10 |
| 4 | 1.96 | 1.59 |
| 5 | 2.91 | 2.00 |
| 6 | 3.86 | 2.48 |
| 7 | 4.79 | 2.80 |
| 8 | 5.84 | 3.16 |

The anchors reduced cumulative change in this fixed gym-wall patch more clearly
than in the native REF2VA comparison. Sampled face/hair, skin, torso and clothing
remain recognizable and consistent in both arms. Both retain a small pose dip
at delivery joins; no additional obvious anchor-induced rewind was seen in
sampled joins. Every-third GPU comparison was therefore not triggered.
This remains one seed, one periodic motion and sampled-frame review. It does
not establish a general identity benefit or final motion/audio acceptance.

In total, 44 new GPU takes were generated: 14 native standard REF2VA, 14 native
PDD, two split-handoff smoke takes and 14 patched-FL2VA takes. Each was reviewed
as decoded samples and actual join frames before finalization. All passed the
protected AV check and expected saved geometry/delivery. No installation or
hardware settings were changed. The common root's existing Omni provenance is
retained, but no new Omni, HyperFlow or SMD generation was performed.
