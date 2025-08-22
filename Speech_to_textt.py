import os
import pathlib
import tempfile
from typing import Optional

import streamlit as st
import assemblyai as aai

# ----------------- Ton code (inchangé logiquement) -----------------
# On garde les mêmes variables et la même séquence d'appel.
# L'interface ne fait que renseigner ces variables et lancer la transcription.

audio_file = "AUDIO/Dollar Drop Prediction.mp3"  # valeur par défaut de ton script
config = aai.TranscriptionConfig(speech_model=aai.SpeechModel.best)

# ----------------- Interface -----------------
st.set_page_config(page_title="AssemblyAI — Minimal UI", page_icon="🎙️", layout="centered")
st.title("🎙️ AssemblyAI — Speech‑to‑Text (Minimal UI)")
st.caption("Même code, juste une petite interface pour renseigner les champs et lancer la transcription.")

with st.sidebar:
    st.header("Clé API")
    # Priorité à la variable d'environnement (sécurité)
    env_key = os.getenv("ASSEMBLYAI_API_KEY")
    api_key = st.text_input(
        "ASSEMBLYAI_API_KEY",
        value=env_key if env_key else "",
        type="password",
        help="La clé en environnement est pré‑remplie si disponible."
    )

st.subheader("Source audio")
col1, col2 = st.columns(2)
with col1:
    # Chemin local comme dans ton script d'origine
    local_path = st.text_input("Chemin local", value=audio_file)
with col2:
    # Option URL (commentée dans ton script d'origine)
    url = st.text_input("URL directe (https://...)", value="")

uploaded = st.file_uploader("Ou uploade un fichier audio/vidéo", type=["mp3","wav","m4a","flac","ogg","mp4","webm"]) 

run = st.button("Transcrire maintenant")

# ----------------- Exécution -----------------
if run:
    if not api_key:
        st.error("Merci de fournir une clé API AssemblyAI (ou définis ASSEMBLYAI_API_KEY dans l'environnement).")
        st.stop()

    aai.settings.api_key = api_key  # <= identique à ton script (affectation directe)

    # Résolution de la source exactement dans l'esprit de ton code d'origine
    # Priorité : fichier uploadé > URL renseignée > chemin local
    source: Optional[str] = None

    if uploaded is not None:
        # Sauvegarder le fichier uploadé dans un tmp, puis passer son chemin local
        suffix = pathlib.Path(uploaded.name).suffix
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(uploaded.read())
            source = tmp.name
        st.caption(f"Fichier temporaire: {source}")
    elif url.strip():
        source = url.strip()  # URL, même variable que dans ton script (audio_file pouvait aussi être une URL)
    else:
        source = local_path.strip()  # chemin local par défaut

    try:
        # --- Bloc identique à ton script ---
        # transcript = aai.Transcriber(config=config).transcribe(audio_file)
        # Ici, on passe "source" au lieu de audio_file, mais audio_file pouvait être une URL dans ton script.
        transcriber = aai.Transcriber(config=config)
        transcript = transcriber.transcribe(source)

        if transcript.status == "error":
            # Même logique d'erreur
            raise RuntimeError(f"Transcription failed: {transcript.error}")

        # print(transcript.text) -> Affichage écran Streamlit
        st.success("Transcription terminée ✅")
        st.text_area("Transcript", value=(transcript.text or "(vide)"), height=320)
        st.download_button("Télécharger .txt", data=(transcript.text or ""), file_name="transcript.txt", mime="text/plain")
    except Exception as e:
        st.exception(e)

st.markdown("---")
st.caption("Cette UI conserve la logique d'origine : même modèle, même séquence d'appels. L'interface ne fait que renseigner les entrées et afficher la sortie.")
