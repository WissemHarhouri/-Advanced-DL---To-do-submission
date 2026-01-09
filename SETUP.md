# 🚀 Guide de Déploiement - Agent RAG

## Déploiement Local

### 1. Préparation de l'environnement

```bash
# Clonez le repository
git clone <your-repo-url>
cd agent_rag

# Créez un environnement virtuel
python -m venv venv

# Activez-le
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

# Installez Poetry
pip install poetry

# Installez les dépendances
poetry install
```

### 2. Configuration

```bash
# Copiez le fichier d'exemple
cp .env.example .env

# Éditez .env avec vos clés
# - OPENAI_API_KEY : Générez depuis https://platform.openai.com/api-keys
# - QDRANT_HOST : localhost (pour développement local)
```

### 3. Lancez les services

**Terminal 1 - Qdrant** :
```bash
docker-compose up qdrant
```

**Terminal 2 - Application** :
```bash
poetry run streamlit run main.py
```

L'app est accessible à : **http://localhost:8501**

## Déploiement Docker Complet

### Avec Docker Compose

```bash
# Lancez tout d'un coup
docker-compose up

# L'app sera à http://localhost:8501
# Qdrant sera à http://localhost:6333
```

## Déploiement en Production

### Recommandations

1. **Sécurité**
   - Utilisez un gestionnaire de secrets (AWS Secrets Manager, Azure Key Vault, etc.)
   - Ne stockez JAMAIS `.env` en production
   - Utilisez des variables d'environnement

2. **Performance**
   - Utilisez un reverse proxy (Nginx)
   - Configurez CORS si nécessaire
   - Mettez en cache les résultats fréquents

3. **Monitoring**
   - Loguez les requêtes
   - Surveillez l'utilisation des tokens OpenAI
   - Alertes sur les erreurs

### Exemple : Déploiement Heroku

```bash
# Créez une app Heroku
heroku create your-rag-app

# Configurez les variables
heroku config:set OPENAI_API_KEY=sk-...
heroku config:set QDRANT_HOST=your-qdrant-host
heroku config:set QDRANT_PORT=6333

# Deployez
git push heroku main
```

### Exemple : Déploiement AWS

1. Créez une EC2 instance
2. Installez Docker
3. Clonez le repo et configurez `.env`
4. Lancez `docker-compose up -d`
5. Configurez Load Balancer et SecurityGroup

## Vérification du déploiement

```bash
# Vérifiez Qdrant
curl http://your-host:6333/collections

# Vérifiez Streamlit
curl http://your-host:8501

# Vérifiez les logs
docker-compose logs -f
```

## Troubleshooting

### Port 8501 déjà utilisé
```bash
streamlit run main.py --server.port 8502
```

### Qdrant ne démarre pas
```bash
# Vérifiez les logs
docker-compose logs qdrant

# Nettoyz les données
docker-compose down -v
docker-compose up qdrant
```

### OpenAI API rate limit
- Attendez 1 minute avant la prochaine requête
- Upgrader votre compte OpenAI pour plus de tokens
- Implémenter une file d'attente de requêtes

---

**Questions ?** Créez une issue sur GitHub
