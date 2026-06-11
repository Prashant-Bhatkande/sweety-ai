import asyncio
import edge_tts

VOICE = "hi-IN-SwaraNeural"

async def main():
    communicate = edge_tts.Communicate(
        "Hello Boss, this is a test.",
        VOICE
    )
    await communicate.save("test.mp3")

asyncio.run(main())

print("MP3 Created")
