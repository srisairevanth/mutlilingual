# Multilingual Speech-to-Text (Telugu • Hindi • English)

A minimal, submission-ready project that converts **speech → text** for **Telugu (te)**, **Hindi (hi)**, and **English (en)** using **[faster-whisper]** (offline).

Supports:
- 🎙️ Microphone recording → transcription
- 📁 Audio file (wav/mp3/m4a/aac/flac/ogg) → transcription
- 🔤 Language **auto-detect** or force **te / hi / en**
- 🖥️ Simple **Streamlit** UI

---

## 1) Prerequisites

Install **FFmpeg** (required to decode audio):
- **Windows (winget)**: `winget install Gyan.FFmpeg`
- **Windows (choco)**: `choco install ffmpeg`
- **macOS (Homebrew)**: `brew install ffmpeg`
- **Linux (Debian/Ubuntu)**: `sudo apt-get update && sudo apt-get install -y ffmpeg`

> For microphone recording (`sounddevice`), you may need PortAudio on Linux: `sudo apt-get install libportaudio2`

---

## 2) Setup

```bash
# create and activate a virtual environment (recommended)
# python -m venv .venv && source .venv/bin/activate     # macOS/Linux
# python -m venv .venv && .venv\Scripts\activate      # Windows

pip install -r requirements.txt
```

> GPU (optional): If you have NVIDIA CUDA, select `--device cuda` at runtime for faster inference.

---

## 3) Usage (CLI)

### Transcribe an audio file
```bash
python stt_cli.py sample_te.wav --lang te
python stt_cli.py sample_hi.mp3 --lang hi
python stt_cli.py meeting_en.m4a --lang en

# auto-detect language
python stt_cli.py unknown_clip.wav --lang auto
```

Options:
- `--model`: `tiny | base | small | medium | large-v3` (default: `small`)
- `--device`: `cpu | cuda` (default: `cpu`)

### Record from microphone then transcribe
```bash
python record_and_transcribe.py --seconds 8 --lang auto
```

---

## 4) Streamlit UI

```bash
streamlit run app.py
```

1. Choose model/device/language in the sidebar.
2. Upload an audio file.
3. View detected language and transcript.

---

## 5) Notes

- **Model sizes**:
  - `tiny/base` → fastest, lower accuracy
  - `small` → good balance (default)
  - `medium/large-v3` → highest accuracy, larger download & slower
- **Language control**: set `te|hi|en` when known; `auto` when unknown/mixed.
- **Accuracy tips**: Quiet room, mic close to speaker, 16 kHz+ sample rate.
- **Long audio**: Works fine; Whisper handles segmentation internally.

---

## 6) Troubleshooting

- `OSError: FFmpeg not found`: Install FFmpeg and ensure it's on your PATH.
- `sounddevice PortAudioError`: Install system PortAudio libs; on Windows, ensure microphone permissions.
- Slow on CPU? Try a smaller model (`--model tiny/base`) or use `--device cuda` if you have GPU.

---

## Project Layout

```
multilingual-stt/
├─ README.md
├─ requirements.txt
├─ stt_cli.py
├─ record_and_transcribe.py
└─ app.py
```

---

Happy building! 🙌
