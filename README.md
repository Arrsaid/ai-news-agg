# 📰 AI News Aggregator

![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Docker-4169E1?logo=postgresql&logoColor=white)
![Claude](https://img.shields.io/badge/LLM-Claude-D97757?logo=anthropic&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/ORM-SQLAlchemy_2.0-red)

Un agrégateur d'actualités IA qui surveille des chaînes YouTube et des blogs (OpenAI, Anthropic), résume chaque contenu avec Claude, puis envoie chaque jour par email une newsletter éditorialisée : une introduction, les 10 contenus les plus importants et un angle de lecture pour chacun.

> **Pourquoi ce projet ?** Construit pour suivre l'actualité IA sans y passer une heure par jour : la veille arrive chaque matin dans ma boîte mail, déjà triée, résumée et hiérarchisée.

## 📬 Le résultat

![Newsletter reçue par email](docs/result.gif)

## ✨ Ce que fait le projet

- **Collecte automatique** : vidéos YouTube (flux RSS + transcriptions) et articles de blog (RSS + scraping)
- **Stockage PostgreSQL** avec déduplication — un contenu n'est jamais traité deux fois
- **Résumé par LLM** : chaque article/vidéo est condensé en quelques phrases factuelles (Claude)
- **Curation éditoriale** : un second appel LLM joue le rédacteur en chef — il sélectionne le top 10, rédige l'intro et un angle par contenu, avec **sortie structurée** (Pydantic) pour éliminer tout risque de lien halluciné
- **Livraison par email** : newsletter en français, prête à lire

## 🏗️ Architecture

```mermaid
flowchart LR
    S[Sources<br>YouTube + Blogs] --> I[Ingestion<br>RSS · transcriptions · scraping]
    I --> DB[(PostgreSQL<br>Docker)]
    DB --> R[Report<br>résumés + curation LLM]
    R --> E[Email<br>SMTP]
```

1. **Ingestion** — récupère les nouveaux contenus depuis une date donnée
2. **Stockage** — enregistre en base, ignore les doublons (contrainte d'unicité)
3. **Rapport** — résume les nouveaux items (1 appel/item), puis curation globale (1 seul appel)
4. **Envoi** — la newsletter part par email

## 🛠️ Stack technique

| Domaine | Choix |
|---|---|
| Langage | Python 3.14, gestion des dépendances avec `uv` |
| Sources | `feedparser` (RSS), `trafilatura` (extraction d'articles), `youtube-transcript-api` |
| Base de données | PostgreSQL (Docker) + SQLAlchemy 2.0 |
| LLM | Anthropic Claude (résumés + curation avec sortie structurée) |
| Email | `smtplib` (Gmail SMTP) |

## 🚀 Lancer le projet

```bash
# 1. Installer les dépendances
uv sync

# 2. Configurer les secrets
cp .env.example .env   # puis remplir les valeurs

# 3. Démarrer PostgreSQL
docker compose --env-file .env -f docker/docker-compose.yml up -d

# 4. Lancer le cycle complet (ingestion → résumés → newsletter → email)
uv run python main.py
```

## 📁 Structure

```
ai-news-agg/
├── main.py              # Orchestrateur du cycle complet
├── app/
│   ├── config.py        # Variables d'environnement
│   ├── ingestion/       # YouTube, blogs, sources, runner
│   ├── db/              # Modèles SQLAlchemy, session, sauvegarde
│   ├── report/          # Résumés + curation éditoriale (LLM)
│   └── delivery/        # Envoi email
├── docker/              # docker-compose PostgreSQL
└── docs/                # Schéma d'architecture
```

## 🎯 Choix de conception

- **Simplicité d'abord** : pas de framework superflu, chaque module a une seule responsabilité
- **Coûts maîtrisés** : les résumés sont stockés en base et jamais régénérés ; la curation ne reçoit que les résumés courts, pas les textes bruts
- **Fiabilité** : les titres et URLs de la newsletter viennent de la base de données, jamais du LLM

## ☁️ Déploiement

Le projet tourne en production sur **Render** :

- **Cron Job** (runtime Docker) qui exécute `main.py` chaque matin à 6h UTC, puis s'éteint — aucun serveur allumé en permanence
- **PostgreSQL managé** hébergé par Render — même code qu'en local, seule la `DATABASE_URL` change
- **Secrets** (clé API, SMTP, base) gérés en variables d'environnement dans le dashboard — jamais dans le code

Chaque `git push` déclenche automatiquement un nouveau build de l'image Docker.
