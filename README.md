# Fase 7 - Aplicación Web MongoDB (Flask)

## Requisitos
- Python 3.10+
- MongoDB local (Compass) o MongoDB Atlas

## Instalación (Windows / macOS / Linux)
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

## Variables de entorno
Copia `.env.example` a `.env` y edita:
- MONGODB_URI
- MONGODB_DB
- FLASK_SECRET_KEY

## Ejecutar
```bash
python app.py
```
Abrir: http://127.0.0.1:5000
