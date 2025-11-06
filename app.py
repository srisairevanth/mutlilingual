import streamlit as st
from faster_whisper import WhisperModel
import tempfile, os

st.set_page_config(page_title="Multilingual STT (te/hi/en)", page_icon="📝")
st.title("📝 Speech → Text (Telugu • Hindi • English)")

with st.sidebar:
    model_size = st.selectbox("Model size", ["tiny","base","small","medium","large-v3"], index=2)
    device = st.selectbox("Device", ["cpu", "cuda"], index=0)
    lang = "en"  # Force English language
    st.caption("Tip: Use **cuda** if you have an NVIDIA GPU for speed.")

uploaded = st.file_uploader("Upload an audio file (wav/mp3/m4a/aac/flac/ogg)", type=["wav","mp3","m4a","aac","flac","ogg"])
if uploaded:
    with tempfile.NamedTemporaryFile(delete=False, suffix="_"+uploaded.name) as tmp:
        tmp.write(uploaded.read())
        tmp_path = tmp.name

    st.info("Transcribing…")
    compute_type = "int8" if device == "cpu" else "float16"
    model = WhisperModel(model_size, device=device, compute_type=compute_type)
    segments, info = model.transcribe(tmp_path, language="en", vad_filter=True)

    text = " ".join(seg.text.strip() for seg in segments if seg.text)
    st.success(f"Detected: **{info.language}** (p≈{getattr(info,'language_probability', None)})")
    st.text_area("Transcript", value=text, height=280)
    os.remove(tmp_path)
else:
    st.write("Upload an audio file to begin.")
