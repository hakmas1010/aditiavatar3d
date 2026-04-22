"""
lip_sync.py
Phoneme extraction → viseme mapping → blend shape animation frame generation.

NOTE: The trained lip-sync transformer model weights are not included
in this public release.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator, List, Optional

import numpy as np

logger = logging.getLogger(__name__)

# Standard viseme set used by the avatar rig
VISEME_LABELS = [
    "sil",   # silence
    "PP",    # p, b, m
    "FF",    # f, v
    "TH",    # th
    "DD",    # d, t, n
    "kk",    # k, g
    "CH",    # ch, j, sh
    "SS",    # s, z
    "nn",    # l
    "RR",    # r
    "aa",    # a
    "E",     # e
    "ih",    # i
    "oh",    # o
    "ou",    # u
]

PHONEME_TO_VISEME = {
    "p": "PP", "b": "PP", "m": "PP",
    "f": "FF", "v": "FF",
    "th": "TH", "dh": "TH",
    "t": "DD", "d": "DD", "n": "DD",
    "k": "kk", "g": "kk",
    "tʃ": "CH", "dʒ": "CH", "ʃ": "CH",
    "s": "SS", "z": "SS",
    "l": "nn",
    "r": "RR",
    "æ": "aa", "ɑ": "aa", "a": "aa",
    "ɛ": "E", "e": "E",
    "ɪ": "ih", "i": "ih",
    "ɔ": "oh", "o": "oh",
    "ʊ": "ou", "u": "ou",
}


@dataclass
class AnimationFrame:
    """A single frame of blend shape weights for the avatar rig."""

    timestamp_ms: float
    viseme: str
    blend_weights: dict[str, float]   # blend shape name → weight (0.0–1.0)
    head_rotation: tuple[float, float, float]  # pitch, yaw, roll in degrees
    blink: float                       # blink weight 0.0–1.0


class LipSyncEngine:
    """
    Converts audio + transcript into a stream of animation frames.

    Pipeline
    --------
    Audio waveform
        └─→ Forced aligner (Montreal Forced Aligner)
                └─→ Phoneme timeline
                        └─→ Viseme mapping
                                └─→ Blend shape weight interpolation
                                        └─→ AnimationFrame stream
    """

    FPS = 60
    MS_PER_FRAME = 1000 / FPS
    SMOOTHING_WINDOW = 3  # frames

    def __init__(
        self,
        model_path: Optional[Path] = None,
        fps: int = 60,
    ) -> None:
        self.model_path = model_path
        self.fps = fps
        self._aligner = None
        self._model = None

    @classmethod
    def from_config(cls, config_path: str | Path) -> "LipSyncEngine":
        import yaml

        with open(config_path) as f:
            cfg = yaml.safe_load(f)

        lipsync_cfg = cfg.get("lip_sync", {})
        return cls(
            model_path=lipsync_cfg.get("model_path"),
            fps=cfg.get("avatar", {}).get("fps", 60),
        )

    def _phoneme_to_viseme(self, phoneme: str) -> str:
        return PHONEME_TO_VISEME.get(phoneme.lower(), "sil")

    def _viseme_to_blend_weights(self, viseme: str, intensity: float = 1.0) -> dict[str, float]:
        """Map a viseme label to avatar blend shape weights."""
        weights = {v: 0.0 for v in VISEME_LABELS}
        if viseme in weights:
            weights[viseme] = min(1.0, intensity)
        return weights

    def generate_frames(
        self,
        audio: np.ndarray,
        duration_s: float,
        transcript: Optional[str] = None,
        sample_rate: int = 22050,
    ) -> List[AnimationFrame]:
        """
        Generate animation frames from audio.

        Parameters
        ----------
        audio : np.ndarray
            Raw PCM audio array (float32, normalized to [-1, 1]).
        duration_s : float
            Audio duration in seconds.
        transcript : str, optional
            Optional transcript for forced alignment (improves accuracy).
        sample_rate : int
            Audio sample rate.

        Returns
        -------
        list[AnimationFrame]
            Frame-by-frame animation data at self.fps.
        """
        total_frames = int(duration_s * self.fps)
        frames = []

        logger.info(f"Generating {total_frames} lip-sync frames ({duration_s:.2f}s @ {self.fps}fps)")
        t0 = time.perf_counter()

        # [REDACTED] — Forced alignment + transformer timing inference
        # The proprietary timing model is not included in this release.
        # Below is a structural placeholder demonstrating the output format.

        for i in range(total_frames):
            ts = i * self.MS_PER_FRAME
            # Procedural placeholder — real output comes from the timing model
            viseme = "sil" if i % 30 < 5 else VISEME_LABELS[(i // 8) % len(VISEME_LABELS)]
            blend_weights = self._viseme_to_blend_weights(viseme, intensity=0.85)
            blink = 1.0 if (i % 240 in range(3)) else 0.0

            frames.append(AnimationFrame(
                timestamp_ms=ts,
                viseme=viseme,
                blend_weights=blend_weights,
                head_rotation=(0.0, 0.0, 0.0),
                blink=blink,
            ))

        elapsed = (time.perf_counter() - t0) * 1000
        logger.info(f"Generated {total_frames} frames in {elapsed:.1f}ms")
        return frames
