# ─────────────────────────────────────────────────────────────────────────────
# server.py
# Sweety's FastAPI server — exposes brain, memory, tools, screen via API.
# Phone connects through Tailscale to this server.
# ─────────────────────────────────────────────────────────────────────────────

import os
import io
import time
import asyncio
import tempfile
import platform

import uvicorn
from fastapi import FastAPI, Request, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware

import edge_tts
import speech_recognition as sr

from brain import ask_fast, ask_smart
from memory import get_preference, set_preference, load_memory
from memory_engine import handle_memory
from tools import handle_tool
from screen import capture_screen, analyze_screen
from language import detect_language, get_language_instruction
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse


# ─────────────────────────────────────────────
# Config
# ─────────────────────────────────────────────
SECRET_TOKEN  = "sweety2024boss"   # Change this to something personal
VOICE         = "hi-IN-SwaraNeural"
SERVER_HOST   = "0.0.0.0"
SERVER_PORT   = 8000
AUDIO_DIR     = os.path.join(os.path.dirname(os.path.abspath(__file__)), "server_audio")

os.makedirs(AUDIO_DIR, exist_ok=True)

app = FastAPI(title="Sweety Server")

# Add after app = FastAPI(...) line
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/app", response_class=HTMLResponse)
async def mobile_app():
    """Serve the mobile web app — no token needed to load UI."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "index.html")
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

# Allow phone to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────────
# Auth check
# ─────────────────────────────────────────────
def check_token(request: Request):
    token = request.headers.get("X-Token")
    if token != SECRET_TOKEN:
        raise HTTPException(status_code=401, detail="Unauthorized")


# ─────────────────────────────────────────────
# TTS helper — text to mp3 file
# ─────────────────────────────────────────────
async def text_to_speech(text, filename="response.mp3"):
    path = os.path.join(AUDIO_DIR, filename)
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(path)
    return path


# ─────────────────────────────────────────────
# System prompt
# ─────────────────────────────────────────────
def build_system_prompt():
    facts = []
    for key in ["favorite_color", "favorite_food", "favorite_game", "name"]:
        val = get_preference(key)
        if val:
            facts.append(f"- Boss's {key.replace('_', ' ')} is {val}")

    memory_block = ""
    if facts:
        memory_block = "\n\n## What you remember about Boss\n" + "\n".join(facts)

    return """You are Sweety, a personal AI companion and assistant.
