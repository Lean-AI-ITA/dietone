import os
import tempfile
from http.server import BaseHTTPRequestHandler
from openai import OpenAI

client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        import cgi
        content_type = self.headers.get("Content-Type", "")
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)

        # Estrai il boundary e il file audio dal multipart
        ctype, pdict = cgi.parse_header(content_type)
        pdict["boundary"] = pdict["boundary"].encode()
        pdict["CONTENT-LENGTH"] = length

        import io
        fields = cgi.parse_multipart(io.BytesIO(body), pdict)
        audio_data = fields.get("audio", [b""])[0]

        with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as tmp:
            tmp.write(audio_data)
            tmp_path = tmp.name

        try:
            with open(tmp_path, "rb") as f:
                result = client.audio.transcriptions.create(
                    model="whisper-1",
                    file=f,
                    language="it"
                )
            text = result.text
        except Exception as e:
            text = ""
        finally:
            os.unlink(tmp_path)

        import json
        response = json.dumps({"text": text}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(response)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
