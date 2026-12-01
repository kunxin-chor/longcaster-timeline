# Experimental Keystone continuation

The [Keystone Front + Attention path verification](KEYSTONE_ATTENTION.md)
follow-up documents standard, plain PDD and base-to-PDD wiring, per-model-call
hook verification, and the separately pending GPU A/B comparisons.
The [PDD Attention + Capstone GPU chain comparison](KEYSTONE_CAPSTONE_ATTENTION_GPU.md)
records subsequent Capstone Off/On chains through segment 8 with Fresh audio
every continuation.

## Updated controls (2026-11-27)

**Keystone** is the main continuation selector: Off, Every
continuation, or Every third scene segment. Selecting it turns off Drift
Control/Color Stable and disables their selector until Keystone is off.
When Keystone is selected, optional checkboxes enable:

* **Capstone**: append/crop the original scene's back anchor per model call.
* **Keystone Attention**: upstream balance 20, context-slice redistribution,
  lighting blocks 31–33, 36–44 and 47. Actual calls are recorded by phase and
  block; a phase missing any selected block fails before saving.
* **Context Noise**: upstream strength 1, linear video-mask fade across carried
  latents 1–11, leaving Keystone latent 0 clean. Mask values are
  `[0, 1, .9, .8, .7, .6, .5, .4, .3, .2, .1, 0]`. All twelve original video
  context latents and the hard prefix mask are restored after sampling.

New UI selections start with additions unchecked. Existing combined-anchor
projects and frozen takes without an options record retain Capstone enabled;
Attention and Context Noise remain off. Options inherit into subsequent scene
continuations and are frozen together with cadence/source bindings on retries
and replacements. Cadence applies to the entire selected combination.
Independent starts never apply these treatments. Audio policy stays separate.

Context Noise is supported with standard REF2VA and plain PDD interfaces but
**rejected with PDD base-model handoff**, whose existing boundary contract
requires binary masks. Attention/Noise GPU quality acceptance is pending;
the prior combined-anchor GPU results do not validate these additions.
The installed H3 forward exposes diffusion wrappers, per-block attention
patches and `minimax_h3_layout`, as required by the upstream attention adapter.
No ComfyUI installation files were changed.

The first native Context Noise GPU attempt exposed H3's model-mask label
quantization: `MiniMaxH3._token_grid_masks` rounds labels upward to 1/256.
LongCaster now validates that exact quantized model mask while retaining the
original linear sampler ramp. Zero-mask Keystone/join protection remains exact.
The failed attempt saved no take; retry retains the same frozen bindings.
The subsequent [Context Noise GPU chain](CONTEXT_NOISE_GPU.md) completed
segments 2–8 with plain PDD, all anchors and Fresh audio after restart. Runtime
checks passed; comparative listening and motion acceptance remain pending.

Automated checks cover standalone Keystone shape/restoration, optional
Capstone, Context Noise ramp/restoration with Fresh audio, option inheritance
and frozen retry, and the actual upstream attention hooks against a tiny CPU
softmax oracle. Browser checks cover option visibility/defaults, persistence,
Drift mutual exclusion and the handoff error. New GPU renders were not run.
Validation: full backend suite **163 passed**, full frontend suite **75 passed**,
and TypeScript/production build passed. Backend tests used the authorized
portable Python, with PyTorch's distributed comparison dependencies preloaded
before Comfy module mocks; no installation dependencies were changed.
GPL-3.0 provenance is recorded in `timeline_core/vendor/geiru/NOTICE.md`.

The sections below describe the original combined-anchor experiment and its
historical configuration. The updated controls above supersede its UI labels
and exclusion of Attention/Context Noise.

The later, independent [per-join Audio context control](AUDIO_CONTEXT.md) adds
Fresh audio alongside these picture anchors. Fresh is now the default for new
REF2VA Motion latent extensions; the original anchor GPU comparisons below used
Carry throughout. See CONTINUATION_PREFERENCES.md for the user-reviewed baseline.

