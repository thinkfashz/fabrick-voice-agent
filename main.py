"""API FastAPI para Fabrick Voice Agent.

Endpoints:
- POST /speak: genera audio desde texto español.
- POST /task/start: confirma por texto/voz, guarda log en Obsidian y deja lista la tarea.
"""
from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from config import ensure_directories
from services.obsidian_service import ObsidianService
from services.task_service import TaskService
from services.tts_service import TTSService

ensure_directories()

app = FastAPI(
    title="Fabrick Voice Agent",
    description="Confirmación previa por texto y voz para tareas de Fabrick/Hermes en Android.",
    version="1.0.0",
)

tts_service = TTSService()
obsidian_service = ObsidianService()
task_service = TaskService(tts_service, obsidian_service)


class SpeakRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Mensaje en español para convertir a voz")


class TaskStartRequest(BaseModel):
    task: str = Field(..., min_length=1, description="Tarea que se quiere iniciar después de confirmar por voz")


@app.get("/health")
def health() -> dict[str, Any]:
    return {"ok": True, "service": "fabrick_voice_agent"}


@app.post("/speak")
def speak(payload: SpeakRequest) -> dict[str, Any]:
    result = tts_service.speak(payload.text)
    obsidian_service.log_event(
        "speak",
        {
            "text": payload.text,
            "ok": result.ok,
            "provider": result.provider,
            "audio_path": result.audio_path,
            "error": result.error,
        },
    )
    if not result.ok:
        raise HTTPException(
            status_code=503,
            detail={
                "ok": False,
                "audio_path": None,
                "message": payload.text,
                "error": result.error,
            },
        )
    return {"ok": True, "audio_path": result.audio_path, "message": result.message}


@app.post("/task/start")
def task_start(payload: TaskStartRequest) -> dict[str, Any]:
    return task_service.start_task(payload.task)
