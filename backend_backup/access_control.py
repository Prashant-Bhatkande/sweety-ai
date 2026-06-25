# ─────────────────────────────────────────────────────────────────────────────
# access_control.py
# Handles Boss identity verification using voice print recognition.
# Uses resemblyzer library to create a voice embedding from Boss's voice
# and compares it against incoming audio to verify identity.
#
# Flow:
#   1. First run — enroll Boss (record 5 samples, save voice print)
#   2. Every operation request — verify caller matches Boss voice print
#   3. If match — allow operation
#   4. If no match — politely refuse, no action taken
# ─────────────────────────────────────────────────────────────────────────────

import os
import asyncio
import numpy as np
import speech_recognition as sr
import edge_tts
import playsound
from resemblyzer import VoiceEncoder, preprocess_wav
from pathlib import Path
from config import MEMORY_FILE
SPEECH_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "speech.mp3")

# ─────────────────────────────────────────────
# Config
# ─────────────────────────────────────────────
VOICE_PRINT_PATH = os.path.join(os.path.dirname(MEMORY_FILE), "boss_voiceprint.npy")
ENROLL_SAMPLES   = 5          # Number of voice samples to record during enrollment
SIMILARITY_THRESHOLD = 0.60  # How similar voice must be to match (0.0 - 1.0)
VOICE = "hi-IN-SwaraNeural"

encoder = VoiceEncoder()


# ─────────────────────────────────────────────
# Internal speak
# ─────────────────────────────────────────────
import pygame

async def _speak(text):
    if os.path.exists(SPEECH_FILE):
        try:
            os.remove(SPEECH_FILE)
        except:
            pass
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(SPEECH_FILE)
    await asyncio.sleep(0.3)

    pygame.mixer.init()
    pygame.mixer.music.load(SPEECH_FILE)
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        await asyncio.sleep(0.1)
    pygame.mixer.quit()
def speak(text):
    print(f"Sweety: {text}")
    asyncio.run(_speak(text))


# ─────────────────────────────────────────────
# Audio recording helper
# ─────────────────────────────────────────────
def record_audio_sample(prompt):
    """
    Speak a prompt, record one audio sample from microphone,
    and return raw audio bytes.
    """
    recognizer = sr.Recognizer()
    speak(prompt)

    with sr.Microphone(sample_rate=16000) as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        print("Recording...")
        audio = recognizer.listen(source, timeout=8, phrase_time_limit=6)

    return audio.get_wav_data()


# ─────────────────────────────────────────────
# Enrollment — run once to learn Boss's voice
# ─────────────────────────────────────────────
def enroll_boss():
    """
    Record ENROLL_SAMPLES voice samples from Boss,
    compute the average embedding, and save it as the voice print.
    Only needs to be done once.
    """
    speak(
        f"Boss, I need to learn your voice. "
        f"I will record you {ENROLL_SAMPLES} times. "
        f"Please say something different each time when I ask."
    )

    embeddings = []
    prompts = [
        "Say: My name is Boss and this is my assistant Sweety.",
        "Say: I am the owner of this computer.",
        "Say: Sweety, open YouTube for me.",
        "Say: Good morning Sweety, how are you today.",
        "Say: I give you permission to control my PC.",
    ]

    for i, prompt in enumerate(prompts):
        speak(f"Sample {i + 1} of {ENROLL_SAMPLES}.")
        try:
            wav_bytes = record_audio_sample(prompt)
            wav_path  = Path(f"enroll_sample_{i}.wav")
            wav_path.write_bytes(wav_bytes)

            wav = preprocess_wav(wav_path)
            embedding = encoder.embed_utterance(wav)
            embeddings.append(embedding)

            wav_path.unlink()  # Delete temp file
            speak("Got it, Boss.")

        except Exception as e:
            speak(f"Sample {i + 1} failed, skipping.")
            print(f"Enrollment sample {i} error: {repr(e)}")

    if not embeddings:
        speak("Enrollment failed, Boss. Please try again.")
        return False

    # Average all embeddings into one voice print
    voice_print = np.mean(embeddings, axis=0)
    np.save(VOICE_PRINT_PATH, voice_print)

    speak(
        "Voice enrollment complete, Boss. "
        "I will recognize you from now on. "
        "Operations are locked to your voice only."
    )
    print(f"Voice print saved to {VOICE_PRINT_PATH}")
    return True


# ─────────────────────────────────────────────
# Verification — check if current speaker is Boss
# ─────────────────────────────────────────────
def verify_boss(audio_wav_bytes):
    """
    Compare incoming audio against Boss's saved voice print.
    Returns True if speaker is Boss, False otherwise.

    audio_wav_bytes: raw WAV bytes from SpeechRecognition audio object
    """
    if not os.path.exists(VOICE_PRINT_PATH):
        # No voice print enrolled yet — cannot verify
        print("WARNING: No voice print found. Run enroll_boss() first.")
        return False

    try:
        boss_print = np.load(VOICE_PRINT_PATH)

        # Write temp wav for resemblyzer
        temp_path = Path("verify_temp.wav")
        temp_path.write_bytes(audio_wav_bytes)

        wav       = preprocess_wav(temp_path)
        embedding = encoder.embed_utterance(wav)
        temp_path.unlink()

        # Cosine similarity between incoming voice and Boss voice print
        similarity = np.dot(boss_print, embedding) / (
            np.linalg.norm(boss_print) * np.linalg.norm(embedding)
        )
        print(f"DEBUG voice similarity: {similarity:.3f} (threshold: {SIMILARITY_THRESHOLD})")

        return float(similarity) >= SIMILARITY_THRESHOLD

    except Exception as e:
        print(f"Voice verification error: {repr(e)}")
        return False


# ─────────────────────────────────────────────
# Access check — call this before any operation
# ─────────────────────────────────────────────
def is_boss(audio_wav_bytes, lang="en"):
    """
    Returns True if the speaker is Boss.
    Returns False and speaks a polite refusal if not Boss.
    """
    if verify_boss(audio_wav_bytes):
        return True

    # Not Boss — refuse in the right language
    if lang == "hi":
        speak(
            "Mujhe maaf karna, Boss ki permission ke bina main yeh kaam nahi kar sakti. "
            "Lekin aapse baat karne mein mujhe khushi hogi."
        )
    else:
        speak(
            "I am sorry, without Boss's permission I cannot do that. "
            "I am happy to chat with you though."
        )
    return False


# ─────────────────────────────────────────────
# Check if enrollment exists
# ─────────────────────────────────────────────
def is_enrolled():
    return os.path.exists(VOICE_PRINT_PATH)