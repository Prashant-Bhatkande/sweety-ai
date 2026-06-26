# crash_test.py
# Find exactly which line crashes in sweety_v2_standalone.py

import sys
import traceback

print("="*60)
print("  CRASH ISOLATION TEST")
print("="*60)

# Test 1: Basic imports
print("\n[1] Testing basic imports...")
try:
    import speech_recognition as sr
    import winsound
    import time
    import random
    print("  ✅ Basic imports OK")
except Exception as e:
    print(f"  ❌ Basic imports FAILED: {e}")
    traceback.print_exc()
    sys.exit(1)

# Test 2: pygame import (TTS uses this)
print("\n[2] Testing pygame import...")
try:
    import pygame
    print(f"  ✅ pygame {pygame.version.ver} OK")
except Exception as e:
    print(f"  ❌ pygame FAILED: {e}")
    traceback.print_exc()

# Test 3: ollama import
print("\n[3] Testing ollama import...")
try:
    import ollama
    print("  ✅ ollama OK")
except Exception as e:
    print(f"  ❌ ollama FAILED: {e}")
    traceback.print_exc()

# Test 4: Import tts module (this initializes pygame audio)
print("\n[4] Testing tts module import...")
try:
    from tts import speak, stop_speaking
    print("  ✅ tts module OK")
except Exception as e:
    print(f"  ❌ tts module FAILED: {e}")
    traceback.print_exc()

# Test 5: Try to speak (this might crash due to pygame audio conflict)
print("\n[5] Testing speak() function...")
try:
    speak("Test", "en")
    print("  ✅ speak() OK")
except Exception as e:
    print(f"  ❌ speak() FAILED: {e}")
    traceback.print_exc()

# Test 6: Import brain (uses ollama)
print("\n[6] Testing brain module import...")
try:
    from brain import ask_fast
    print("  ✅ brain module OK")
except Exception as e:
    print(f"  ❌ brain module FAILED: {e}")
    traceback.print_exc()

# Test 7: Import access_control (uses resemblyzer)
print("\n[7] Testing access_control module import...")
try:
    from access_control import is_boss, is_enrolled
    print("  ✅ access_control OK")
except Exception as e:
    print(f"  ❌ access_control FAILED: {e}")
    traceback.print_exc()

# Test 8: Import screen (uses LLaVA)
print("\n[8] Testing screen module import...")
try:
    from screen import start_screen_watcher
    print("  ✅ screen module OK")
except Exception as e:
    print(f"  ❌ screen module FAILED: {e}")
    traceback.print_exc()

# Test 9: Start screen watcher (this might crash)
print("\n[9] Testing start_screen_watcher()...")
try:
    start_screen_watcher()
    print("  ✅ start_screen_watcher() OK")
except Exception as e:
    print(f"  ❌ start_screen_watcher() FAILED: {e}")
    traceback.print_exc()

# Test 10: Import interrupt_listener
print("\n[10] Testing interrupt_listener module import...")
try:
    from interrupt_listener import start_interrupt
    print("  ✅ interrupt_listener OK")
except Exception as e:
    print(f"  ❌ interrupt_listener FAILED: {e}")
    traceback.print_exc()

# Test 11: Start interrupt listener (this might crash)
print("\n[11] Testing start_interrupt()...")
try:
    start_interrupt()
    print("  ✅ start_interrupt() OK")
except Exception as e:
    print(f"  ❌ start_interrupt() FAILED: {e}")
    traceback.print_exc()

# Test 12: Microphone
print("\n[12] Testing Microphone...")
try:
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("  ✅ Microphone opened OK")
        recognizer.adjust_for_ambient_noise(source, duration=0.3)
        print("  ✅ Ambient noise adjusted OK")
except Exception as e:
    print(f"  ❌ Microphone FAILED: {e}")
    traceback.print_exc()

print("\n" + "="*60)
print("  ALL TESTS COMPLETE")
print("="*60)