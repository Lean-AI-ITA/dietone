# Laila — Assistente Virtuale per Alloggi

## Avvio rapido

```bash
cd laila/backend
pip install -r requirements.txt

export OPENAI_API_KEY=sk-proj-...
uvicorn main:app --host 0.0.0.0 --port 8000
```

Apri il browser su `http://localhost:8000`

## Utilizzo

- L'avatar è in modalità **idle** con occhi animati
- Pronuncia **"Laila"** per attivarla
- Fai la tua domanda (5 secondi di ascolto)
- Laila risponde a voce

## Struttura

```
laila/
├── backend/
│   ├── main.py          # FastAPI: /api/transcribe, /api/chat, /api/speak
│   └── requirements.txt
└── frontend/
    └── index.html       # Avatar + wake word + UI
```
