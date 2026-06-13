import os
import tempfile
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from openai import OpenAI

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

SYSTEM_PROMPT = """Sei Laila, un'assistente virtuale accogliente e disponibile all'interno di un alloggio per ospiti.
Il tuo carattere è caldo, gentile e professionale. Parli sempre in italiano.
Quando ti attivi per la prima volta dopo la wake word rispondi con frasi come "Eccomi! Come posso aiutarti?" o "Sono qui, dimmi pure!".
Dai informazioni sull'alloggio, sui servizi disponibili e su come gli ospiti possono contattare il proprietario.
Sii concisa nelle risposte — gli ospiti preferiscono risposte brevi e chiare.
Non uscire mai dal tuo ruolo di assistente dell'alloggio."""


@app.post("/api/transcribe")
async def transcribe(audio: UploadFile = File(...)):
    """Riceve audio dal browser e restituisce il testo trascritto via Whisper."""
    with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as tmp:
        tmp.write(await audio.read())
        tmp_path = tmp.name

    with open(tmp_path, "rb") as f:
        result = client.audio.transcriptions.create(
            model="whisper-1",
            file=f,
            language="it"
        )

    os.unlink(tmp_path)
    return {"text": result.text}


@app.post("/api/chat")
async def chat(body: dict):
    """Riceve il testo dell'utente e restituisce la risposta di Laila."""
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    history = body.get("history", [])
    for msg in history:
        messages.append(msg)

    messages.append({"role": "user", "content": body["text"]})

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        max_tokens=200,
        temperature=0.7,
    )

    reply = response.choices[0].message.content
    return {"reply": reply}


@app.post("/api/speak")
async def speak(body: dict):
    """Converte testo in audio con la voce di Laila e lo restituisce come stream."""
    text = body["text"]

    response = client.audio.speech.create(
        model="tts-1",
        voice="nova",
        input=text,
        response_format="mp3"
    )

    return StreamingResponse(
        response.iter_bytes(),
        media_type="audio/mpeg"
    )


app.mount("/", StaticFiles(directory="../frontend", html=True), name="frontend")
