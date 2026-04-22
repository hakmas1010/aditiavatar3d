"""
tts_engine.py
Text-to-Speech synthesis interface supporting multiple backends.
"""

from __future__ import annotations

import io
import logging
import time
from enum import Enum, auto
from pathlib import Path
from typing import Optional, Tuple

import numpy as np

logger = logging.getLogger(__name__)


class TTSBackend(Enum):
    VITS2 = auto()
    COQUI = auto()
    ELEVENLABS = auto()


class TTSEngine:
    """
    Unified TTS interface supporting VITS2 (local), Coqui TTS, and ElevenLabs.

    Returns raw PCM audio as a numpy array alongside duration in seconds,
    ready for direct consumption by the LipSyncEngine.

    Example
    -------
    >>> engine = TTSEngine.from_config("configs/avatar_config.yaml")
    >>> audio, duration = engine.synthesize("Hello, I am Aditi.")
    >>> print(f"Audio: {audio.shape}, Duration: {duration:.2f}s")
    """

    SAMPLE_RATE = 22050

    def __init__(
        self,
        backend: TTSBackend = TTSBackend.VITS2,
        model_path: Optional[Path] = None,
        voice_id: str = "aditi_v2",
        speaking_rate: float = 1.0,
        pitch_shift: float = 0.0,
    ) -> None:
        self.backend = backend
        self.model_path = model_path
        self.voice_id = voice_id
        self.speaking_rate = speaking_rate
        self.pitch_shift = pitch_shift
        self._model = None

    @classmethod
    def from_config(cls, config_path: str | Path) -> "TTSEngine":
        import yaml

        with open(config_path) as f:
            cfg = yaml.safe_load(f)

        voice_cfg = cfg.get("voice", {})
        backend_str = voice_cfg.get("tts_backend", "vits2").upper()
        backend = TTSBackend[backend_str]

        return cls(
            backend=backend,
            model_path=voice_cfg.get("tts_model_path"),
            voice_id=voice_cfg.get("voice_id", "aditi_v2"),
            speaking_rate=voice_cfg.get("speaking_rate", 1.0),
        )

    def _load_model(self) -> None:
        if self._model is not None:
            return

        logger.info(f"Loading TTS model (backend={self.backend.name}, voice={self.voice_id})")
        # [REDACTED] — Proprietary VITS2 voice model not included in public release
        logger.info("TTS model loaded.")

    def synthesize(
        self,
        text: str,
        emotion: Optional[str] = None,
        speed_factor: float = 1.0,
    ) -> Tuple[np.ndarray, float]:
        """
        Synthesize speech from text.

        Parameters
        ----------
        text : str
            Input text to synthesize.
        emotion : str, optional
            Emotional tone hint (e.g. 'happy', 'calm', 'excited').
            Only supported with proprietary VITS2 voice.
        speed_factor : float
            Playback speed multiplier (0.5 = slow, 2.0 = fast).

        Returns
        -------
        Tuple[np.ndarray, float]
            (audio_pcm_float32, duration_seconds)
        """
        self._load_model()

        logger.info(f"Synthesizing: '{text[:60]}...' | emotion={emotion} | speed={speed_factor}")
        t0 = time.perf_counter()

        # [REDACTED] — VITS2 inference pass
        # Placeholder: generate silence of appropriate estimated duration
        words = len(text.split())
        estimated_duration = (words / 150) * 60 / (self.speaking_rate * speed_factor)
        num_samples = int(estimated_duration * self.SAMPLE_RATE)
        audio = np.zeros(num_samples, dtype=np.float32)

        elapsed = (time.perf_counter() - t0) * 1000
        logger.info(f"Synthesis complete in {elapsed:.1f}ms | duration={estimated_duration:.2f}s")
        return audio, estimated_duration

    def synthesize_streaming(
        self,
        text: str,
        chunk_size_words: int = 10,
    ):
        """
        Streaming TTS — yields audio chunks as they complete for low-latency playback.

        Parameters
        ----------
        text : str
            Full input text.
        chunk_size_words : int
            Number of words per chunk.

        Yields
        ------
        Tuple[np.ndarray, float]
            (chunk_audio, chunk_duration)
        """
        words = text.split()
        chunks = [
            " ".join(words[i:i + chunk_size_words])
            for i in range(0, len(words), chunk_size_words)
        ]

        for chunk in chunks:
            yield self.synthesize(chunk)
