# proactive_mode.py
# ═══════════════════════════════════════════════════════════════════════════════
# Proactive Mode for Sweety — She checks on Boss without being asked
# ═══════════════════════════════════════════════════════════════════════════════

import time
import random
from datetime import datetime, timedelta
from threading import Thread, Event

# ── Configuration ──
PROACTIVE_INTERVAL = 1800  # Check every 30 minutes (in seconds)
MIN_SESSION_TIME = 300     # Wait 5 minutes before first proactive message
WATER_REMINDER_INTERVAL = 3600  # Remind to drink water every hour
BREAK_REMINDER_INTERVAL = 7200  # Remind to take break every 2 hours

class ProactiveEngine:
    def __init__(self):
        self.running = False
        self.stop_event = Event()
        self.session_start = datetime.now()
        self.last_proactive_time = time.time()
        self.last_water_reminder = time.time()
        self.last_break_reminder = time.time()
        self.greetings_done = {
            "morning": False,
            "afternoon": False,
            "evening": False,
            "night": False,
        }

    def start(self, speak_callback):
        """Start the proactive engine in background thread."""
        self.speak = speak_callback
        self.running = True
        self.thread = Thread(target=self._loop, daemon=True)
        self.thread.start()
        print("Proactive engine started.")

    def stop(self):
        """Stop the proactive engine."""
        self.running = False
        self.stop_event.set()
        print("Proactive engine stopped.")

    def _loop(self):
        """Main loop — checks conditions and sends proactive messages."""
        while self.running and not self.stop_event.is_set():
            time.sleep(60)  # Check every minute

            if not self.running:
                break

            # Check time-based greetings
            self._check_time_greetings()

            # Check water reminder
            self._check_water_reminder()

            # Check break reminder
            self._check_break_reminder()

            # Check random caring messages
            self._check_random_caring()

    def _check_time_greetings(self):
        """Check if it's time for a greeting."""
        now = datetime.now()
        hour = now.hour

        # Morning greeting (6-10 AM)
        if 6 <= hour < 10 and not self.greetings_done["morning"]:
            self.greetings_done["morning"] = True
            self._speak_random([
                "Good morning Boss! Ready to conquer the day?",
                "Morning Boss! Hope you slept well.",
                "Rise and shine Boss! Let's make today amazing.",
            ], "en")

        # Afternoon greeting (12-2 PM)
        elif 12 <= hour < 14 and not self.greetings_done["afternoon"]:
            self.greetings_done["afternoon"] = True
            self._speak_random([
                "Boss, it's lunchtime. Have you eaten?",
                "Afternoon Boss! Don't forget to take a lunch break.",
                "Hey Boss, it's afternoon already. How's your day going?",
            ], "en")

        # Evening greeting (5-7 PM)
        elif 17 <= hour < 19 and not self.greetings_done["evening"]:
            self.greetings_done["evening"] = True
            self._speak_random([
                "Good evening Boss! How was your day?",
                "Evening Boss! Time to wind down a bit?",
                "Boss, the day's almost over. You did great today!",
            ], "en")

        # Night greeting (9-11 PM)
        elif 21 <= hour < 23 and not self.greetings_done["night"]:
            self.greetings_done["night"] = True
            self._speak_random([
                "Boss, it's getting late. Don't forget to rest.",
                "Night Boss! Make sure to get enough sleep.",
                "Hey Boss, time to wrap up for today. Sleep well!",
            ], "en")

        # Reset greetings at midnight
        if hour == 0:
            self.greetings_done = {k: False for k in self.greetings_done}

    def _check_water_reminder(self):
        """Remind Boss to drink water."""
        if time.time() - self.last_water_reminder >= WATER_REMINDER_INTERVAL:
            self.last_water_reminder = time.time()
            self._speak_random([
                "Boss, drink some water. Stay hydrated!",
                "Hey Boss, when was the last time you drank water?",
                "Boss, your body needs water. Take a sip!",
            ], "en")

    def _check_break_reminder(self):
        """Remind Boss to take a break from screen."""
        if time.time() - self.last_break_reminder >= BREAK_REMINDER_INTERVAL:
            self.last_break_reminder = time.time()
            self._speak_random([
                "Boss, you've been working for 2 hours. Take a 5-minute break?",
                "Hey Boss, stretch your legs. Your eyes need rest too.",
                "Boss, time for a quick break. Stand up and move around!",
            ], "en")

    def _check_random_caring(self):
        """Random caring messages."""
        # Only if enough time has passed and random chance
        if time.time() - self.last_proactive_time >= PROACTIVE_INTERVAL:
            if random.random() < 0.3:  # 30% chance every 30 minutes
                self.last_proactive_time = time.time()
                self._speak_random([
                    "Boss, everything okay? I'm here if you need anything.",
                    "Hey Boss, just checking in. How are you feeling?",
                    "Boss, remember I'm always here to help. Just say my name.",
                    "Boss, is there anything I can do for you right now?",
                    "Hey Boss, you're doing great. Keep it up!",
                ], "en")

    def _speak_random(self, messages, lang):
        """Speak a random message from the list."""
        if self.speak:
            msg = random.choice(messages)
            print(f"[PROACTIVE] {msg}")
            self.speak(msg, lang)


# ── Singleton instance ──
proactive = ProactiveEngine()

# ── Convenience functions ──
def start_proactive_mode(speak_callback):
    """Start proactive mode with the given speak function."""
    proactive.start(speak_callback)

def stop_proactive_mode():
    """Stop proactive mode."""
    proactive.stop()
