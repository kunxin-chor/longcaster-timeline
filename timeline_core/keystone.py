"""Experimental video anchors adapted from roycho87/geiru_context_suite cfeb43b.

GPL-3.0; see vendor/geiru/LICENSE and NOTICE.md. Modified for LongCaster's
hard 39-frame AV carry, strict failure reporting and split PDD handoff.
"""
from copy import deepcopy

MODES = ("off", "every", "every_third")
UPSTREAM = "https://github.com/roycho87/geiru_context_suite/tree/cfeb43b"
OPTIONS_UPSTREAM = "https://github.com/roycho87/geiru_context_suite/tree/d7da1cd8a4e685546fff099c5cf70c5bfbe23fc5"
ATTENTION_UPSTREAM = "https://github.com/roycho87/geiru_context_suite/blob/cfeb43b/keystone_attention.py"
ATTENTION_SETTINGS = {"balance": 20.0, "take_from": "context slice",
    "blocks": [31,32,33,36,37,38,39,40,41,42,43,44,47]}


def options(value=None):
    # Missing options identify the original combined-anchor feature. Do not
    # silently change existing projects, jobs or clients to Keystone-only.
    if value is None:
        return {"capstone": True, "attention": False, "context_noise": False}
    if not isinstance(value, dict) or set(value) - {"capstone", "attention", "context_noise"}:
        raise ValueError("Invalid Keystone options.")
    if any(type(v) is not bool for v in value.values()):
        raise ValueError("Keystone options must be booleans.")
    return {name: value.get(name, False) for name in ("capstone", "attention", "context_noise")}


def validate(setting, snapshot):
    extras = options(setting.get("options"))
    if setting.get("mode", "off") == "off" or not snapshot.get("source"):
        return
    if snapshot["profile"] != "ref2va" or snapshot.get("continuation_method", "latent") != "latent" or snapshot["plan"]["context_frames"] != 39:
        raise ValueError("Keystone + Capstone requires REF2VA Motion latent continuation with 39-frame context.")
    if ((snapshot.get("continuation_protection") or {}).get("applied") or
        (snapshot.get("refine") or {}).get("applied") or
        (snapshot.get("anti_burn") or {}).get("applied") or
        (snapshot.get("decode_edge") or {}).get("frames")):
        raise ValueError("Keystone + Capstone requires Drift Control, Color Stable, refinement, Anti-Burn and seam frame correction off.")
    if any("antiburn" in r.get("filename", "").lower().replace("_", "").replace("-", "") for r in snapshot.get("loras", [])):
        raise ValueError("Keystone + Capstone requires the Anti-Burn LoRA off.")
    if extras["context_noise"] and (snapshot.get("pdd_warmup") or {}).get("mode") == "auto":
        raise ValueError("Keystone Context Noise cannot use PDD base-model handoff: that handoff requires binary AV masks. Turn off Context Noise or handoff.")


def freeze(mode, snapshot, anchor, number, extras=None):
    mode = "off" if mode is None else mode
    if mode not in MODES:
        raise ValueError("Choose Off, every continuation, or every third scene segment for Keystone + Capstone.")
    extras = options(extras)
    setting = {"version": 2, "mode": mode, "options": extras, "scene_segment_number": number,
        "applied": bool(snapshot.get("source")) and mode != "off" and (mode == "every" or number % 3 == 0),
        "anchor": None, "motion_source": deepcopy(snapshot.get("source")),
        "placement": "keystone_front_capstone_model_call_append", "keystone_source_index": 0,
        "capstone_source_index_rule": "5 * ((source_video_T - 1) // 5)",
        "keystone_destination_index": 0, "capstone_destination": "video_T (temporary four-frame slot)",
        "audio": "unchanged_hard_39_frame_carry", "upstream": UPSTREAM,
        "quality_validation": "visual_acceptance_pending"}
    setting["placement"] = "keystone_front_capstone_model_call_append" if extras["capstone"] else "keystone_front"
    setting["options_upstream"] = OPTIONS_UPSTREAM
    setting["attention_settings"] = deepcopy(ATTENTION_SETTINGS)
    setting["attention_upstream"] = ATTENTION_UPSTREAM
    validate(setting, snapshot)
    if mode != "off" and snapshot.get("source"):
        if not anchor:
            raise ValueError("Keystone + Capstone needs the scene's finalized first take.")
        setting["anchor"] = {k: deepcopy(anchor[k]) for k in ("id", "latent_path", "latent_sha256", "latent_resource_id", "width", "height")}
    setting["reason"] = "enabled" if setting["applied"] else "independent_start" if not snapshot.get("source") else "cadence_skip" if mode != "off" else "disabled"
    return setting


