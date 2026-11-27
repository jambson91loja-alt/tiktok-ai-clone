import os
import subprocess
from pathlib import Path
import requests


def extract_reference_audio(video_path: str, output_wav: str = "temp/ref_voice.wav") -> str:
    """Extrai o áudio limpo (WAV mono 24kHz) do vídeo de referência usando FFmpeg."""
    out_path = Path(output_wav)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        video_path,
        "-vn",
        "-ac",
        "1",
        "-ar",
        "24000",
        str(out_path),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return str(out_path)


def clone_voice_elevenlabs(
    text: str,
    ref_audio_path: str,
    output_audio_path: str = "temp/cloned_voice.mp3",
) -> str:
    """
    Exemplo de clonagem de voz via API (ElevenLabs).
    Se já tiveres um VOICE_ID fixo no .env, podes usar o endpoint de TTS diretamente.
    """
    api_key = os.getenv("VOICE_API_KEY")
    if not api_key:
        raise ValueError("VOICE_API_KEY não definida no ficheiro .env.")

    voice_id = os.getenv("ELEVENLABS_VOICE_ID")
    out_path = Path(output_audio_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if not voice_id:
        # Cria uma voz clonada instantânea a partir do áudio de referência
        add_url = "https://api.elevenlabs.io/v1/voices/add"
        with open(ref_audio_path, "rb") as audio_file:
            files = {"files": ("ref_voice.wav", audio_file, "audio/wav")}
            data = {"name": "TikTokCloneVoice"}
            headers = {"xi-api-key": api_key}
            resp = requests.post(add_url, headers=headers, data=data, files=files, timeout=60)
            resp.raise_for_status()
            voice_id = resp.json()["voice_id"]

    tts_url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    headers = {
        "xi-api-key": api_key,
        "Content-Type": "application/json",
    }
    payload = {
        "text": text,
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": 0.45,
            "similarity_boost": 0.80,
            "style": 0.25,
            "use_speaker_boost": True,
        },
    }

    response = requests.post(tts_url, headers=headers, json=payload, timeout=120)
    response.raise_for_status()

    with open(out_path, "wb") as f:
        f.write(response.content)

    return str(out_path)


def clone_voice(
    text: str,
    reference_video: str,
    output_audio_path: str = "temp/cloned_voice.mp3",
) -> str:
    """Ponto de entrada único do módulo de clonagem de voz."""
    provider = os.getenv("VOICE_PROVIDER", "elevenlabs").lower()
    ref_audio = extract_reference_audio(reference_video)

    if provider == "elevenlabs":
        return clone_voice_elevenlabs(
            text=text,
            ref_audio_path=ref_audio,
            output_audio_path=output_audio_path,
        )

    raise ValueError(
        f"Fornecedor de voz '{provider}' ainda não suportado. Usa 'elevenlabs' ou adiciona outro motor em pipeline/voice_clone.py."
    )
