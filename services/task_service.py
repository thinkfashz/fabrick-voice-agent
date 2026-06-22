"""Servicio de tareas con regla de aviso previo.

La regla principal es estricta: antes de iniciar una tarea larga o modificación,
se genera texto de confirmación, audio y log. Luego se marca la tarea como lista
para comenzar. Este servicio no ejecuta código peligroso ni toca archivos protegidos.
"""
from __future__ import annotations

from dataclasses import asdict
from typing import Any

from config import DEFAULT_CONFIRMATION
from services.obsidian_service import ObsidianService
from services.tts_service import TTSService


class TaskService:
    """Coordina confirmación por texto/voz y registro antes de empezar."""

    def __init__(self, tts_service: TTSService, obsidian_service: ObsidianService) -> None:
        self.tts = tts_service
        self.obsidian = obsidian_service

    def start_task(self, task_text: str) -> dict[str, Any]:
        task_text = (task_text or "").strip()
        confirmation = DEFAULT_CONFIRMATION

        # Paso 1: respuesta corta en español.
        # Paso 2: audio con el mismo texto.
        audio = self.tts.speak(confirmation)

        # Paso 3: log en Obsidian antes de empezar cualquier trabajo real.
        log_path = self.obsidian.log_event(
            "task_start_confirmation",
            {
                "task": task_text,
                "confirmation": confirmation,
                "tts": asdict(audio),
            },
        )
        note_path = self.obsidian.write_task_note(task_text, confirmation, audio.audio_path)

        # Paso 4: recién aquí la tarea queda habilitada para comenzar.
        return {
            "ok": True,
            "message": confirmation,
            "audio": asdict(audio),
            "obsidian_log": str(log_path),
            "obsidian_note": str(note_path),
            "task_received": task_text,
            "status": "confirmation_done_ready_to_start",
        }