def prepare(api, store, snapshot, latent):
    report = {**deepcopy(snapshot.get("keystone") or {"mode": "off", "applied": False}),
        "model_calls": {}, "restored": False, "capstone_removed": False}
    report["audio"] = "regenerated_full_sample" if (snapshot.get("audio_context") or {}).get("mode") == "fresh" else report.get("audio", "unchanged_hard_39_frame_carry")
    validate(report, snapshot)
    if not report["applied"]:
        return latent, None, report
    import torch
    from .store import digest
    from .engine import primary
    anchor = report["anchor"]
    path = store.asset(anchor["latent_path"])
    if not path.is_file() or digest(path) != anchor["latent_sha256"]:
        raise ValueError("Frozen Keystone + Capstone anchor archive is missing or changed.")
    reference, descriptor, contract = primary(api, api.load_archive(str(path), verify="full"))
    if descriptor["id"] != anchor["latent_resource_id"]:
        raise ValueError("Keystone + Capstone anchor resource differs from its frozen binding.")
    api.validate_h3_continuation_compatibility(contract)
    video, audio = latent["samples"].unbind()
    source = reference["samples"].unbind()[0]
    masks = list(latent["noise_mask"].unbind())
    if source.ndim != 5 or video.ndim != 5 or audio.ndim != 4 or source.shape[:2] != video.shape[:2] or source.shape[3:] != video.shape[3:] or video.shape[0] != 1 or video.shape[2] % 5 != 2 or video.shape[2] <= 12:
        raise ValueError("Keystone + Capstone requires matching H3 AV geometry and a 17k+5 video window.")
    if masks[0].shape != video.shape or not torch.all(masks[0][:, :, :12] == 0):
        raise ValueError("Keystone + Capstone requires the original hard 12-token video head.")
    cap_index = 5 * ((int(source.shape[2]) - 1) // 5)
    extras = options(report.get("options"))
    head = video[:, :, :12 if extras["context_noise"] else 1].detach().clone()
    treated = video.clone()
    treated[:, :, :1] = source[:, :, :1].to(treated)
    capstone = source[:, :, cap_index:cap_index + 1].detach().clone()
    if not torch.isfinite(treated).all() or not torch.isfinite(capstone).all():
        raise ValueError("Keystone + Capstone received nonfinite latents.")
    report.update(keystone_source_index=0, capstone_source_index=cap_index,
        capstone_source_frame=17 * (cap_index // 5), capstone_destination_index=int(video.shape[2]),
        original_av_shapes=[list(video.shape), list(audio.shape)])
    if not extras["capstone"]:
        report.update(capstone_source_index=None, capstone_source_frame=None, capstone_destination_index=None)
    # Upstream _ramp: skip Keystone's clean latent 0; strength 1, linear
    # fade across the other eleven carried latents, ending at zero at the join.
    if extras["context_noise"]:
        masks[0] = masks[0].clone()
        for i in range(1, 12):
            masks[0][:, :, i:i+1] = (11-i)/10
    report["context_noise"] = {"enabled": extras["context_noise"], "strength": 1.0,
        "fade": "linear", "skip_first": True, "restored": False,
        "video_mask_values": [float(masks[0][0, 0, i, 0, 0]) for i in range(12)]}
    # ComfyUI 0.42.x MiniMaxH3._token_grid_masks pools each 2x2 patch and
    # rounds model noise labels UP to 1/256. Our masks are spatially uniform,
    # so pooling is identity. The sampler must retain the unrounded ramp.
    model_mask = torch.ceil(masks[0][:, :1].float() * 256.0) / 256.0
    report["context_noise"]["model_video_mask_values"] = [float(model_mask[0, 0, i, 0, 0]) for i in range(12)]
    report["context_noise"]["model_mask_quantization"] = "comfy_h3_ceil_256"
    report["attention"] = {**deepcopy(report.get("attention_settings") or ATTENTION_SETTINGS),
        "enabled": extras["attention"], "calls": {}, "verified_model_calls": {},
        "anchor_slots": [0], "upstream": ATTENTION_UPSTREAM}
    state = {"head": head, "capstone": capstone if extras["capstone"] else None,
        "options": extras, "video_mask": model_mask, "shapes": (video.shape, audio.shape)}
    marked = {**latent, "samples": type(latent["samples"])((treated, audio)),
        "noise_mask": type(latent["noise_mask"])(masks), "clown_keyframe_slots": [0]}
    if state["capstone"] is not None:
        marked["clown_keyframe_back"] = state["capstone"]
    state["marked_latent"] = marked
    return marked, state, report


def install_sampling_models(model, warmup, state, report):
    """Select injection from the actual prepared path, before either guider.

    This never recreates samplers, sigmas or the PDD patch ancestry. Both
    handoff models share the marked latent and frozen attention settings.
    """
    phases = ["base", "pdd"] if warmup is not None else ["single"]
    report["expected_phases"] = phases if state is not None else []
    patched = install(model, state, report, phases[0])
    if warmup is not None:
        warmup = (patched, install(warmup[1], state, report, "pdd"), warmup[2], warmup[3])
    if state is not None:
        report["sampling_path"] = "base_to_pdd" if warmup is not None else report["runtime_paths"]["single"]
        report["injection_point"] = "models_passed_to_BasicGuider"
    return patched, warmup


def install(model, state, report, phase="single"):
    """Append inside each model call; the sampler and PDD boundary stay original size.

    Unlike upstream OUTER_SAMPLE restoration, restoration belongs to finish(),
    after BOTH phases. PDD's existing zero-mask handoff retains the Keystone.
    """
    if state is None:
        return model
    import torch
    import comfy.utils
    from .pdd_warmup import _wrappers, _head, _recognized, KEY
    unsupported = [key for group in getattr(model, "wrappers", {}).values()
        for key, callbacks in group.items() if callbacks and key not in (KEY, "longcaster_pdd_warmup_trace")]
    if unsupported:
        raise ValueError("Keystone + Capstone cannot verify these sampling/model wrappers: " + ", ".join(unsupported))
    marked = bool(_wrappers(model)) or "pdd" in getattr(_head(model), "__name__", "").lower()
    if marked and not _recognized(model):
        raise ValueError("Keystone + Capstone found unsupported or incomplete PDD-ACC hooks.")
    if not marked:
        try:
            fused = model.get_model_object("diffusion_model.final_layer").video_out.weight.shape[0] > 96
        except (AttributeError, KeyError):
            fused = False
        if fused:
            raise ValueError("Keystone + Capstone does not support fused PDD output heads.")
    report.setdefault("runtime_paths", {})[phase] = "pdd_acc" if marked else "standard_ref2va"
    if not callable(getattr(model, "set_model_unet_function_wrapper", None)):
        raise ValueError("Keystone + Capstone needs ComfyUI's model-function wrapper interface.")
    patched = model.clone()
    if patched is model:
        raise ValueError("Keystone + Capstone MODEL clone is not isolated.")
    patched.model_options = dict(model.model_options)
    previous = model.model_options.get("model_function_wrapper")
    if previous is not None:
        raise ValueError("Keystone + Capstone cannot stack an existing model-function wrapper.")

    def wrapper(apply_model, args):
        x, timestep, conditions = args["input"], args["timestep"], args["c"]
        shapes = conditions.get("latent_shapes")
        if shapes is None or len(shapes) != 2:
            raise RuntimeError("Keystone + Capstone model call has no packed AV latent_shapes.")
        if (conditions.get("transformer_options") or {}).get("context_window") is not None:
            raise RuntimeError("Keystone + Capstone does not support windowed model calls.")
        parts = comfy.utils.unpack_latents(x, shapes)
        v, a = parts
        if tuple(v.shape) != tuple(state["shapes"][0]) or tuple(a.shape) != tuple(state["shapes"][1]):
            raise RuntimeError("Keystone + Capstone model-call AV geometry changed.")
        mask = conditions.get("denoise_mask")
        if mask is None or mask.ndim != 5 or mask.shape[2:] != v.shape[2:] or not torch.equal(mask[:, :, :12], state["video_mask"][:, :, :12].to(mask)):
            raise RuntimeError("Keystone + Capstone model call lost its protected video mask.")
        cap = state["capstone"]
        packed, extended_shapes = comfy.utils.pack_latents([torch.cat((v, cap.to(v)), dim=2), a]) if cap is not None else (x, shapes)
        extended = dict(conditions)
        extended["latent_shapes"] = extended_shapes
        extended["denoise_mask"] = torch.cat((mask, torch.zeros_like(mask[:, :, :1])), dim=2) if cap is not None else mask
        attention = report["attention"]
        before = dict(attention.get("block_calls", {}).get(phase, {}))
        out = comfy.utils.unpack_latents(apply_model(packed, timestep, **extended), extended_shapes)
        if state["options"]["attention"]:
            after = attention.get("block_calls", {}).get(phase, {})
            missed = [b for b in attention["blocks"] if after.get(str(b), 0) <= before.get(str(b), 0)]
            if missed:
                raise RuntimeError(f"Keystone Attention hook bypassed in phase {phase}, model call {report['model_calls'].get(phase, 0)+1}, blocks {missed}.")
            verified = attention["verified_model_calls"]
            verified[phase] = verified.get(phase, 0) + 1
        if out[0].shape != extended_shapes[0] or out[1].shape != a.shape:
            raise RuntimeError("Keystone + Capstone model returned incompatible AV geometry.")
        result = comfy.utils.pack_latents([out[0][:, :, :v.shape[2]], out[1]])[0]
        if result.shape != x.shape:
            raise RuntimeError("Temporary Capstone escaped the model call.")
        report["model_calls"][phase] = report["model_calls"].get(phase, 0) + 1
        report["capstone_removed"] = cap is not None
        return result

    patched.set_model_unet_function_wrapper(wrapper)
    if state["options"]["attention"]:
        from .keystone_attention import install as install_attention
        patched = install_attention(patched, state, report, phase)
    return patched


def finish(sampled, state, report, phases=("single",)):
    if state is None:
        return sampled
    import torch
    if any(report["model_calls"].get(phase, 0) == 0 for phase in phases):
        raise RuntimeError("Keystone + Capstone selected but a sampling phase never ran its anchor hook.")
    if state["options"]["attention"] and any(
        report["attention"].get("block_calls", {}).get(phase, {}).get(str(block), 0) == 0
        for phase in phases for block in report["attention"]["blocks"]):
        raise RuntimeError("Keystone Attention selected but its attention hook never ran in a sampling phase.")
    if state["options"]["attention"] and any(
        report["attention"]["verified_model_calls"].get(phase, 0) != report["model_calls"][phase] for phase in phases):
        raise RuntimeError("Keystone Attention did not verify every model call in each required phase.")
    if report.get("expected_phases") is not None and list(phases) != report["expected_phases"]:
        raise RuntimeError("Keystone restoration phases differ from the actual sampling path.")
    parts = list(sampled["samples"].unbind())
    if len(parts) != 2 or any(tuple(p.shape) != tuple(s) for p, s in zip(parts, state["shapes"])):
        raise RuntimeError("Keystone + Capstone changed saved AV shape; refusing to save.")
    parts[0] = parts[0].clone()
    count = state["head"].shape[2]
    parts[0][:, :, :count] = state["head"].to(parts[0])
    if not torch.equal(parts[0][:, :, :count], state["head"].to(parts[0])):
        raise RuntimeError("Keystone restoration failed.")
    report["context_noise"]["restored"] = state["options"]["context_noise"]
    report["restored"] = True
    report["anchors_ran"] = True
    report["head_restoration"] = {"exact": True, "video_latent_span": [0, count],
        "after_phases": list(phases), "source": "original_motion_predecessor"}
    result = {**sampled, "samples": type(sampled["samples"])(parts)}
    for key in ("clown_keyframe_slots", "clown_keyframe_back", "clown_keyframe_originals"):
        result.pop(key, None)
    if state["options"]["context_noise"] and result.get("noise_mask") is not None:
        masks = list(result["noise_mask"].unbind())
        masks[0] = masks[0].clone(); masks[0][:, :, :12] = 0
        result["noise_mask"] = type(result["noise_mask"])(masks)
    return result
