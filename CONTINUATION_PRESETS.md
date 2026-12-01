# Continuation presets and execution checks

The normal Motion latent interface offers three presets:

| Preset | Keystone Front | Attention | Capstone for this segment | Audio |
| --- | --- | --- | --- | --- |
| Steady framing | Every continuation | On | On | Fresh |
| Camera movement / viewpoint change | Every continuation | On | Off | Fresh |
| Plain motion carry | Off | Off | Inherit (inactive) | Fresh |

Presets use 39-frame video carry and disable Context Noise, Drift Control,
Color Stable, refinement, Anti-Burn and seam correction. They leave the selected
model, sampler, sigmas, steps and PDD handoff unchanged. Saved settings are
classified by their effective combination; other combinations show Custom.
Existing projects are not migrated to a different combination automatically.

## Advanced controls

Advanced retains the individual technique controls, audio carry, motion context,
refinement, drift controls, handoff, seam correction and Anti-Burn. Keystone
cadence retains Off, Every continuation and Every third scene segment (3, 6, 9…).
When cadence skips a segment, all selected anchor additions are skipped too.
Independent starts are unanchored.

The Scene Capstone default checkbox supplies the default for newly prepared
extensions. Capstone for this segment has Scene default, On and Off choices.
An explicit segment override does not overwrite the scene Capstone default.
The next extension resets the override to Scene default, including remembered
continuation-method settings. Existing saved drafts retain their own choices.

The job freezes the effective anchor options, scene base options, override,
source bindings and ordinal. Retry and replacement keep those frozen values.
The UI locks the preset and Capstone override after the first submission;
it does not silently change a frozen experiment. A backend capability check
requires restarting an older ComfyUI process before using segment overrides.

## Execution checks

The selected generated take shows a compact summary before finalization. Saved
source takes show the same summary under Frozen settings. It reports Front
restoration, Attention execution per expected sampling phase, Capstone execution
and removal, protected video checks, and regenerated or carried audio.

Missing evidence is shown as Not recorded or Not verified. Requested settings
alone never earn a successful execution indicator. Independent and cadence-skipped
anchors show Not applied. Expand Sources and sampling phases for source IDs,
hashes, indices, restoration, phase counts and protected AV spans. The raw
execution receipt remains available.

These are execution and preservation checks. Picture identity, drift, camera
motion, joins, dialogue and audio quality still need human review.
