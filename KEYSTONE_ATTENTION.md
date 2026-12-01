# Keystone Front + Attention: sampling path verification

Follow-up: the requested [plain PDD Attention + Fresh-every GPU chain](KEYSTONE_ATTENTION_GPU.md)
has now completed through segment 8. All seven continuations passed technical
checks; listening and continuous-motion acceptance remain pending. This did
not run the prepared Attention-Off control or the other two sampling paths.

One **Keystone Attention** checkbox under **Keystone** controls all supported
regular REF2VA continuation paths. There is no separate PDD Attention switch.
For the initial comparison, use Keystone Every continuation with Capstone and
Context Noise unchecked. Balance is frozen at 20, `take_from` is context slice,
and lighting blocks are 31–33, 36–44 and 47.

## Execution

`engine.execute` prepares the original carried AV latent and captures its
preservation reference, then `keystone.prepare` temporarily substitutes video
latent 0 and attaches the upstream `clown_keyframe_slots: [0]` marker.
`install_sampling_models` selects injection from the actual prepared sampling
path, rather than a workflow name or frontend model choice:

| Actual path | Patched model passed to BasicGuider | Expected phases |
|---|---|---|
| Standard REF2VA | Final generation model | `single` |
| Plain PDD-ACC | Final PDD model, retaining LoRA/head patches and wrappers | `single` |
| Base-to-PDD | Recovered base model and final PDD continuation model | `base`, `pdd` |

Both handoff models receive the same marked latent and frozen attention
settings. Attention installation does not rebuild the sampler or sigma tensor,
change the step count, or alter audio samples/masks. Existing handoff scheduling
remains eight base steps followed by two PDD steps; plain PDD remains eight
PDD steps. The temporary Keystone is the clean reference at the split. Final
restoration occurs once after all phases, before the protected-context check
and archive save. Marker metadata is removed from saved output.

The receipt's `keystone` record includes actual `sampling_path`,
`injection_point`, `expected_phases`, `runtime_paths`, `model_calls`, and
`attention.verified_model_calls`, with per-phase/per-block attention counts.
Every model call must run every selected lighting block. A skipped block,
missing phase, unsupported hook, or unverified model call raises a job error.
`head_restoration` records the exact restored video span and completed phases;
`protected_av_context_passed` reports the independent AV preservation check.

The frontend checks `capabilities.keystone_attention >= 1` before submitting
Attention jobs. Restart ComfyUI and refresh LongCaster after updating.

## Automated validation (2026-11-28)

* Full backend suite: **165 passed**, using portable Python and CPU tensors.
* Continuation UI browser suite: **14 passed**; TypeScript and production build
  passed. The previous full frontend suite passed 75 tests before this follow-up.
* `test_keystone_sampling_paths.py` executes Attention Off/On on standard,
  plain PDD and split handoff with both Carry and Fresh audio. It runs the
  actual Geiru attention forwards and LongCaster PDD recovery/handoff around
  a tiny stand-in denoiser; it verifies model patch preservation, sampler and
  sigma identity, step counts, audio masks, marker cleanup, and restoration.
* Late-call bypass cases fail for standard and plain PDD, and separately for
  base and PDD phases of the split. Existing tests cover the softmax
  redistribution numerically and frozen source/policy bindings.

Published ComfyUI **v0.42.0** `model_patcher.py`, `samplers.py`, `model_base.py`,
H3 `model.py`, and attention implementation were inspected. They expose the
model-function wrapper, diffusion wrapper, object patches, H3 layout and
attention callable interfaces used here. The previously inspected portable
installation reported **0.42.1** in its API; do not relabel that as a GPU test
on exactly 0.42.0. No installed ComfyUI files or dependencies were changed.

## GPU comparisons: initial preparation and follow-up

ComfyUI at `127.0.0.1:8188` was offline during the initial implementation.
The following isolated pairs were prepared in LongCaster Home with the same
finalized original root and one planned join. The subsequent user request
extended only the plain PDD Attention-On project through segment 8:

