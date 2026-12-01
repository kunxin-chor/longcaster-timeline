# Sit-ups simplified-prompt comparison

Completed 2026-12-01 (Singapore). Both chains are five finalized segments,
600 frames / 25 seconds, 768 ? 448 at 24 fps, with audio.

The control and treatment share the exact finalized opening take and latent hash.
Compiled prompts, seeds, model configuration, sampled/delivered frame plans and
audio modes match at each scene segment. Each chain then carries its own finalized
predecessor: this is a chain comparison, not a per-join ablation with identical
predecessors after divergence.

- Control: `bd3ddd42-2cd8-4d5d-9acd-8a42e88748f8`.
- Front + Attention + Capstone every continuation: `91b37cbc-f79b-4640-b73d-3707755cac01`.
- Shared opening take: `9f50bc3d-e152-4a8d-bc5a-a9cce479d833`.
- FL2VA trunk + REF2VA patch, matching FL2VA PDD-ACC 8-step adapter,
  Comfy Kitchen, Euler, Fresh audio every continuation, 39-frame video context.
- Context Noise, handoff and competing picture treatments off.

## Decoded-frame observations

| Segment | Plain motion carry | Front + Attention + Capstone |
| --- | --- | --- |
| Opening | Frontal body and receding mat achieved | Exact same take |
| Stationary continuation | Remains frontal | Remains frontal |
| Push-in | Approaches a close face/chest ending | Remains wide |
| Pull-out | Widens from close to full exercise position | Remains wide; intended close starting state was never reached |
| Side cut | Switches to side view and stays there in sampled frames | Switches to side, then jumps back to frontal around sampled frame 136 |

The simpler positive body/mat wording improved orientation in this tested opening.
The three-technique combination resisted the deliberate camera sequence in this
scene. The comparison does not isolate which technique is responsible and does
not establish identity/drift superiority or justify changing global defaults.

## Runtime verification

All eight generated continuation takes pass protected-video and Fresh-audio
checks. In the treatment, Attention is verified on all eight model calls per
segment (32 total); the temporary Front is restored and Capstone removed before
saving every take. Both joined videos decode successfully with audio.
Minimum observed rest: 14.69 seconds for control, 17.19 seconds for treatment.

Review used decoded contact sheets and execution receipts. Full-speed playback
and listening acceptance remain pending. Per-project generation reports retain
snapshots, receipts and frame-review notes next to the exported videos.


## Selective Capstone follow-up

Project `3bd891c5-d87f-4a14-a5e8-76c4606e78e7` reuses the exact root and stationary
segment 2 from the all-on run. Capstone remains on in that shared stationary take.
Segments 3?5 were regenerated with Capstone off, Front and Attention on,
Context Noise off and Fresh audio. All prompts, seeds, configurations and AV
plans match. The push-in also shares the identical finalized predecessor and
anchor bindings, making it a direct Capstone comparison. Later shots follow
their own accepted predecessor and therefore compare chains.

- Push-in: visible late approach to chest/face framing, improved over the
  all-on version that remained wide. Less tight than the plain-motion control.
- Pull-out: widens from the accepted close framing to the full exercise position.
- Side-view cut: side view appears shortly after delivery starts (sampled frame
  39 frontal, 50 side) and remains through the ending. The late frontal return
  observed in the all-on chain is absent from the sampled frames.

Three new takes passed protected-video and Fresh-audio checks, with eight
verified Attention model calls each (24 total), Front restored and Capstone
confirmed disabled. Joined video: 600 frames / 25 seconds with audio, decoded
successfully. Listening and full-speed acceptance remain pending.

This scene supports selectively disabling Capstone for intended camera/viewpoint
changes while keeping Front and Attention active. It does not establish a global
rule or change the user's saved application defaults.
