# Fabrick Voice Agent

Sistema FastAPI para confirmar tareas en español antes de iniciar trabajos largos o modificaciones de código.

Regla principal:

Antes de empezar una tarea, el sistema debe responder:

> Ok, Eduardo. Recibí la tarea. Primero te aviso por voz y ahora empiezo a trabajar en el código.

Luego genera audio, guarda log en Obsidian y recién después deja la tarea lista para comenzar.

## Estructura

```text
voice_agent/
├── main.py
├── requirements.txt
├── config.py
├── services/
│   ├── tts_service.py
│   ├── task_service.py
│   └── obsidian_service.py
├── storage/
│   ├── audio/
│   └── logs/
└── README.md
```

## Instalación

Desde el workspace:

```sh
cd /sdcard/Documents/Fabrick/Fabrick-Hermes/voice_agent
python -m pip install -r requirements.txt
```

Si pyttsx3 falla en Android, usa gTTS o OpenAI TTS.

Para OpenAI TTS:

```sh
export OPENAI_API_KEY='TU_API_KEY_VALIDA'
export VOICE_AGENT_TTS_PROVIDER=openai
```

También puedes dejar `VOICE_AGENT_TTS_PROVIDER=auto` para intentar pyttsx3, luego gTTS y luego OpenAI.

## Iniciar FastAPI

```sh
cd /sdcard/Documents/Fabrick/Fabrick-Hermes/voice_agent
python -m uvicorn main:app --host 127.0.0.1 --port 8008
```

## Probar salud

```sh
curl http://127.0.0.1:8008/health
```

## Probar /speak

```sh
curl -X POST http://127.0.0.1:8008/speak \
  -H 'Content-Type: application/json' \
  -d '{"text":"Hola Eduardo, esta es una prueba de voz del agente Fabrick."}'
```

Respuesta esperada:

```json
{
  "ok": true,
  "audio_path": "ruta_del_audio",
  "message": "Hola Eduardo, esta es una prueba de voz del agente Fabrick."
}
```

## Probar /task/start

```sh
curl -X POST http://127.0.0.1:8008/task/start \
  -H 'Content-Type: application/json' \
  -d '{"task":"Crear un módulo Python de ejemplo dentro del workspace."}'
```

Primero genera la confirmación por texto, luego audio, luego log en Obsidian.

## Logs en Obsidian

- JSONL: `/sdcard/Documents/Fabrick/Fabrick-Hermes/08_logs/voice_agent/voice_agent.jsonl`
- Notas por tarea: `/sdcard/Documents/Fabrick/Fabrick-Hermes/08_logs/voice_agent/task-start-*.md`
- Audios: `/sdcard/Documents/Fabrick/Fabrick-Hermes/voice_agent/storage/audio/`

## Conexión con Telegram

El bridge Telegram puede llamar este endpoint antes de encolar una tarea larga:

```python
import json
import urllib.request

payload = json.dumps({"task": texto_recibido}).encode("utf-8")
req = urllib.request.Request(
    "http://127.0.0.1:8008/task/start",
    data=payload,
    headers={"Content-Type": "application/json"},
)
with urllib.request.urlopen(req, timeout=30) as r:
    confirmation = json.loads(r.read().decode("utf-8"))
```

Luego Telegram puede enviar `confirmation["message"]` por texto y, si `confirmation["audio"]["audio_path"]` existe, subir ese archivo con `sendVoice` o `sendAudio`.

## Seguridad

- No modifica `.bashrc`, `.profile`, archivos del sistema ni credenciales.
- Todas las escrituras se validan dentro del workspace autorizado.
- Las claves OpenAI deben llegar por variable de entorno `OPENAI_API_KEY`.
