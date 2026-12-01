"""Per-join audio policy. No cadence, audio anchoring or crossfade."""
from copy import deepcopy


def freeze(value, snapshot):
    mode = "carry" if value is None else value
    if mode not in ("carry", "fresh"):
        raise ValueError("Audio context must be Carry previous audio or Fresh audio for this join.")
    if mode == "fresh":
        if not snapshot.get("source") or snapshot.get("continuation_method", "latent") != "latent" or snapshot["profile"] != "ref2va" or snapshot["plan"]["context_frames"] != 39:
            raise ValueError("Fresh audio requires REF2VA Motion latent continuation with 39-frame video context.")
        if (snapshot.get("continuation_protection") or {}).get("applied") or (snapshot.get("refine") or {}).get("applied"):
            raise ValueError("Fresh audio requires Drift Control, Color Stable and refinement off. Keystone + Capstone is supported.")
    return {"version": 1, "mode": mode, "source": deepcopy(snapshot.get("source")),
            "scope": "this_join", "audio": "regenerated_full_sample" if mode == "fresh" else "carry_predecessor_tail"}


def require_fresh_masks(latent):
    import torch
    masks = latent.get("noise_mask")
    if masks is None or len(masks.unbind()) != 2 or not torch.all(masks.unbind()[1] == 1):
        raise RuntimeError("Fresh audio lost its full-duration denoise mask; refusing to sample or restore predecessor audio.")
