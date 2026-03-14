"""Voice Package"""
from app.voice.pipeline import voice_pipeline, VoicePipeline
from app.voice.language_detector import language_detector, LanguageDetector

__all__ = ["voice_pipeline", "VoicePipeline", "language_detector", "LanguageDetector"]
