import argparse, sounddevice as sd, soundfile as sf, numpy as np, tempfile
from faster_whisper import WhisperModel
from pathlib import Path

def record_to_wav(seconds=10, samplerate=16000, channels=1):
    print(f"🎙️ Recording {seconds}s at {samplerate} Hz ...")
    audio = sd.rec(int(seconds * samplerate), samplerate=samplerate, channels=channels, dtype="int16")
    sd.wait()
    tmp = Path(tempfile.gettempdir()) / "mic_record.wav"
    sf.write(str(tmp), audio, samplerate)
    print(f"Saved temp WAV: {tmp}")
    return tmp

def transcribe_file(audio_path, language="auto", model_size="small", device="cpu"):
    compute_type = "int8" if device == "cpu" else "float16"
    model = WhisperModel(model_size, device=device, compute_type=compute_type)
    lang_arg = None if language == "auto" else language
    segments, info = model.transcribe(str(audio_path), language=lang_arg, vad_filter=True)
    text = " ".join(seg.text.strip() for seg in segments if seg.text)
    return info, text

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Record mic and transcribe (Telugu/Hindi/English)")
    p.add_argument("--seconds", type=int, default=10, help="Recording duration in seconds")
    p.add_argument("--lang", default="auto", choices=["auto", "te", "hi", "en"], help="Language or auto")
    p.add_argument("--model", default="small", help="Whisper model size: tiny | base | small | medium | large-v3")
    p.add_argument("--device", default="cpu", help="cpu or cuda")
    args = p.parse_args()

    wav = record_to_wav(seconds=args.seconds)
    info, text = transcribe_file(wav, language=args.lang, model_size=args.model, device=args.device)
    prob = getattr(info, "language_probability", None)
    print(f"[Detected language: {info.language} | prob: {prob}]")
    print("----- TRANSCRIPT -----")
    print(text)
