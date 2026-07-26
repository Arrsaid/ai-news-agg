# Architecture — ai-news-agg

Récupérer l'actu IA depuis des **chaînes YouTube** et des **blogs**, la stocker
en base, la **résumer avec un LLM** (Anthropic), puis l'envoyer par **email**.
Le tout déclenché automatiquement toutes les 24h.

## Schéma

```mermaid
flowchart LR
    subgraph Sources
        YT[YouTube<br/>flux RSS]
        BL[Blogs<br/>RSS + scraping]
    end

    subgraph Ingestion [Ingestion · app/ingestion]
        RUN[runner.py<br/>récupère + normalise]
    end

    DB[(PostgreSQL<br/>table items)]

    subgraph Report [Rapport · app/report]
        SUM[résumé LLM<br/>Anthropic]
    end

    MAIL[📧 Email]

    YT & BL --> RUN --> DB --> SUM --> MAIL
    SCHED[scheduler · 24h] -.déclenche.-> RUN
```

## Flux

1. **Ingestion** — pour une fenêtre de temps, on récupère les vidéos (+ transcripts)
   et les articles (+ texte), qu'on transforme en un objet commun `Item`.
2. **Stockage** — chaque `Item` est enregistré dans PostgreSQL ; les doublons
   sont ignorés grâce à `external_id` (unique).
3. **Rapport** — on sélectionne les items récents, on les résume via Anthropic,
   puis on assemble le rapport. *(à venir)*
4. **Email** — le rapport est envoyé par email. *(à venir)*
5. **Scheduler** — un planificateur relance ce cycle toutes les 24h. *(à venir)*

## Structure

```
main.py                  # point d'entrée : ingest + stockage
docker/                  # conteneur PostgreSQL (port 5433)
app/
├── config.py            # lit .env (DATABASE_URL, clés)
├── db/                  # models, connexion, stockage (déduplication)
├── ingestion/           # sources, youtube, blog, runner
├── report/              # résumé LLM + rapport   (à venir)
└── delivery/            # envoi email            (à venir)
```

## Stack

Python 3.14 · PostgreSQL (Docker) · SQLAlchemy · feedparser · trafilatura ·
youtube-transcript-api · anthropic · APScheduler
```
