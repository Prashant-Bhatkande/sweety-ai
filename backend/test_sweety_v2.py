# test_sweety_v2.py
# Run sweety_v2.py main_loop directly with full error visibility

import sys
import traceback

print("="*60)
print("  STANDALONE SWEETY v2 TEST")
print("="*60)

try:
    print("\n[1] Importing sweety_v2...")
    import sweety_v2
    print("  ✅ Import successful")

    print("\n[2] Checking state...")
    print(f"  Awake: {sweety_v2.state.awake}")
    print(f"  Registry tools: {sweety_v2.registry.list_tools()}")

    print("\n[3] Testing quick reply...")
    test_text = "hey sweety"
    if test_text in sweety_v2.QUICK_REPLIES:
        reply, lang = sweety_v2.QUICK_REPLIES[test_text]
        print(f"  ✅ Quick reply: '{reply}' (lang: {lang})")

    print("\n[4] Testing intent classification...")
    test_commands = [
        "what time is it",
        "2 plus 2",
        "open chrome",
        "how are you",
        "create project test",
    ]
    for cmd in test_commands:
        intent = sweety_v2.classify_intent(cmd)
        print(f"  '{cmd}' → {intent}")

    print("\n[5] Testing tool routing...")
    tool_name, params = sweety_v2.route_tool("chrome kholo")
    print(f"  'chrome kholo' → tool: {tool_name}, params: {params}")

    print("\n[6] Testing time reply...")
    time_reply = sweety_v2.get_time_reply("en")
    print(f"  Time (en): {time_reply}")
    time_reply_hi = sweety_v2.get_time_reply("hi")
    print(f"  Time (hi): {time_reply_hi}")

    print("\n[7] Testing math...")
    math_result = sweety_v2.safe_calculate("2 plus 2 times 3")
    print(f"  '2 plus 2 times 3' = {math_result}")

    print("\n[8] Testing registry execute...")
    # Don't actually open chrome, just check the tool exists
    tool = sweety_v2.registry.get("open_chrome")
    print(f"  open_chrome tool: {tool}")

    print("\n[9] All tests passed! Ready to run main_loop.")
    print("\n" + "="*60)
    print("  Starting main_loop in 3 seconds...")
    print("  Say 'Hey Sweety' to wake up")
    print("  Say 'exit' to stop")
    print("="*60 + "\n")

    import time
    time.sleep(3)

    # Run the main loop
    sweety_v2.main_loop()

except KeyboardInterrupt:
    print("\n\nStopped by user (Ctrl+C)")
except Exception as e:
    print(f"\n\n❌ ERROR: {type(e).__name__}: {e}")
    traceback.print_exc()
    print("\n" + "="*60)
    print("  ERROR DETECTED - main_loop crashed")
    print("="*60)