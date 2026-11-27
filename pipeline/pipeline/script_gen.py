import os
from openai import OpenAI
from pydantic import BaseModel


class TikTokScript(BaseModel):
    hook: str
    body_segments: list[str]
    cta: str
    estimated_seconds: int


def generate_tiktok_script(
    topic_or_raw_text: str, mode: str = "idea", duration_sec: int = 35
) -> TikTokScript:
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    system_prompt = (
        "És um argumentista especialista em vídeos curtos para TikTok. "
        "Escreve exatamente como um criador fala de forma natural em frente à câmara: "
        "frases curtas, diretas, sem formalidade excessiva, usando pontuação e pausas naturais "
        "(vírgulas e reticências) para guiar a entoação da voz. "
        "Evita palavras difíceis de pronunciar ou siglas sem explicação. "
        "Os primeiros 3 segundos (hook) têm de prender a atenção de imediato."
    )

    user_prompt = (
        f"Modo: {mode} ('idea' = criar do zero; 'polish' = adaptar texto pronto para fala natural).\n"
        f"Duração alvo: ~{duration_sec} segundos.\n"
        f"Entrada:\n{topic_or_raw_text}"
    )

    response = client.beta.chat.completions.parse(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        response_format=TikTokScript,
    )
    return response.choices[0].message.parsed
