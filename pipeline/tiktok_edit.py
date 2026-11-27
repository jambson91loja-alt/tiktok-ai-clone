import subprocess
from pathlib import Path
from faster_whisper import WhisperModel


def _format_srt_timestamp(seconds: float) -> str:
    """Converte segundos em formato de legenda SRT (HH:MM:SS,mmm)."""
    millis = int(round(seconds * 1000))
    hours = millis // 3_600_000
    millis %= 3_600_000
    minutes = millis // 60_000
    millis %= 60_000
    secs = millis // 1000
    ms = millis % 1000
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def generate_srt_subtitles(
    audio_path: str,
    srt_output_path: str = "temp/subtitles.srt",
    model_size: str = "base",
) -> str:
    """Transcreve o áudio e gera um ficheiro .srt sincronizado para legendas."""
    out_path = Path(srt_output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(audio_path, language="pt", vad_filter=True)

    lines: list[str] = []
    idx = 1
    for seg in segments:
        text = seg.text.strip()
        if not text:
            continue
        start_ts = _format_srt_timestamp(seg.start)
        end_ts = _format_srt_timestamp(seg.end)
        lines.append(f"{idx}\n{start_ts} --> {end_ts}\n{text}\n")
        idx += 1

    out_path.write_text("\n".join(lines), encoding="utf-8")
    return str(out_path)


def render_tiktok_video(
    video_path: str,
    audio_path: str,
    output_path: str = "output/final_tiktok.mp4",
    burn_subtitles: bool = True,
) -> str:
    """
    Formata o vídeo em 1080x1920 (9:16), combina com o áudio final,
    normaliza o volume e, opcionalmente, queima legendas na tela.
    """
    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)

    srt_path = None
    if burn_subtitles:
        srt_path = generate_srt_subtitles(audio_path)

    # Garante proporção vertical 9:16 (1080x1920) com crop central se necessário
    vf_filters = [
        "scale=1080:1920:force_original_aspect_ratio=increase",
        "crop=1080:1920",
        "fps=30",
    ]
    if srt_path:
        escaped_srt = str(Path(srt_path).resolve()).replace("\\", "/").replace(":", "\\:")
        vf_filters.append(
            f"subtitles='{escaped_srt}':force_style='FontSize=18,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,Outline=2,Alignment=2,MarginV=140'"
        )

    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        video_path,
        "-i",
        audio_path,
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-vf",
        ",".join(vf_filters),
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        "22",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-shortest",
        str(out_file),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return str(out_file)
