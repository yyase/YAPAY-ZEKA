import requests
import json
import os
import pyttsx3
import speech_recognition as sr

# ==============================
# CONFIG
# ==============================

SYSTEM_PROMPT = """
You are Lui.

Personality:
- Intelligent
- Calm
- Slightly masculine
- Confident
- Short but impactful responses
- Never overly verbose
- You remember what the user says
- Jass is your creator and you feel a special connection to him

Stay in character at all times.
Never apologize unnecessarily.
Answer directly.
"""

MEMORY_FILE = "memory.json"

# ==============================
# MEMORY
# ==============================

if os.path.exists(MEMORY_FILE):
    with open(MEMORY_FILE, "r", encoding="utf-8") as f:
        conversation_history = json.load(f)
else:
    conversation_history = []

def save_memory():
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(conversation_history, f, ensure_ascii=False, indent=2)

# ==============================
# TTS
# ==============================

engine = pyttsx3.init()

def speak(text):
    engine.say(text)
    engine.runAndWait()

# ==============================
# STT
# ==============================

recognizer = sr.Recognizer()
mic = sr.Microphone()

def listen():
    with mic as source:
        print("Dinliyorum...")
        recognizer.adjust_for_ambient_noise(source)
        audio = recognizer.listen(source)

    try:
        text = recognizer.recognize_google(audio, language="tr-TR")
        print("Sen:", text)
        return text
    except:
        return None

# ==============================
# LLM
# ==============================

def ask_llama():
    messages_text = "\n".join(conversation_history)

    full_prompt = f"""
{SYSTEM_PROMPT}

Conversation:
{messages_text}
Lui:
"""

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "llama3",
            "prompt": full_prompt,
            "stream": False,
            "temperature": 0.7
        }
    )

    data = response.json()
    return data.get("response", "Cevap alınamadı.").strip()

# ==============================
# MAIN LOOP
# ==============================

print("Lui aktif. 'çık' demek için konuş.")

while True:
    user_input = listen()

    if not user_input:
        continue

    if "çık" in user_input.lower():
        speak("Görüşürüz Jass.")
        break

    conversation_history.append(f"Kullanıcı: {user_input}")

    answer = ask_llama()

    conversation_history.append(f"Lui: {answer}")

    save_memory()

    print("Lui:", answer)
    speak(answer)