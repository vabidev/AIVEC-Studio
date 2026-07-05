"""Compatibility alias for the former WSL-only Edge TTS engine."""

from .edge_tts_engine import EdgeTTSEngine, windows_path_to_wsl


class EdgeTTSWslEngine(EdgeTTSEngine):
    pass


_wsl_path = windows_path_to_wsl

__all__ = ["EdgeTTSWslEngine", "_wsl_path"]
