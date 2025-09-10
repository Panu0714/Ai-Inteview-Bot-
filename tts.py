# tts.py
import pyttsx3

def speak_text(text: str):
    try:
        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()
        engine.stop()
        del engine  # force cleanup so Streamlit can call again
    except Exception as e:
        raise RuntimeError(f"TTS error: {e}")
