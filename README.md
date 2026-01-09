#  Agent RAG - Système d'Indexation et Recherche Vectorielle

Un système complet de **Retrieval-Augmented Generation (RAG)** pour indexer, chunker et rechercher dans vos documents en utilisant des embeddings vectoriels et Qdrant.

##  Table des matières

- [Caractéristiques](#caractéristiques)
- [Architecture](#architecture)
- [Installation](#installation)
- [Configuration](#configuration)
- [Utilisation](#utilisation)
- [Structure du projet](#structure-du-projet)
- [Troubleshooting](#troubleshooting)

##  Caractéristiques

###  Acquisition (Indexation)
- **Entrées multiples** : Texte, PDF, DOCX, HTML, CSV, URL
- **Chunking flexible** :
  - Découpe par paragraphe (double saut de ligne)
  - Découpe par taille fixe en mots
- **Détection de langue** automatique
- **Génération d'embeddings** via OpenAI
- **Indexation dans Qdrant** avec métadonnées

###  Exploitation (Recherche)
- **Recherche vectorielle** rapide dans Qdrant
- **Récupération contextuelle** des documents pertinents
- **Génération de réponses** via LLM (OpenAI)
- **Filtrage par langue** (optionnel)
- **Interface Streamlit** intuitive

###  Gestion
- **Interface web** Streamlit pour acquisition et exploitation
- **Base de données vectorielle** Qdrant pour stockage efficace
- **API REST** pour intégration externe

##  Architecture

```
┌─────────────────┐
│   Streamlit     │
│   Interface     │
└────────┬────────┘
         │
    ┌────┴────┐
    │          │
┌───▼──┐   ┌──▼──┐
│ Mode │   │Mode │
│Acqui │   │Expo │
└───┬──┘   └──┬──┘
    │         │
    │    ┌────▼─────────────┐
    │    │  Vector Search   │
    │    │  (Qdrant Client) │
    │    └────┬─────────────┘
    │         │
    └─────┬───┘
          │
      ┌───▼────────┐
      │  Qdrant    │
      │  Database  │
      └────────────┘

Pipeline d'indexation:
Document → Extraction → Nettoyage → Chunking → Embedding → Indexation
```

##  Installation

### Prérequis
- Python 3.11+
- Docker & Docker Compose (pour Qdrant)
- Clé API OpenAI valide

### Étapes

1. **Clonez le repository**
```bash
git clone <repository-url>
cd agent_rag
```

2. **Installez les dépendances**
```bash
pip install poetry
poetry install
```

3. **Configurez l'environnement**
```bash
cp .env.example .env
# Éditez .env avec vos clés API
```

4. **Lancez Qdrant**
```bash
docker-compose up -d qdrant
```

5. **Lancez l'application**
```bash
streamlit run main.py
```

L'application sera accessible à : **http://localhost:8501**

## ⚙️ Configuration

### Variables d'environnement (`.env`)

```env
# Qdrant
QDRANT_HOST=localhost
QDRANT_PORT=6333
QDRANT_COLLECTION=Chunk

# OpenAI
OPENAI_API_KEY=votre_clé_ici
OPENAI_MODEL=gpt-4o-mini-2024-07-18
OPENAI_EMBEDDING_MODEL=text-embedding-3-small

# Google (optionnel)
GOOGLE_TOKEN_PATH=token.json
```

###  Sécurité

- **Ne committez JAMAIS le `.env`** contenant votre clé API
- Utilisez les variables d'environnement système en production
- Régénérez votre clé OpenAI si elle est exposée

##  Utilisation

### Mode Acquisition (Indexation)

1. **Sélectionnez la source** : Texte, PDF, DOCX, HTML, CSV, ou URL
2. **Uploadez ou collez** le contenu
3. **Choisissez la méthode de chunking** :
   - **Paragraphe** : Découpe par double saut de ligne
   - **Taille Fixe** : Découpe en mots (paramétrable)
4. **Cliquez "Nettoyer et prévisualiser"** pour voir les chunks
5. **Cliquez "Indexer dans Qdrant"** pour sauvegarder

### Mode Exploitation (Recherche)

1. **Posez une question** en langage naturel
2. **Ajustez les paramètres** (Top K, Seuil de similarité, Langue)
3. **Obtenez la réponse** avec contexte et sources

##  Structure du projet

```
agent_rag/
├── acquisition/
│   ├── main_acq.py           # Interface Streamlit d'acquisition
│   ├── pipeline_runner.py     # Pipeline de traitement
│   ├── chunking/
│   │   └── splitter.py        # Fonctions de chunking
│   ├── cleaning/
│   │   └── cleaner.py         # Nettoyage de texte
│   ├── extractors/            # Extracteurs de texte
│   │   ├── pdf_extractor.py
│   │   ├── docx_extractor.py
│   │   ├── html_extractor.py
│   │   ├── csv_extractor.py
│   │   └── url_extractor.py
│   ├── indexing/
│   │   └── qdrant_indexer.py  # Client Qdrant
│   ├── metadata/
│   │   └── lang_detect.py     # Détection de langue
│   └── vectorization/
│       └── encoder.py         # Génération d'embeddings
├── exploitation/
│   ├── main_exp.py            # Interface Streamlit d'exploitation
│   ├── retrieval/
│   │   └── vector_search.py   # Recherche vectorielle
│   ├── api/
│   │   └── query_handler.py   # Traitement des requêtes
│   └── llm/
│       └── generator.py       # Génération de réponses
├── config/
│   └── *.yaml                 # Fichiers de configuration
├── main.py                    # Point d'entrée principal
├── pyproject.toml             # Dépendances Poetry
├── docker-compose.yml         # Configuration Docker
└── .env                       # Variables d'environnement (à créer)
```

##  Commandes utiles

```bash
# Lancer l'application
streamlit run main.py

# Lancer Qdrant
docker-compose up -d qdrant

# Voir les logs Qdrant
docker-compose logs -f qdrant

# Arrêter Qdrant
docker-compose down

# Vérifier la collection Qdrant
curl http://localhost:6333/collections/Chunk

# Dashboard Qdrant
# Ouvrez : http://localhost:6333/dashboard
```

##  Troubleshooting

### Erreur: "getaddrinfo failed"
**Cause** : Qdrant_HOST=qdrant (nom conteneur Docker) au lieu de localhost
**Solution** : Changez `QDRANT_HOST=localhost` dans `.env`

### Erreur: "OPENAI_API_KEY missing"
**Cause** : Clé API OpenAI non configurée
**Solution** : 
1. Générez une clé sur https://platform.openai.com/api-keys
2. Ajoutez-la au `.env` : `OPENAI_API_KEY=sk-...`

### Aucun document trouvé après indexation
**Vérifications** :
1. Avez-vous cliqué sur "Indexer dans Qdrant" ?
2. Vérifiez Qdrant : `curl http://localhost:6333/collections/Chunk`
3. Vérifiez les logs Streamlit pour les erreurs

### Indexation lente
- Cela est normal pour les gros documents
- Les embeddings OpenAI prennent ~1-2s par chunk

##  Qdrant Dashboard

Accédez au dashboard visuel de Qdrant :
```
http://localhost:6333/dashboard
```

Vous verrez :
- Nombre de points indexés
- Distribution des scores
- Métadonnées des chunks

##  Contribution

Les contributions sont bienvenues ! Créez une branche pour vos modifications et proposez une PR.

##  Licence

Ce projet est sous licence MIT.

##  Support

Pour les problèmes ou questions, créez une issue sur GitHub.

---

**Fait avec pour la recherche intelligente de documents**
