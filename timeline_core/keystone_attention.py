"""Strict LongCaster adapter for Geiru's GPL-3.0 Keystone Attention.

See vendor/geiru/NOTICE.md for the pinned revision and modifications.
"""


def install(model, state, report, phase):
    from .vendor.geiru.keystone_attention import GeiruKeystoneAttention
    required = ("add_wrapper_with_key", "add_object_patch", "get_model_object")
    if any(not callable(getattr(model, name, None)) for name in required):
        raise ValueError("Keystone Attention needs ComfyUI diffusion-model wrappers and object patches.")
    diffusion = model.get_model_object("diffusion_model")
    blocks = getattr(diffusion, "blocks", ())
    chosen = report["attention"]["blocks"]
    if len(blocks) <= max(chosen) or any(not hasattr(blocks[i], "attn") or not hasattr(blocks[i].attn, "qkv_proj") for i in chosen):
        raise ValueError("Keystone Attention requires the supported MiniMax H3 lighting blocks.")

    def observed(block):
        calls = report["attention"]["calls"]
        calls[phase] = calls.get(phase, 0) + 1
        counts = report["attention"].setdefault("block_calls", {}).setdefault(phase, {})
        counts[str(block)] = counts.get(str(block), 0) + 1

    # The upstream node derives anchor/context token rows from the actual model
    # call's mask and H3 layout, including the optional temporary back slot.
    marker = state["marked_latent"]
    if marker.get("clown_keyframe_slots") != [0]:
        raise ValueError("Keystone Attention needs the Keystone-marked continuation latent.")
    settings = report["attention"]
    patched = GeiruKeystoneAttention().patch(model, marker, settings["balance"],
        "custom blocks", ",".join(map(str, chosen)), True,
        take_from=settings["take_from"], _longcaster_observer=observed)[0]
    if patched is model:
        raise ValueError("Keystone Attention did not install its runtime hooks.")
    return patched
