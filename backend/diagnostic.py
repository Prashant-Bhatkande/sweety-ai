# diagnostic.py
# Find exactly why sweety_v2.py crashes

import sys
import traceback

print("="*60)
print("  SWEETY v2 DIAGNOSTIC")
print("="*60)

# Try importing each module one by one
modules_to_test = [
    ("speech_recognition", "sr"),
    ("winsound", None),
    ("ollama", None),
    ("tts", "speak, stop_speaking"),
    ("brain", "ask_fast, ask_smart"),
    ("memory", "get_preference, set_preference, load_memory, save_memory"),
    ("memory_engine", "handle_memory"),
    ("executor", "open_target"),
    ("language", "detect_language"),
    ("access_control", "is_boss, is_enrolled, enroll_boss"),
    ("screen", "handle_screen, start_screen_watcher"),
    ("search", "handle_search, is_search_query"),
    ("interrupt", "interrupt, reset"),
    ("interrupt_listener", "start_interrupt"),
    ("safety", "confirm_action, is_dangerous"),
    ("tools", "open_chrome, open_youtube, open_first_video, open_vs_code, open_folder, run_python_file, close_target, shutdown_pc, restart_pc, sleep_pc"),
    ("project_manager", "handle_project_command, pm"),
    ("business_partner", "handle_business_command, bp"),
    ("semantic_memory", "remember_conversation, get_memory_context, get_boss_profile, add_memory_fact, get_memory_stats"),
    ("ai_fallback", "smart_generate, get_ai_status, enable_cloud_ai"),
    ("file_intelligence", "find_recent_python_files, find_file_by_name, get_work_summary, suggest_next_task"),
    ("session_report", "log_command, log_error, log_tool_use, log_ai_call, log_language, set_session_mode, generate_and_save_report, get_session_summary"),
    ("companion_mode", "handle_companion_message, get_boss_mood, get_mood_trend, enable_anime_avatar, disable_anime_avatar"),
]

for module_name, expected in modules_to_test:
    try:
        mod = __import__(module_name)
        if expected:
            parts = expected.split(", ")
            all_found = True
            for part in parts:
                if not hasattr(mod, part):
                    print(f"  ⚠️  {module_name}: imported but missing '{part}'")
                    all_found = False
            if all_found:
                print(f"  ✅ {module_name}: OK")
        else:
            print(f"  ✅ {module_name}: OK")
    except ImportError as e:
        print(f"  ❌ {module_name}: {e}")
    except Exception as e:
        print(f"  ❌ {module_name}: {type(e).__name__}: {e}")

print("\n" + "="*60)
print("  Testing sweety_v2.py imports...")
print("="*60)

try:
    import sweety_v2
    print("  ✅ sweety_v2 imported successfully")
    print(f"  Module contents: {dir(sweety_v2)}")
except Exception as e:
    print(f"  ❌ sweety_v2 import FAILED")
    traceback.print_exc()

print("\n" + "="*60)
print("  Testing voice_sweety.py imports...")
print("="*60)

try:
    import voice_sweety
    print("  ✅ voice_sweety imported successfully")
except Exception as e:
    print(f"  ❌ voice_sweety import FAILED")
    traceback.print_exc()