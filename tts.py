import asyncio
import edge_tts
import pygame
import threading
import os
import uuid
import sounddevice as sd
from interrupt import stopped

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

STOP_FLAG       = False
CURRENT_THREAD  = None
_speak_lock     = threading.Lock()


async def _play(text, lang):
    global STOP_FLAG

    # Unique file per call — no lock conflicts
    filename     = f"speech_{uuid.uuid4().hex[:8]}.mp3"
    speech_file  = os.path.join(BASE_DIR, filename)

    voice = "hi-IN-SwaraNeural" if lang == "hi" else "en-IN-NeerjaNeural"

    try:
        communicate = edge_tts.Communicate(text, voice, rate="+15%")
        await communicate.save(speech_file)

        if not pygame.mixer.get_init():
            pygame.mixer.init()

        pygame.mixer.music.load(speech_file)
        pygame.mixer.music.play()

        
        while pygame.mixer.music.get_busy():

           if stopped():

              pygame.mixer.music.stop()

              break

           await asyncio.sleep(
        0.03
    )



        try:
            pygame.mixer.music.unload()
        except:
            pass

    finally:
        # Always clean up file
        try:
            if os.path.exists(speech_file):
                os.remove(speech_file)
        except:
            pass


def speak(text, lang="en", wait=True):
    global CURRENT_THREAD, STOP_FLAG

    # Stop previous speech first
    STOP_FLAG = True
    if CURRENT_THREAD and CURRENT_THREAD.is_alive():
        CURRENT_THREAD.join(timeout=1.0)

    STOP_FLAG = False

    def runner():
        with _speak_lock:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                loop.run_until_complete(_play(text, lang))
            finally:
                loop.close()

    CURRENT_THREAD = threading.Thread(target=runner, daemon=True)
    CURRENT_THREAD.start()


def stop_speaking():
    """Stop any current audio playback."""
    global STOP_FLAG
    STOP_FLAG = True

    try:
        sd.stop()
    except:
        pass

    try:
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()
            pygame.mixer.music.unload()
    except:
        pass

    print("Speaking stopped.")