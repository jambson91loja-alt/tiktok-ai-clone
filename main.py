import argparse
import os
from dotenv import load_dotenv
from pipeline.script_gen import generate_tiktok_script
from pipeline.voice_clone import clone_voice
from pipeline.lip_sync import generate_lipsync
from pipeline.tiktok_edit import render_tiktok_video

load_dotenv()


def main():
    parser = argparse.ArgumentParser(
        description="Gera vídeos para TikTok com clone de voz, sincronia labial e legendas."
    )
    parser.add_argument(
        "--input", required=True, help="Tema/ideia ou texto pronto entre aspas"
    )
    parser.add_argument(
        "--mode",
        choices=["idea", "polish"],
        default="idea",
        help="Criar a partir de uma ideia ou lapidar um texto",
    )
    parser.add_argument(
        "--ref", default="assets/reference.mp4", help="Caminho para o vídeo de referência"
    )
    parser.add_argument(
        "--duration", type=int, default=35, help="Duração aproximada em segundos"
    )
    parser.add_argument(
        "--output", default="output/final_tiktok.mp4", help="Caminho do vídeo final"
    )
    parser.add_argument(
        "--no-subs", action="store_true", help="Desativa legendas queimadas no vídeo"
    )
    args = parser.parse_args()

    if not os.path.exists(args.ref):
        raise FileNotFoundError(f"Vídeo de referência não encontrado em: {args.ref}")

    print("1/4 A gerar roteiro otimizado para fala natural no TikTok...")
    script = generate_tiktok_script(
        args.input, mode=args.mode, duration_sec=args.duration
    )
    full_spoken_text = (
        f"{script.hook} ... {' '.join(script.body_segments)} ... {script.cta}"
    )
    print(f"\n--- Roteiro Gerado (~{script.estimated_seconds}s) ---\n{full_spoken_text}\n")

    print("2/4 A clonar voz a partir do vídeo de referência...")
    audio_path = clone_voice(
        text=full_spoken_text,
        reference_video=args.ref,
        output_audio_path="temp/cloned_voice.mp3",
    )

    print("3/4 A gerar vídeo com sincronia labial...")
    raw_video_path = generate_lipsync(
        reference_video=args.ref,
        audio_path=audio_path,
        output_video_path="temp/lipsync_raw.mp4",
    )

    print("4/4 A formatar em 9:16 e adicionar legendas...")
    final_video_path = render_tiktok_video(
        video_path=raw_video_path,
        audio_path=audio_path,
        output_path=args.output,
        burn_subtitles=not args.no_subs,
    )

    print(f"\nConcluído! Vídeo final guardado em: {final_video_path}")


if __name__ == "__main__":
    main()
