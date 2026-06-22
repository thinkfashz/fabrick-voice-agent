"""Servicio de registro en Obsidian para Fabrick Voice Agent."""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from config import LOG_DIR, OBSIDIAN_LOG_DIR, assert_inside_workspace


class ObsidianService:
    """Guarda eventos en JSONL y Markdown dentro del workspace autorizado."""

    def __init__(self) -> None:
        self.local_log_dir = assert_inside_workspace(LOG_DIR)
        self.obsidian_log_dir = assert_inside_workspace(OBSIDIAN_LOG_DIR)
        self.local_log_dir.mkdir(parents=True, exist_ok=True)
        self.obsidian_log_dir.mkdir(parents=True, exist_ok=True)

    def log_event(self, event: str, data: dict[str, Any]) -> Path:
        payload = {
            "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
            "event": event,
            "data": data,
        }
        log_path = assert_inside_workspace(self.obsidian_log_dir / "voice_agent.jsonl")
        with log_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(payload, ensure_ascii=False) + "\n")
        return log_path

    def write_task_note(self, task_text: str, confirmation: str, audio_path: str | None) -> Path:
        stamp = time.strftime("%Y-%m-%d_%H-%M-%S")
        note_path = assert_inside_workspace(self.obsidian_log_dir / f"task-start-{stamp}.md")
        note_path.write_text(
            "# Inicio de tarea con confirmación de voz\n\n"
            f"Fecha: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            "## Confirmación previa\n\n"
            f"{confirmation}\n\n"
            "## Audio\n\n"
            f"{audio_path or 'No se pudo generar audio con los motores disponibles.'}\n\n"
            "## Tarea recibida\n\n"
            f"{task_text}\n",
            encoding="utf-8",
        )
        return note_path
