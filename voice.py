import speech_recognition as sr
from gtts import gTTS
import pygame
import time
import os


# =========================
# VOICE INPUT (Arabic + English)
# =========================

def _count_arabic_chars(text: str) -> int:
    return sum(1 for c in text if "\u0600" <= c <= "\u06FF")


def _count_latin_chars(text: str) -> int:
    return sum(1 for c in text if ("a" <= c.lower() <= "z"))


def _choose_best_transcript(ar_text: str, en_text: str) -> tuple[str, str]:
    """
    Returns (best_text, detected_lang) where detected_lang is 'ar' or 'en'.
    Improved: We now return the language alongside the text so the caller
    knows which language was actually spoken.
    """
    ar_text = (ar_text or "").strip()
    en_text = (en_text or "").strip()

    if not ar_text and not en_text:
        return "", "en"
    if ar_text and not en_text:
        return ar_text, "ar"
    if en_text and not ar_text:
        return en_text, "en"

    ar_ar = _count_arabic_chars(ar_text)
    ar_la = _count_latin_chars(ar_text)
    en_ar = _count_arabic_chars(en_text)
    en_la = _count_latin_chars(en_text)

    # Arabic result has strong Arabic character signal → user spoke Arabic
    if ar_ar >= 3 and ar_ar >= (ar_la * 1.5 + 1):
        return ar_text, "ar"

    # English result has strong Latin character signal → user spoke English
    if en_la >= 4 and en_la >= (en_ar * 2 + 1):
        return en_text, "en"

    # If the Arabic pass produced Arabic characters at all, prefer it
    if ar_ar > en_ar:
        return ar_text, "ar"

    # Fallback: longer string wins, treated as English
    if len(ar_text) >= len(en_text):
        return ar_text, "ar"
    return en_text, "en"


def list_microphones() -> list[str]:
    try:
        return sr.Microphone.list_microphone_names()
    except Exception:
        return []


def _auto_pick_microphone_index(names: list[str]) -> int | None:
    """
    Heuristic: prefer actual mics, avoid Stereo Mix / output mappers.
    Returns an index into `names` or None to use system default.
    """
    if not names:
        return None

    def norm(s: str) -> str:
        return s.strip().lower()

    avoid = ("stereo mix", "sound mapper - output", "primary sound driver", "output")
    prefer = ("microphone array", "frontmic", "microphone", "input")

    for i, n in enumerate(names):
        nn = norm(n)
        if any(a in nn for a in avoid):
            continue
        if "microphone array" in nn or "frontmic" in nn:
            return i

    for i, n in enumerate(names):
        nn = norm(n)
        if any(a in nn for a in avoid):
            continue
        if any(p in nn for p in prefer) and "mapper - output" not in nn:
            return i

    return None


def listen_text(preferred_lang: str = "ar-EG", device_index: int | None = None):
    """
    Records audio and returns (text, error_message, detected_lang).
    detected_lang is 'ar' or 'en'.

    Improvements vs original:
    - Arabic is tried FIRST (before English) to reduce latency for Arabic speakers.
    - Multiple Arabic dialects tried: ar-EG (Egypt), ar-SA, ar-MA, ar-AE.
    - Energy threshold lowered slightly for quiet environments.
    - Returns detected language so caller can use it for TTS.
    """
    recognizer = sr.Recognizer()
    recognizer.dynamic_energy_threshold = True

    try:
        if device_index is None:
            names = list_microphones()
            auto_index = _auto_pick_microphone_index(names)
            mic = sr.Microphone(device_index=auto_index) if auto_index is not None else sr.Microphone()
        else:
            mic = sr.Microphone(device_index=device_index)
    except Exception as e:
        return "", f"Microphone error: {e}", "en"

    with mic as source:
        print("Listening...")
        try:
            recognizer.energy_threshold = 250   # more sensitive than before (was 300)
        except Exception:
            pass
        recognizer.adjust_for_ambient_noise(source, duration=0.8)

        try:
            audio = recognizer.listen(source, timeout=12, phrase_time_limit=20)
        except sr.WaitTimeoutError:
            return "", "No speech detected (timeout). Click 🎤 Speak and start talking immediately.", "en"

    def _try_langs(langs: tuple[str, ...]) -> tuple[str, str]:
        """Returns (text, error). Tries each language in order."""
        for lang in langs:
            try:
                text = recognizer.recognize_google(audio, language=lang)
                text = (text or "").strip()
                if text:
                    return text, ""
            except sr.UnknownValueError:
                continue
            except sr.RequestError as e:
                return "", f"Speech API request failed: {e}"
            except Exception as e:
                return "", f"Speech recognition error: {e}"
        return "", ""

    # -------------------------------------------------------
    # KEY CHANGE: Try Arabic FIRST with all Egyptian/Gulf/MSA
    # dialects, then try English.
    # -------------------------------------------------------
    arabic_langs = []
    if preferred_lang and preferred_lang.startswith("ar"):
        arabic_langs.append(preferred_lang)
    for lang in ("ar-EG", "ar-SA", "ar-MA", "ar-AE", "ar"):
        if lang not in arabic_langs:
            arabic_langs.append(lang)

    ar_text, ar_err = _try_langs(tuple(arabic_langs))
    en_text, en_err = _try_langs(("en-US", "en-GB"))

    chosen, detected_lang = _choose_best_transcript(ar_text=ar_text, en_text=en_text)
    print(f"STT chosen: {chosen!r}  |  detected_lang: {detected_lang}")

    if chosen:
        return chosen, "", detected_lang

    err = en_err or ar_err
    return "", (err or "Could not understand audio (try speaking louder / closer to mic)."), "en"


# =========================
# VOICE OUTPUT (AUTO LANGUAGE)
# =========================

def speak_text(text: str, lang: str = "en"):
    """
    Converts text to speech and plays it.

    For bilingual responses (Arabic + English), we split on the separator
    line and speak the Arabic portion first in Arabic, then the English
    portion in English — giving a natural bilingual reading.

    If the response does NOT contain the separator, we fall back to
    speaking the whole thing in the given `lang`.
    """
    SEPARATOR = "---"   # must match chatbot.py format_response separator

    parts = text.split(SEPARATOR, 1)

    if len(parts) == 2:
        arabic_part, english_part = parts[0].strip(), parts[1].strip()
        _play_tts(arabic_part, "ar")
        time.sleep(0.3)
        _play_tts(english_part, "en")
    else:
        _play_tts(text, lang)


def _play_tts(text: str, lang: str):
    """Internal helper: synthesise and play a single chunk of text."""
    if not text.strip():
        return
    try:
        tts = gTTS(text=text, lang=lang)
        filename = f"response_{lang}.mp3"
        tts.save(filename)

        pygame.mixer.init()
        pygame.mixer.music.load(filename)
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            time.sleep(0.5)

        pygame.mixer.quit()
        os.remove(filename)
    except Exception as e:
        print(f"TTS error for lang={lang}: {e}")