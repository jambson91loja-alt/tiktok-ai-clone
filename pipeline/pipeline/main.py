import argparse
import os
from dotenv import load_dotenv
from pipeline.script_gen import generate_tiktok_script

load_dotenv()


def main():
    parser = argparse.ArgumentParser(
        description="Gera vídeos para TikTok com clone de voz e sincronia labial."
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

    # Próximos módulos do pipeline:
    # 2/4 audio_path = clone_voice(full_spoken_text, reference_video=args.ref)
    # 3/4 raw_video_path = generate_lipsync(reference_video=args.ref, audio_path=audio_path)
    # 4/4 final_video_path = render_tiktok_format(raw_video_path, audio_path)
    print("Base pronta! Falta ligar os módulos de voz, lip-sync e edição.")


if __name__ == "__main__":
    main()