Implemented against clean LongCaster `954c5acee858b1465b1ec91b6fd4f00228abb054`.
The current new-extension default is **Every continuation**, with Capstone and
Keystone Attention enabled and Context Noise disabled. Explicit saved choices
and frozen jobs retain their policies. This experiment
only covers regular REF2VA **Motion latent** continuation with **39 frames** of
hard video/audio context. Hybrid Windows and Window Director are excluded.

## Operation and source bindings

In Continuation, choose **Keystone + Capstone → Every continuation**. Both
anchors run together on segments 2 onward. **Every third scene segment** runs
both on segments 3, 6, 9, etc.; the independently generated root is segment 1.
The policy carries into subsequent Extend scene targets in this scene. Choose
Off before the first generation of a new target to stop the experiment.

The source is the selected finalized take in the scene's first segment. Motion
and audio still come from the selected finalized predecessor. The job snapshot
freezes the two take IDs, archive paths, SHA-256 hashes and resource IDs, the
policy, its effective application decision and the scene segment number. Retries
and replacements retain the segment's original bindings and policy, including
cadence skips. Changing the policy requires a new continuation target.

Upstream extraction and placement, in zero-based video latent indices:

* Keystone: source `0` temporarily replaces destination `0`, under its existing
  zero mask. The original carried head is retained separately.
* Capstone: source `5 * ((source_video_T - 1) // 5)`, the first latent of the
  source's last 17-frame block. For a 37-latent / 124-frame root this is latent
  **35**, starting at frame **119**. For 57 latents it is **55**, frame **187**.
* Each model call gets one extra locked video latent at destination `video_T`.
  In a native `17k+5` window this appended slot represents four frames. Updated
  `latent_shapes` and video `denoise_mask` accompany it; audio, its mask and
  reference conditioning are passed through unchanged. The added video output
  is cropped before returning to the sampler. Capstone never enters sampler
  state or the archive.
* The original head is restored after the complete sampling operation. With
  base-to-PDD handoff it remains substituted through both phases. LongCaster's
  existing binary-mask boundary restoration uses the substituted clean reference
  between phases; no per-phase OUTER_SAMPLE restoration is installed.

The existing plan, delivered duration, trim, source-tail ownership and audio
carry are unchanged. There is no optional 17-frame overlap regeneration,
Keystone Attention, Late Lock, Context Noise or audio reset. The protected AV
comparison uses the **original untreated predecessor head**, captured before
substitution. A failed comparison refuses to save an anchored take.

Drift Control, Color Stable, refinement, Anti-Burn and seam frame correction
must be off, including on cadence-skip continuations. The UI blocks incompatible
choices and displays a generation-blocking message if settings conflict; the
backend independently rejects combinations. Directly authored Anti-Burn LoRA
entries are also rejected. Existing model-function wrappers, unrecognized
sampling/model wrappers (including caching packs), fused PDD heads and windowed
calls are unsupported and fail explicitly. Missing model hooks, changed source
archives and altered AV geometry fail rather than silently rendering untreated.

The take's **Frozen settings → Execution receipt & sigmas → keystone** reports
actual phase call counts, `anchors_ran`, both source bindings, exact extraction
and placement indices, original AV shapes, `restored`, `capstone_removed`, and
`protected_av_context_passed`. Cadence skips record `reason: cadence_skip` and
have no anchor calls. Independent starts never apply anchors.

## Interface verification and limitations

