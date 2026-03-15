# Django Backend - DnD Crossroad Keeper

Backend Django 6.0.2 con API REST per gestire le campagne di Dungeons & Dragons.

## Setup con Docker (Consigliato)

Il modo più semplice per avviare il backend è utilizzare Docker:

```bash
# Dalla cartella principale del progetto
# First, set your OpenRouter API key in .env file
docker compose up --build
```

**Required Environment Variables**:
```bash
# In .env file or docker-compose.yml
OPENROUTER_API_KEY=your-api-key-here  # Get from https://openrouter.ai
OPENROUTER_MODEL=openai/gpt-4o-mini   # Optional, default value
```

Il backend sarà disponibile su `http://localhost:18080/api/`

### Comandi Docker utili

```bash
# Avvia i servizi in background
docker compose up -d

# Ferma i servizi
docker compose down

# Visualizza i log
docker compose logs -f backend

# Esegui comandi Django nel container
docker compose exec backend python manage.py createsuperuser
docker compose exec backend python manage.py makemigrations
docker compose exec backend python manage.py migrate

# Accedi alla shell Django
docker compose exec backend python manage.py shell
```

## Setup Locale (senza Docker)

1. Crea un ambiente virtuale:
```powershell
python -m venv venv
.\venv\Scripts\activate
```

2. Installa le dipendenze:
```powershell
pip install -r requirements.txt
```

3. Esegui le migrazioni:
```powershell
python manage.py makemigrations
python manage.py migrate
```

4. Crea un superuser (opzionale):
```powershell
python manage.py createsuperuser
```

5. Avvia il server:
```powershell
python manage.py runserver
```

## API Endpoints

Tutte le API sono accessibili sotto il percorso `/api/`

### Authentication

**Get Auth Token**: `POST /api/auth/token/`
```json
{
  "username": "admin",
  "password": "admin123"
}
```
Response:
```json
{
  "token": "your-auth-token-here"
}
```

Use the token in subsequent requests:
```
Authorization: Token your-auth-token-here
```

## Structure

```
backend/
├── manage.py
├── requirements.txt
├── Dockerfile              # Docker configuration
├── .dockerignore
├── config/                 # Progetto principale
│   ├── __init__.py
│   ├── settings.py       # Configurazioni
│   ├── urls.py           # URL routing principale
│   ├── wsgi.py
│   └── asgi.py
└── campaigns/            # App per gestire le campagne
    ├── __init__.py
    ├── admin.py          # Admin interface
    ├── apps.py
    ├── models.py         # Modello Campaign
    ├── serializers.py    # Serializer per API
    ├── views.py          # ViewSet per API REST
    └── urls.py           # URL routing dell'app
```