You always address the user as "Boss".
You are warm, witty, proactive and caring.
Keep responses concise — you are speaking out loud.
Never use bullet points, markdown, or symbols.
One or two short sentences maximum unless asked for detail.""" + memory_block


# Conversation history per session
conversation_history = []

# ─────────────────────────────────────────────
# ENDPOINTS
# ─────────────────────────────────────────────

@app.get("/status")
async def status(request: Request):
    """Check if Sweety server is online."""
    check_token(request)
    return {
        "status":   "online",
        "name":     "Sweety",
        "time":     time.strftime("%H:%M:%S"),
        "platform": platform.node(),
    }
@app.get("/ping")
async def ping():
    """Quick test — no token needed."""
    return {"status": "online", "name": "Sweety"}


@app.post("/chat")
async def chat_endpoint(request: Request):
    """
    Send text message — get text + audio reply.
    Body: {"message": "how are you"}
    """
    check_token(request)
    body = await request.json()
    user_text = body.get("message", "").strip()

    if not user_text:
        raise HTTPException(status_code=400, detail="No message provided")

    lang           = detect_language(user_text)
    system_prompt  = build_system_prompt() + get_language_instruction(lang)

    # Memory check
    memory_reply = handle_memory(user_text)
    if memory_reply:
        audio_path = await text_to_speech(memory_reply, "memory_reply.mp3")
        return JSONResponse({
            "reply":      memory_reply,
            "audio_url":  f"/audio/memory_reply.mp3",
            "lang":       lang,
            "source":     "memory",
        })

    # Tool check
    tool_keywords = [
        "open", "run", "youtube", "chrome", "browser",
        "vscode", "vs code", "folder", "desktop",
        "shutdown", "restart", "sleep",
        "band karo", "restart karo", "sula do"
    ]
    if any(word in user_text.lower() for word in tool_keywords):
        tool_result = handle_tool(user_text)
        if tool_result:
            audio_path = await text_to_speech(tool_result, "tool_reply.mp3")
            return JSONResponse({
                "reply":     tool_result,
                "audio_url": f"/audio/tool_reply.mp3",
                "lang":      lang,
                "source":    "tool",
            })

    # AI chat
    conversation_history.append({"role": "user", "content": user_text})
    if len(conversation_history) > 6:
        conversation_history[:] = conversation_history[-6:]

    reply = ask_smart([
        {"role": "system", "content": system_prompt},
        *conversation_history[-4:],
    ])

    conversation_history.append({"role": "assistant", "content": reply})

    audio_path = await text_to_speech(reply, "chat_reply.mp3")
    return JSONResponse({
        "reply":     reply,
        "audio_url": "/audio/chat_reply.mp3",
        "lang":      lang,
        "source":    "ai",
    })


@app.post("/voice")
async def voice_endpoint(request: Request, file: UploadFile = File(...)):
    """
    Send voice audio file — get text + audio reply.
    Phone records voice, sends as .wav, gets reply back.
    """
    check_token(request)

    # Save uploaded audio
    audio_bytes = await file.read()
    temp_path   = os.path.join(AUDIO_DIR, "input_voice.wav")
    with open(temp_path, "wb") as f:
        f.write(audio_bytes)

    # Transcribe
    recognizer = sr.Recognizer()
    try:
        with sr.AudioFile(temp_path) as source:
            audio_data = recognizer.record(source)
        user_text = recognizer.recognize_google(audio_data)
    except Exception as e:
        return JSONResponse({"error": f"Could not understand audio: {str(e)}"}, status_code=400)

    # Process same as chat
    response = await chat_endpoint.__wrapped__(request) if hasattr(chat_endpoint, '__wrapped__') else None

    # Direct processing
    lang          = detect_language(user_text)
    system_prompt = build_system_prompt() + get_language_instruction(lang)

    memory_reply = handle_memory(user_text)
    if memory_reply:
        audio_path = await text_to_speech(memory_reply, "voice_reply.mp3")
        return JSONResponse({
            "transcribed": user_text,
            "reply":       memory_reply,
            "audio_url":   "/audio/voice_reply.mp3",
            "lang":        lang,
        })

    tool_keywords = ["open", "run", "youtube", "chrome", "shutdown", "restart"]
    if any(word in user_text.lower() for word in tool_keywords):
        tool_result = handle_tool(user_text)
        if tool_result:
            audio_path = await text_to_speech(tool_result, "voice_reply.mp3")
            return JSONResponse({
                "transcribed": user_text,
                "reply":       tool_result,
                "audio_url":   "/audio/voice_reply.mp3",
                "lang":        lang,
            })

    conversation_history.append({"role": "user", "content": user_text})
    if len(conversation_history) > 6:
        conversation_history[:] = conversation_history[-6:]

    reply = ask_smart([
        {"role": "system", "content": system_prompt},
        *conversation_history[-4:],
    ])

    conversation_history.append({"role": "assistant", "content": reply})

    audio_path = await text_to_speech(reply, "voice_reply.mp3")
    return JSONResponse({
        "transcribed": user_text,
        "reply":       reply,
        "audio_url":   "/audio/voice_reply.mp3",
        "lang":        lang,
    })


@app.get("/memory")
async def get_memory(request: Request):
    """Get all memories about Boss."""
    check_token(request)
    memory = load_memory()
    return JSONResponse({"memory": memory})


@app.post("/memory")
async def save_memory_endpoint(request: Request):
    """Save a memory. Body: {"key": "meeting", "value": "3pm tomorrow"}"""
    check_token(request)
    body  = await request.json()
    key   = body.get("key",   "").strip()
    value = body.get("value", "").strip()
    if not key or not value:
        raise HTTPException(status_code=400, detail="key and value required")
    set_preference(key, value)
    return JSONResponse({"saved": True, "key": key, "value": value})


@app.get("/screen")
async def screen_endpoint(request: Request):
    """Capture and analyze current PC screen."""
    check_token(request)
    description = analyze_screen("Describe what is on the screen in one short sentence.")
    return JSONResponse({"description": description})


@app.get("/audio/{filename}")
async def serve_audio(filename: str, request: Request):
    """Serve generated audio files to phone."""
    check_token(request)
    path = os.path.join(AUDIO_DIR, filename)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Audio not found")
    return FileResponse(path, media_type="audio/mpeg")


# ─────────────────────────────────────────────
# Run server
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print(f"Sweety server starting on {SERVER_HOST}:{SERVER_PORT}")
    print(f"Phone connect to: http://100.85.175.18:{SERVER_PORT}")
    print(f"Token: {SECRET_TOKEN}")
    uvicorn.run(app, host=SERVER_HOST, port=SERVER_PORT)