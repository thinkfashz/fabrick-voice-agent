"""Servicio de texto a voz para Fabrick Voice Agent.

Estrategia:
1. pyttsx3 si está disponible y funciona localmente.
2. gTTS si está disponible y hay conexión.
3. OpenAI TTS si existe OPENAI_API_KEY.

Si ningún motor funciona, se registra el error y el endpoint devuelve ok=false para audio,
pero nunca modifica archivos protegidos.
"""
from __future__ import annotations

import json
import time
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from config import AUDIO_DIR, OPENAI_API_KEY, OPENAI_TTS_MODEL, OPENAI_TTS_VOICE, TTS_PROVIDER, assert_inside_workspace


@dataclass
class TTSResult:
    ok: bool
    audio_path: Optional[str]
    provider: str
    message: str
    error: Optional[str] = None


class TTSService:
    """Genera audio desde texto español usando proveedores disponibles."""

    def __init__(self, audio_dir: Path = AUDIO_DIR) -> None:
        self.audio_dir = assert_inside_workspace(audio_dir)
        self.audio_dir.mkdir(parents=True, exist_ok=True)

    def speak(self, text: str) -> TTSResult:
        clean_text = (text or "").strip()
        if not clean_text:
            return TTSResult(False, None, "none", "Texto vacío", "text_empty")

        providers = self._provider_order()
        errors: list[str] = []
        for provider in providers:
            try:
                if provider == "pyttsx3":
                    return self._speak_pyttsx3(clean_text)
                if provider == "gtts":
                    return self._speak_gtts(clean_text)
                if provider == "openai":
                    return self._speak_openai(clean_text)
            except Exception as exc:  # noqa: BLE001 - se registra para fallback controlado
                errors.append(f"{provider}: {exc}")

        return TTSResult(
            ok=False,
            audio_path=None,
            provider="none",
            message=clean_text,
            error="; ".join(errors) or "No hay motor TTS disponible",
        )

    def _provider_order(self) -> list[str]:
        if TTS_PROVIDER in {"pyttsx3", "gtts", "openai"}:
            return [TTS_PROVIDER]
        return ["pyttsx3", "gtts", "openai"]

    def _audio_path(self, suffix: str) -> Path:
        stamp = time.strftime("%Y%m%d-%H%M%S")
        return assert_inside_workspace(self.audio_dir / f"voice-{stamp}-{int(time.time() * 1000)}{suffix}")

    def _speak_pyttsx3(self, text: str) -> TTSResult:
        import pyttsx3  # type: ignore

        path = self._audio_path(".wav")
        engine = pyttsx3.init()
        engine.setProperty("rate", 170)
        engine.save_to_file(text, str(path))
        engine.runAndWait()
        if not path.exists() or path.stat().st_size == 0:
            raise RuntimeError("pyttsx3 no generó audio")
        return TTSResult(True, str(path), "pyttsx3", text)

    def _speak_gtts(self, text: str) -> TTSResult:
        from gtts import gTTS  # type: ignore

        path = self._audio_path(".mp3")
        tts = gTTS(text=text, lang="es")
        tts.save(str(path))
        if not path.exists() or path.stat().st_size == 0:
            raise RuntimeError("gTTS no generó audio")
        return TTSResult(True, str(path), "gtts", text)

    def _speak_openai(self, text: str) -> TTSResult:
        if not OPENAI_API_KEY:
            raise RuntimeError("OPENAI_API_KEY no configurada")

        path = self._audio_path(".mp3")
        payload = json.dumps(
            {
                "model": OPENAI_TTS_MODEL,
                "voice": OPENAI_TTS_VOICE,
                "input": text,
                "response_format": "mp3",
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            "https://api.openai.com/v1/audio/speech",
            data=payload,
            headers={
                "Authorization": f"Bearer {OPENAI_API_KEY}",
                "Content-Type": "application/json",
            },
        )
        with urllib.request.urlopen(req, timeout=90) as response:
            path.write_bytes(response.read())
        if not path.exists() or path.stat().st_size == 0:
            raise RuntimeError("OpenAI TTS no generó audio")
        return TTSResult(True, str(path), "openai", text)
