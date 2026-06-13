import os
import json
from http.server import BaseHTTPRequestHandler
from openai import OpenAI

client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

SYSTEM_PROMPT = """Sei Laila, un'assistente virtuale accogliente e disponibile all'interno di un alloggio per ospiti.
Il tuo carattere è caldo, gentile e professionale. Parli sempre in italiano.
Quando ti attivi per la prima volta dopo la wake word rispondi con frasi come "Eccomi! Come posso aiutarti?" o "Sono qui, dimmi pure!".
Dai informazioni sull'alloggio, sui servizi disponibili e su come gli ospiti possono contattare il proprietario.
Sii concisa nelle risposte — gli ospiti preferiscono risposte brevi e chiare.
Non uscire mai dal tuo ruolo di assistente dell'alloggio."""


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length))

        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        for msg in body.get("history", []):
            messages.append(msg)
        messages.append({"role": "user", "content": body["text"]})

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            max_tokens=200,
            temperature=0.7,
        )

        reply = response.choices[0].message.content
        data = json.dumps({"reply": reply}).encode()

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
