"""Configuración central del Voice Agent Fabrick.

Todas las rutas se mantienen dentro del workspace autorizado de Obsidian.
No se escriben archivos protegidos del sistema ni credenciales fuera del workspace.
"""
from __future__ import annotations

import os
from pathlib import Path

WORKSPACE_ROOT = Path(os.getenv("FABRICK_WORKSPACE", "/sdcard/Documents/Fabrick/Fabrick-Hermes")).resolve()
APP_ROOT = WORKSPACE_ROOT / "voice_agent"
AUDIO_DIR = APP_ROOT / "storage" / "audio"
LOG_DIR = APP_ROOT / "storage" / "logs"
OBSIDIAN_LOG_DIR = WORKSPACE_ROOT / "08_logs" / "voice_agent"
OBSIDIAN_DECISIONS_DIR = WORKSPACE_ROOT / "01_memoria" / "decisiones"

DEFAULT_CONFIRMATION = (
    "Ok, Eduardo. Recibí la tarea. Primero te aviso por voz y ahora empiezo a trabajar en el código."
)

# Orden de preferencia. En Android, pyttsx3 puede fallar por falta de motor nativo.
# gTTS requiere internet. OpenAI requiere OPENAI_API_KEY.
TTS_PROVIDER = os.getenv("VOICE_AGENT_TTS_PROVIDER", "auto").lower()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_TTS_MODEL = os.getenv("OPENAI_TTS_MODEL", "tts-1")
OPENAI_TTS_VOICE = os.getenv("OPENAI_TTS_VOICE", "alloy")


def ensure_directories() -> None:
    """Crea únicamente carpetas internas autorizadas."""
    for path in (AUDIO_DIR, LOG_DIR, OBSIDIAN_LOG_DIR, OBSIDIAN_DECISIONS_DIR):
        path.mkdir(parents=True, exist_ok=True)


def assert_inside_workspace(path: Path) -> Path:
    """Evita escritura fuera del workspace autorizado."""
    resolved = path.resolve()
    workspace = WORKSPACE_ROOT.resolve()
    if workspace not in resolved.parents and resolved != workspace:
        raise ValueError(f"Ruta fuera del workspace autorizado: {resolved}")
    return resolved