The published [ComfyUI v0.42.0 sampler](https://github.com/Comfy-Org/ComfyUI/blob/v0.42.0/comfy/samplers.py),
[model interface](https://github.com/Comfy-Org/ComfyUI/blob/v0.42.0/comfy/model_base.py),
[H3 model](https://github.com/Comfy-Org/ComfyUI/blob/v0.42.0/comfy/ldm/minimax/model.py),
[custom sampler](https://github.com/Comfy-Org/ComfyUI/blob/v0.42.0/comfy_extras/nodes_custom_sampler.py)
and [AV packing utilities](https://github.com/Comfy-Org/ComfyUI/blob/v0.42.0/comfy/utils.py)
were inspected, followed by read-only inspection of those same five installed
files under `E:\ComfyUI_windows_portable_42\ComfyUI`. No ComfyUI files were modified.

The sampler calls `model_function_wrapper` with packed input, timestep and
conditions. BaseModel unpacks using call-local `latent_shapes`, repacks the model
output and calculates the denoised result against the same extended input. H3
rebuilds PackedLayout when its signature changes, so the appended slot does not
reuse the original sequence layout. Its per-video mask labels the extra slot
as locked. Audio still has its original shape and schedule.

Installed file SHA-256 values, in that order:

```
samplers.py             2850b400e0c07ddb73429f35e5da3de01952e7ee58f4c050124ea948cbda53ae
model_base.py           f46cca12a82b574dca793d6e62e35e5508e429c7af5c5dd53de13d2106f4c847
ldm/minimax/model.py    a1b9c179832ed69e84f603521fc89cd62c7f4486fda19d23ff356f212d01429c
nodes_custom_sampler.py 913d776b5e696c70b77b8184f2af504533fbff2fad62a05cef4ecba87975f0bf
utils.py                f5c3add7b7526877b3d828e690c28404cf03c13437af132d547f3d70fdb12e2b
```

[PDD-ACC](https://github.com/Jalen-Brunson/ComfyUI-MiniMax-H3-PDD-Acc)
was checked separately: `nodes.py` blob `72335e5b89beddb98850c11053a28331bbf61be5`
wraps DIFFUSION_MODEL and forwards the supplied streams/masks; `pdd_acc_core.py`
blob `aeb102a9a1aa8e0318dc258b122b56418237538d` substitutes output heads inside
the final layer. These compose inside the model call append/crop. Recognized
runtime PDD wrappers are retained. Incomplete PDD hooks fail explicitly. The
installed PDD pack itself was not read; execution verifies its recognized hooks.
The existing warmup adapter still enforces Euler, the complete trained 8-step
schedule and recoverable base ancestry; fused checkpoint base recovery remains
unsupported. Plain PDD and split handoff have separate automated coverage.

Source/interface verification and regression coverage are separate from
learned-model GPU generation and visual quality. CUDA is available through the
portable Python (PyTorch `2.14.0+cu130`). After initial implementation the user
authorized pull-up project `11cfc94c-0b29-4cf8-9238-c348fdcee6cb` as a read-only
base for new test projects. Its independent root was generated with FastH3 Omni;
its later treated takes supply only prompt/seed templates. They are not reused
as untreated control footage. Fresh standard REF2VA control/treatment projects
share the finalized root archive
`24f1266aa99c5915be62faa7fc13e1e15476821b5408f973763d189d9e5a2582`.
The standard control and every-continuation GPU arms completed segment 8 with
at least 10 seconds idle between segments and decoded-frame review before each
finalization. Protected AV checks and anchor execution passed. No winning
treatment has been established by sampled-frame review. Plain PDD also completed
segment 8 in both arms, and split handoff passed separate control/anchor smoke
tests with 8 base and 2 PDD calls. The user-requested FL2VA plus REF2VA patch
comparison completed segment 8 in both arms and showed less fixed-wall color
shift with anchors. The live instance reports 0.42.1, despite the supplied
0.42.0 installation name. Full-speed/audio acceptance remains pending;
see [GPU acceptance results](KEYSTONE_GPU_ACCEPTANCE.md).

Automated checks: 157 backend tests passed; the frontend build passed. All 73
frontend cases passed across the full run and targeted reruns, including two corrected
pre-existing button-label assertions (a completed first take offers Generate
replacement). Browser fixtures simulate generation and do not establish GPU
or visual acceptance.

## In-app acceptance procedure

1. Load this updated custom node checkout and restart ComfyUI without replacing
   the installation. Open LongCaster from ComfyUI. Use a project you authorize
   for testing. Select the standard REF2VA workflow/configuration first, with
   PDD and base handoff off. Keep prompts, reference assets, resolution, LoRAs,
   seed per segment, requested duration, sigma shifts and sampler constant.
2. Finalize one independent pull-up root and one untreated continuation to
   provide the comparison template. Use Motion latent, context 39, all drift
   treatments/refinement/Anti-Burn/seam correction off. Review both decoded
   takes before finalizing. The same finalized root archive will be copied to
   every arm; it must not be generated separately for each treatment.
3. Open **Drift comparison**. Uncheck Drift Control, Color Stable and H3 Refine;
   select **Keystone + Capstone - every continuation (manual review)**. Set
   **Continuations per treatment = 7** to reach scene segment 8. Leave **Reuse
   existing control** unchecked to create a new matching untreated arm. Choose
   the baseline's standard configuration, **Check baseline and configuration**,
   then **Prepare projects for manual review**. This creates projects without
   queueing or finalizing any generation. The baseline is untouched. Planned
   prompts beyond saved examples repeat the last saved prompt and seed; the
   checked plan states the repeat count.
4. Open the prepared control project. Generate segment 2, watch the target
   preview and scene join, then finalize only after review. Repeat manually
   through segment 8. Repeat the same sequence in `keystone_every`; its planned
   drafts already select the anchor policy. Do not change references or model
   switches between arms. Keep the original audio carry in both.
5. For each segment record the root/predecessor hashes, seed, frozen policy and
   actual hook evidence from its receipt. Check identity, face detail, skin
   tone, torso and clothing, and a fixed patch of gym-wall color at comparable
   moments. Watch joins at normal speed and frame-step them. Record pull-up
   phase continuity, pose rewind, pauses and sudden motion changes. Listen to
   audio joins, keeping audio policy fixed. Technical context preservation
   does not establish good perceived motion or color.
6. If every-continuation anchors cause pose rewind or interrupt motion, return
   to the **untreated baseline**, prepare a separate `keystone_third` arm with
   the every-third choice, then review/finalize through segment 8. Expect calls
   only on segments 3 and 6, with skips on 2, 4, 5, 7 and 8. Compare against the
   same control/root, rather than changing a frozen take's policy.
7. After choosing the standard REF2VA treatment by visual review, select the
   PDD-ACC configuration and repeat control versus that treatment with
   **Current generation switches** and **Reuse existing control off**. Both new
   arms must share the original finalized root and identical prompt/seed
   templates. First run plain PDD with handoff off. Separately repeat using the
   supported base-model handoff; set it identically in the two prepared arms'
   generation settings before each generation. Check both `base` and `pdd`
   anchor phase counts and final restoration. Do not infer PDD success from
   the standard run or from automated hook tests.
8. Save each take receipt and visual notes. Accept only when source bindings,
   delivered frame count, shapes and original protected AV check pass and the
   decoded sequence preserves appearance without unacceptable motion reset.
   No visual winning treatment has been established by this implementation.

## Provenance

Adapted from [Geiru `clown_keyframe.py`](https://github.com/roycho87/geiru_context_suite/blob/cfeb43b/clown_keyframe.py)
(blob `f8a460da061ac4b91e597c2d3603f26704459501`) and
[`nodes.py`](https://github.com/roycho87/geiru_context_suite/blob/cfeb43b/nodes.py)
(blob `a3acc1cfdbac90d9fc295093b9761f45e4354717`). GPL-3.0 text and adaptation
notice are included in `timeline_core/vendor/geiru/`. Changes to upstream's
restoration lifetime are deliberate for split handoff; errors are fatal here
instead of upstream's best-effort restoration and silent skip paths.

The [U46 every-third study](https://github.com/matlowai/h3-long-video-research/blob/main/studies/u46_extend.md)
motivates the comparison, not a quality guarantee. It tested a different FL2VA,
LCM and overlap setup; its optional regenerated overlap, seam normalization,
late lock and fresh-audio treatments are not imported into this experiment.
