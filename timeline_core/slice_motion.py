"""Re-encode the visible context immediately preceding an exact cut."""


def prepare_cut(original, target, vae, source, contract):
    import torch

    source_video = original["samples"].unbind()[0]
    video, audio = target["samples"].unbind()
    delivery = source["plan"]["delivery"]
    cut_start, cut_end = source["slice_range"]
    end = delivery["start"] + cut_end
    start = max(delivery["start"] + cut_start, end - 39)
    frames = vae.decode(source_video.detach().cpu().contiguous())
    if frames.ndim == 5:
        frames = frames.reshape(-1, *frames.shape[-3:])
    if frames.ndim != 4 or not 0 <= start < end <= len(frames):
        raise ValueError("The frozen cut falls outside the decoded source.")
    context = frames[start:end, ..., :3]
    padding = 39 - len(context)
    if padding:
        context = torch.cat((context[:1].expand(padding, -1, -1, -1), context))
    encoded = vae.encode(context.clamp(0, 1).contiguous())
    prefix = video[:, :, :12]
    if encoded.shape != prefix.shape or video.shape[2] <= 12 or not torch.isfinite(encoded).all():
        raise ValueError("The VAE could not encode a compatible 39-frame motion window.")
    prepared_video = video.clone()
    prepared_video[:, :, :12] = encoded.to(prepared_video)
    video_mask = torch.ones_like(video[:, :1])
    video_mask[:, :, :12] = 0
    joint = type(target["samples"])
    prepared = {**target, "samples": joint((prepared_video, torch.zeros_like(audio))),
                "noise_mask": joint((video_mask, torch.ones_like(audio[:, :1])))}
    return prepared, {
        "source_take_id": source["id"], "source_sha256": source["latent_sha256"],
        "source_resource_id": source["latent_resource_id"], "source_contract": contract,
        "video_context_steps": 12, "audio_context_steps": 0, "mask": "hard_av_v1",
        "audio_context_mode": "fresh", "original_audio_shape": list(audio.shape),
        "predecessor_audio_copied": False, "source_tail_exact_before_sampling": False,
        "context_reference": "reencoded_cut_prefix", "source_frame_range": [start, end],
        "padded_head_frames": padding,
    }
