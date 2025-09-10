# speech_to_text.py
import speech_recognition as sr

def get_speech_answer(timeout=5, phrase_time_limit=25) -> str:
    """
    Uses default system microphone. For Streamlit, run locally (desktop/server with mic).
    """
    r = sr.Recognizer()
    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source, duration=0.6)
        audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
    try:
        # Free online Google endpoint (rate-limited). For fully offline, integrate Vosk.
        text = r.recognize_google(audio)
        return text
    except sr.UnknownValueError:
        return ""
    except Exception as e:
        raise e
