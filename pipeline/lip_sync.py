import os
import time
from pathlib import Path
import requests


def generate_lipsync_sync_labs(
    reference_video: str,
    audio_path: str,
    output_video_path: str = "temp/lipsync_raw.mp4",
) -> str:
    """
    Gera o vídeo com sincronia labial usando API (ex: Sync Labs / Fal.ai).
    Recebe o vídeo base (reference.mp4) e o áudio clonado, e baixa o vídeo sincronizado.
    """
    api_key = os.getenv("VIDEO_API_KEY")
    if not api_key:
        raise ValueError("VIDEO_API_KEY não definida no arquivo .env.")

    out_path = Path(output_video_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # Endpoint padrão da Sync Labs v2 (aceita URLs públicas ou upload prévio)
    # Caso use Fal.ai (LatentSync / MuseTalk), basta apontar para a URL do modelo desejado.
    api_url = os.getenv("VIDEO_API_URL", "https://api.sync.so/v2/generate")
    headers = {
        "x-api-key": api_key,
    }

    with open(reference_video, "rb") as vid_file, open(audio_path, "rb") as aud_file:
        files = {
            "video": ("reference.mp4", vid_file, "video/mp4"),
            "audio": ("cloned_voice.mp3", aud_file, "audio/mpeg"),
        }
        data = {
            "model": os.getenv("LIPSYNC_MODEL", "lipsync-2"),
            "sync_mode": "loop",  # Faz loop suave no vídeo base caso o áudio seja mais longo
        }

        response = requests.post(api_url, headers=headers, files=files, data=data, timeout=120)
        response.raise_for_status()
        job = response.json()

    job_id = job.get("id")
    if not job_id:
        raise RuntimeError(f"Resposta inesperada da API de vídeo: {job}")

    # Aguarda o processamento do vídeo (polling)
    status_url = f"{api_url}/{job_id}"
    while True:
        status_resp = requests.get(status_url, headers=headers, timeout=30)
        status_resp.raise_for_status()
        status_data = status_resp.json()
        state = status_data.get("status", "").upper()

        if state == "COMPLETED":
            result_url = status_data.get("outputUrl") or status_data.get("output_url")
            if not result_url:
                raise RuntimeError("Job concluído, mas nenhuma URL de vídeo foi retornada.")
            video_bytes = requests.get(result_url, timeout=180).content
            with open(out_path, "wb") as f:
                f.write(video_bytes)
            return str(out_path)

        if state in {"FAILED", "REJECTED", "CANCELED"}:
            raise RuntimeError(f"Falha ao gerar lip-sync: {status_data}")

        time.sleep(5)


def generate_lipsync(
    reference_video: str,
    audio_path: str,
    output_video_path: str = "temp/lipsync_raw.mp4",
) -> str:
    """Ponto de entrada único do módulo de sincronia labial."""
    provider = os.getenv("VIDEO_PROVIDER", "synclabs").lower()

    if provider == "synclabs":
        return generate_lipsync_sync_labs(
            reference_video=reference_video,
            audio_path=audio_path,
            output_video_path=output_video_path,
        )

    raise ValueError(
        f"Provedor de vídeo '{provider}' não suportado. Configure 'synclabs' no .env."
    )
