import argparse
from faster_whisper import WhisperModel
from pathlib import Path

LANG_CHOICES = ["auto", "te", "hi", "en"]

def transcribe(audio_path, language="auto", model_size="small", device="cpu"):
    # compute_type int8 for CPU (fast, low RAM). Use float16 for CUDA.
    compute_type = "int8" if device == "cpu" else "float16"
    model = WhisperModel(model_size, device=device, compute_type=compute_type)
    lang_arg = None if language == "auto" else language
    segments, info = model.transcribe(
        str(audio_path),
        language=lang_arg,
        vad_filter=True,
    )
    text_parts = []
    for seg in segments:
        if seg.text:
            text_parts.append(seg.text.strip())
    full_text = " ".join(text_parts)
    return info, full_text

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Multilingual STT (Telugu/Hindi/English) using faster-whisper")
    p.add_argument("audio", type=Path, help="Path to audio (wav/mp3/m4a/aac/flac/ogg)")
    p.add_argument("--lang", default="auto", choices=LANG_CHOICES,
                   help="Force language: te (Telugu), hi (Hindi), en (English), or auto")
    p.add_argument("--model", default="small",
                   help="Whisper model size: tiny | base | small | medium | large-v3")
    p.add_argument("--device", default="cpu", help="cpu or cuda")
    args = p.parse_args()

    if not args.audio.exists():
        raise SystemExit(f"File not found: {args.audio}")

    info, text = transcribe(args.audio, language=args.lang, model_size=args.model, device=args.device)
    prob = getattr(info, "language_probability", None)
    print(f"[Detected language: {info.language} | prob: {prob}]")
    print("----- TRANSCRIPT -----")
    print(text)