| Pair | Attention Off project | Attention On project | GPU status |
|---|---|---|---|
| Standard REF2VA | `3ebbcdf9-403c-4672-8b4a-4c46ff37ca79` | `03a217b2-8491-4649-a9c2-9b7cb33df2d8` | Pending |
| Plain PDD-ACC | `7b0eb507-fd4a-45f7-b740-cb5f9ca2c2dc` | `f6be1ff9-0042-4a4a-ae08-d2db63bdd6c6` | On chain passed technical checks; Off comparison pending |
| Base-to-PDD | `41e1ba55-d5bd-4bc7-b120-d7f5d5a9452c` | `e8e77e45-c4db-49d7-b010-a009b8f4385d` | Pending |

All six share predecessor and scene anchor
`effe67fe-6e23-44ce-97d5-5202c2082c9d`, archive SHA-256
`24f1266aa99c5915be62faa7fc13e1e15476821b5408f973763d189d9e5a2582`.
The seed is `3481251534111988`; audio is Fresh in both members of every pair.
Prompts, references, resolution, 39-frame context and configuration are matched
within each pair. Each has Keystone Front on, Capstone off and Context Noise
off. Existing productions and the authorized source project are unchanged.

### In-app comparison

1. Start the updated portable ComfyUI and open LongCaster. In Home, open
   **Keystone Front - standard - Attention Off**, then its planned segment 2.
   Select the standard REF2VA configuration matching its prepared settings:
   REF2VA pruned INT8 model, reference assets unchanged, Euler/simple 20 steps,
   video/audio sigma shifts 12/3, 1024×576, image sizing Match, handoff off.
2. Confirm Keystone Every continuation, Capstone/Context Noise off, Attention
   off, Fresh audio, the seed above, 39-frame context, and all competing drift,
   refinement, Anti-Burn and seam treatments off. Generate, review the decoded
   take and join, and inspect the receipt before finalizing the test take.
3. Rest at least **10 seconds after completion**, then open the corresponding
   Attention On project. Keep the same configuration and other settings.
   Generate/review it. Its `attention.verified_model_calls.single` must match
   its model calls; all 13 lighting blocks must have execution counts.
4. Repeat the pair for plain PDD with the native Ref2VA PDD-ACC 8-step adapter,
   trained PDD sigma output and handoff off. Confirm both retain the same
   PDD LoRA/head settings and eight calls. Attention is the only pair difference.
5. Repeat the handoff pair with the same PDD configuration and base-model
   handoff on in both. Verify base and PDD counts separately (normally 8 and
   2), no early head restoration, and exact final restoration before saving.
6. For every pair compare wall/skin brightness and color, identity, motion at
   the join, pose return and stiffness. Listen to both because joint AV output
   can change even though audio policy is fixed. Preserve all results for
   review; these single-join checks establish integration, not long-chain
   drift prevention. Maintain the cooldown between every generation.

## Provenance and interpretation

The vendored attention implementation was compared to
[`cfeb43b/keystone_attention.py`](https://github.com/roycho87/geiru_context_suite/blob/cfeb43b/keystone_attention.py).
Only the execution observer differs. The Front marker and substitution follow
[`clown_keyframe.py`](https://github.com/roycho87/geiru_context_suite/blob/cfeb43b/clown_keyframe.py),
with restoration deferred until the final handoff phase for LongCaster.
GPL-3.0 text and the adaptation notice are in `timeline_core/vendor/geiru`.

The author's
[example workflow](https://github.com/roycho87/geiru_context_suite/blob/main/example_workflows/workflows_with_boring_names/long_chain_keystone_attention_and_context_noise.json)
wires Context Noise into Keystone, then sends Keystone's marked LATENT and
MODEL to Attention and its MODEL to the guider. Our initial A/B excludes
Context Noise to isolate Attention. The
[documentation](https://github.com/roycho87/geiru_context_suite#geiru-keystone-attention)
supplies the balance/context-slice/lighting-block defaults.

[Test 19](https://github.com/roycho87/NerdNotes/blob/main/20261113/attention_sweep.md)
motivates brightness protection;
[test 20](https://github.com/roycho87/NerdNotes/blob/main/20261115/keystone_attention_motion_and_hybrid.md)
reports a motion tradeoff;
[test 21](https://github.com/roycho87/NerdNotes/blob/main/20261119/block_map.md)
refines block selection and corrects earlier measurement magnitudes. These
results motivate the comparison, not a quality guarantee for this PDD chain.
