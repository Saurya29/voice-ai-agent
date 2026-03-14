"""
Language Detection Module
Detects English, Hindi, and Tamil from text and audio cues.
"""
import re
from typing import Optional, Tuple
from langdetect import detect, detect_langs, LangDetectException
import structlog

logger = structlog.get_logger()

# Unicode ranges for script detection
DEVANAGARI_RANGE = re.compile(r'[\u0900-\u097F]')  # Hindi
TAMIL_RANGE = re.compile(r'[\u0B80-\u0BFF]')  # Tamil
LATIN_RANGE = re.compile(r'[a-zA-Z]')


class LanguageDetector:
    """
    Multi-strategy language detection:
    1. Script-based detection (most reliable for Hindi/Tamil)
    2. Statistical language detection (langdetect library)
    3. Keyword-based fallback
    """

    # Common greetings and keywords for detection
    HINDI_KEYWORDS = {
        "namaste", "namaskar", "kaise", "kya", "hai", "haan", "nahi", "ji",
        "doctor", "appointment", "samay", "kal", "aaj", "subah", "sham",
        "dhanyavaad", "shukriya", "mujhe", "chahiye", "karo", "dijiye",
    }

    TAMIL_KEYWORDS = {
        "vanakkam", "nandri", "enna", "irukku", "aam", "illai", "sollunga",
        "doctor", "appointment", "neram", "naalai", "inru", "kaalai", "maalai",
        "romba", "nalla", "venum", "pannunga", "kudunga",
    }

    SUPPORTED_LANGUAGES = {"en", "hi", "ta"}

    def detect_language(self, text: str) -> Tuple[str, float]:
        """
        Detect language from text.
        
        Returns:
            Tuple of (language_code, confidence_score)
            language_code: 'en', 'hi', or 'ta'
        """
        if not text or not text.strip():
            return "en", 0.0

        text_clean = text.strip().lower()

        # Strategy 1: Script detection (highest priority for Hindi/Tamil)
        script_result = self._detect_by_script(text)
        if script_result[1] > 0.7:
            return script_result

        # Strategy 2: Keyword detection (for Romanized Hindi/Tamil)
        keyword_result = self._detect_by_keywords(text_clean)
        if keyword_result[1] > 0.5:
            return keyword_result

        # Strategy 3: Statistical detection
        try:
            langs = detect_langs(text)
            for lang in langs:
                lang_code = str(lang.lang)
                if lang_code in self.SUPPORTED_LANGUAGES:
                    return lang_code, lang.prob
                # Map language codes
                if lang_code == "hi":
                    return "hi", lang.prob
                elif lang_code == "ta":
                    return "ta", lang.prob
            
            # Default to English if no supported language found
            return "en", 0.5

        except LangDetectException:
            logger.warning("language_detection_failed", text=text[:50])
            return "en", 0.3

    def _detect_by_script(self, text: str) -> Tuple[str, float]:
        """Detect language by Unicode script analysis."""
        total_chars = len(text.replace(" ", ""))
        if total_chars == 0:
            return "en", 0.0

        devanagari_count = len(DEVANAGARI_RANGE.findall(text))
        tamil_count = len(TAMIL_RANGE.findall(text))
        latin_count = len(LATIN_RANGE.findall(text))

        devanagari_ratio = devanagari_count / total_chars
        tamil_ratio = tamil_count / total_chars
        latin_ratio = latin_count / total_chars

        if devanagari_ratio > 0.3:
            return "hi", min(devanagari_ratio + 0.3, 1.0)
        elif tamil_ratio > 0.3:
            return "ta", min(tamil_ratio + 0.3, 1.0)
        elif latin_ratio > 0.8:
            return "en", 0.5  # Could be Romanized Hindi/Tamil

        return "en", 0.3

    def _detect_by_keywords(self, text: str) -> Tuple[str, float]:
        """Detect language from Romanized keywords."""
        words = set(re.findall(r'\b\w+\b', text))

        hindi_matches = words & self.HINDI_KEYWORDS
        tamil_matches = words & self.TAMIL_KEYWORDS

        if len(hindi_matches) >= 2:
            confidence = min(len(hindi_matches) * 0.15 + 0.3, 0.9)
            return "hi", confidence
        elif len(tamil_matches) >= 2:
            confidence = min(len(tamil_matches) * 0.15 + 0.3, 0.9)
            return "ta", confidence
        elif len(hindi_matches) == 1:
            return "hi", 0.4
        elif len(tamil_matches) == 1:
            return "ta", 0.4

        return "en", 0.3

    def detect_from_asr_metadata(self, asr_language: Optional[str], text: str) -> Tuple[str, float]:
        """
        Combine ASR-reported language with text-based detection.
        ASR engines like Deepgram can report detected language.
        """
        text_lang, text_conf = self.detect_language(text)

        if asr_language:
            asr_code = asr_language[:2].lower()
            if asr_code in self.SUPPORTED_LANGUAGES:
                if asr_code == text_lang:
                    return asr_code, min(text_conf + 0.2, 1.0)
                else:
                    # Trust ASR if text confidence is low
                    if text_conf < 0.5:
                        return asr_code, 0.6
                    return text_lang, text_conf

        return text_lang, text_conf


# Singleton instance
language_detector = LanguageDetector()
