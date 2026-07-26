import anthropic

from app import config

MODEL = "claude-sonnet-5"
MAX_TOKENS = 1024
MAX_INPUT_CHARS = 12000

SYSTEM = """\
Tu es un analyste spécialisé dans l'actualité de l'intelligence artificielle.
On te fournit un contenu unique : soit un article de blog, soit la transcription
d'une vidéo YouTube. Produis un résumé dense et factuel, en français.

Règles :
- 3 à 4 phrases, environ 80 mots maximum.
- Va droit au but : aucune introduction ("Cet article présente…"), aucune
  conclusion, aucune formule marketing.
- Concentre-toi sur l'essentiel : ce qui est nouveau, qui est concerné, les
  chiffres, versions et noms de modèles clés, et pourquoi cela compte.
- Reste neutre et factuel. N'invente rien qui ne figure pas dans le texte.
- Pour une transcription : ignore les digressions, les appels à s'abonner et
  toute promotion ; ne garde que le contenu informatif.
- Écris pour un lecteur technique déjà familier du domaine de l'IA.
"""

client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)


def summarize(title: str, text: str) -> str:
    prompt = f"Titre : {title}\n\nContenu :\n{text[:MAX_INPUT_CHARS]}"
    response = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=SYSTEM,
        messages=[{"role": "user", "content": prompt}],
    )
    return next(block.text for block in response.content if block.type == "text")


if __name__ == "__main__":
    title = "Introducing Claude Opus 5"
    text = (
        "Claude Opus 5 is available today. It is a thoughtful and proactive "
        "model that comes close to the frontier intelligence of larger models "
        "while being faster and cheaper. It improves on coding, agentic tasks, "
        "and long-horizon reasoning."
    )
    print(summarize(title, text))
