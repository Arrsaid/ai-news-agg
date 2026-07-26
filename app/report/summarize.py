import anthropic
from pydantic import BaseModel

from app import config

MODEL = "claude-sonnet-5"
MAX_TOKENS = 1024
MAX_INPUT_CHARS = 12000

CURATOR_MODEL = "claude-sonnet-5"
CURATOR_MAX_TOKENS = 4096
MAX_SELECTION = 10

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

CURATOR_SYSTEM = f"""\
Tu es le rédacteur en chef d'une newsletter quotidienne sur l'actualité de
l'intelligence artificielle, destinée à un lecteur technique.

On te fournit une liste numérotée de contenus (articles et vidéos), chacun avec
un titre et un résumé. Ton travail :

1. Sélectionne les contenus les plus importants, au maximum {MAX_SELECTION}.
   Priorise les nouveautés concrètes (nouveaux modèles, versions, chiffres,
   avancées techniques, décisions marquantes). Écarte le contenu redondant,
   purement promotionnel ou anecdotique.
2. Classe la sélection du plus important au moins important.
3. Rédige une introduction courte (2 à 3 phrases) en français, sur un ton
   chaleureux et humain, comme si tu t'adressais directement au lecteur. Elle
   donne le ton du jour et met en avant le fil conducteur de l'actualité, sans
   tomber dans les formules toutes faites. N'inclus pas de salutation
   ("Bonjour"), elle est ajoutée séparément.
4. Pour chaque contenu retenu, rédige un angle éditorial neuf en français
   (2 à 3 phrases) : pas une simple copie du résumé, mais ce qu'il faut retenir
   et pourquoi cela compte.

Règles :
- Réfère-toi à chaque contenu par son numéro (le champ "index").
- N'invente aucun fait, chiffre ou nom qui ne figure pas dans les résumés.
- Reste factuel et direct, sans formule marketing.
"""

client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)


class Pick(BaseModel):
    index: int
    angle: str


class Newsletter(BaseModel):
    intro: str
    picks: list[Pick]


def summarize(title: str, text: str) -> str:
    prompt = f"Titre : {title}\n\nContenu :\n{text[:MAX_INPUT_CHARS]}"
    response = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=SYSTEM,
        messages=[{"role": "user", "content": prompt}],
    )
    return next(block.text for block in response.content if block.type == "text")


def curate(items) -> Newsletter:
    listing = "\n\n".join(
        f"[{i}] ({item.source}) {item.title}\n{item.summary}"
        for i, item in enumerate(items)
    )
    prompt = f"Voici les {len(items)} contenus du jour :\n\n{listing}"
    response = client.messages.parse(
        model=CURATOR_MODEL,
        max_tokens=CURATOR_MAX_TOKENS,
        system=CURATOR_SYSTEM,
        messages=[{"role": "user", "content": prompt}],
        output_format=Newsletter,
    )
    return next(
        block.parsed_output for block in response.content if block.type == "text"
    )


if __name__ == "__main__":
    title = "Introducing Claude Opus 5"
    text = (
        "Claude Opus 5 is available today. It is a thoughtful and proactive "
        "model that comes close to the frontier intelligence of larger models "
        "while being faster and cheaper. It improves on coding, agentic tasks, "
        "and long-horizon reasoning."
    )
    print(summarize(title, text))
