# TikTok AI Clone

Pipeline modular em Python para gerar vídeos verticais (9:16) para TikTok com voz clonada, sincronia labial (lip-sync) e legendas dinâmicas a partir de um vídeo de referência.

## Estrutura
- `pipeline/script_gen.py`: gera ou adapta roteiros naturais para TikTok.
- `pipeline/voice_clone.py`: clona a voz do vídeo de referência.
- `pipeline/lip_sync.py`: sincroniza boca e expressões com o áudio gerado.
- `pipeline/tiktok_edit.py`: formata em 9:16, aplica cortes/zoom e adiciona legendas.
- `main.py`: orquestrador do fluxo.
