# Per-join audio reset GPU results

Completed the authorized FL2VA + REF2VA-patch and native PDD-ACC late-join A/B
test on 2026-11-27 (Singapore). Eight new takes: only segments 7 and 8 in four
isolated projects. Segments 1-6 were copied from agent-created, anchored test
projects; archive hashes match between each pair. Original projects untouched.

| Path | Carry project | Fresh project |
| --- | --- | --- |
| FL2VA + REF2VA patch, 20 steps | `aadbfed3-b307-4dc2-ba6b-bd4cffe1eaa1` | `755eeea5-471f-4bdb-a57e-fd47739f7600` |
| Native REF2VA PDD-ACC, 8 steps | `a8831c78-534d-4efc-9290-5595619c37ce` | `18c07fe9-a5d1-468c-8d88-19b4eb9c4c86` |

Segment 7 changes only Audio context: Carry versus Fresh. Predecessor, prompts,
seed, configuration, geometry and frozen Keystone + Capstone settings were
checked equal. Both segment 8 takes use Carry from their own accepted segment
7, verifying continuation after the reset. Acceptance/finalization here is
only in isolated test branches; it does not assert listening acceptance.

All eight takes passed protected context and saved shape/duration checks.
Fresh receipts report no predecessor audio copied, protected video latents
`[0,12]`, protected audio `[0,0]`, regenerated audio `[0,263]`, and audio delivery
starting at sample 78,000 at 48 kHz, matching the 39-frame video trim. Saved
video shape is `[1,24,47,36,64]`, audio `[1,32,2,263]`; each delivers 119 frames.
All picture anchors ran: 20 calls on patched FL2VA and 8 on PDD. Each subsequent
Carry take names the Fresh take as its source and passes audio-prefix equality
within the existing FP32 tolerance. No handoff generation was added in this
limited rerun; Fresh with base-to-PDD handoff remains unverified on GPU.

Decoded contact sheets and adjacent delivery-join frames were inspected before
finalizing each new take. Face, skin, torso, shorts and gym remain consistent
between the audio variants in sampled frames. A small common join pose dip
remains. Joint AV sampling does change later generated values; no bitwise video
equivalence is claimed. Normal-speed motion, listening, timbre, audible seam
and lip-sync acceptance remain pending. No audio quality improvement is claimed
from technical execution alone. The pull-up prompt contains ambience/breathing,
not dialogue; dialogue continuity requires a separate test.

At least 10 seconds idle was enforced globally. For these eight new jobs, the
shortest recorded completion-observation-to-next-submission interval was
86.91 seconds. The ComfyUI queue is idle.

## Review videos

Four assembled, hash-verified MP4s with audio are in:
`E:\ComfyUI_windows_portable_42\ComfyUI\output\Audio_Reset_Comparison_Videos`.

* `audio_fl2va_patch_carry.mp4` versus `audio_fl2va_patch_fresh.mp4`
* `audio_pdd_carry.mp4` versus `audio_pdd_fresh.mp4`

Each is 39.875 seconds. Start around 27 seconds to hear the incoming transition.
Segment 7 starts at 29.958 seconds; segment 8 starts at 34.917 seconds. Fresh is
used only on segment 7; segment 8 carries that new audio forward. `manifest.json`
in the folder records exact sources, receipts and checks.

## Fresh on every PDD continuation

At the user's request, project `18f95da3-b1fa-4413-8830-930330ec19e6`
reuses the same finalized root and regenerates segments 2–8 with Fresh audio
on every continuation. Native PDD remains 8 steps with base handoff off;
Keystone + Capstone runs on every continuation. Earlier projects are retained.

All seven takes passed protected video and AV shape/duration checks. Receipts
confirm no predecessor audio copied, no protected audio latents, and anchors
running on all 8 model calls. Each take binds to its immediately preceding
finalized take for motion. Decoded contact frames and join samples were reviewed
before proceeding; a small join pose step remains. Listening acceptance is
pending, and this run does not establish that the audible distortion is fixed.

The assembled video is `audio_pdd_fresh_every.mp4` in the same comparison folder,
957 frames / 39.875 seconds including the original root. Its SHA-256 is
`02820e2e021596e251d983a574c702cc0516757cd80502675df35c83874d39a6`.
`audio_pdd_fresh_every.json` records its source bindings and receipts.
The shortest observed rest between generations was 18.89 seconds.
