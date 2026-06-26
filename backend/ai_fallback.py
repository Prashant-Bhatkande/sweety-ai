# ai_fallback.py
# ═══════════════════════════════════════════════════════════════════════════════
# AI FALLBACK SYSTEM for Sweety
# When local models fail, use cloud APIs (Groq, Google AI)
# ═══════════════════════════════════════════════════════════════════════════════

import os
import json
import time
from typing import Optional, Dict, List
from dataclasses import dataclass

# Try to import optional dependencies
try:
    import groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False

try:
    import google.generativeai as genai
    GOOGLE_AVAILABLE = True
except ImportError:
    GOOGLE_AVAILABLE = False

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

from config_v2 import MODELS

@dataclass
class FallbackResult:
    text: str
    provider: str
    model: str
    latency_ms: float
    success: bool
    error: Optional[str] = None

class AIFallback:
    """
    Fallback AI system that tries multiple providers.
    Priority: Local (Ollama) → Groq → Google AI → Error message
    """

    def __init__(self):
        self.providers = {}
        self._init_providers()
        self.last_provider = "local"
        self.fallback_count = 0

    def _init_providers(self):
        """Initialize available providers."""
        # Groq
        groq_config = MODELS.get("fallback_groq", {})
        if groq_config.get("enabled") and GROQ_AVAILABLE:
            api_key = groq_config.get("api_key") or os.getenv("GROQ_API_KEY")
            if api_key:
                self.providers["groq"] = {
                    "client": groq.Groq(api_key=api_key),
                    "model": groq_config.get("name", "llama3-70b-8192"),
                    "enabled": True
                }

        # Google AI
        google_config = MODELS.get("fallback_google", {})
        if google_config.get("enabled") and GOOGLE_AVAILABLE:
            api_key = google_config.get("api_key") or os.getenv("GOOGLE_API_KEY")
            if api_key:
                genai.configure(api_key=api_key)
                self.providers["google"] = {
                    "model": genai.GenerativeModel(google_config.get("name", "gemini-pro")),
                    "enabled": True
                }

    def generate(self, messages: List[Dict], max_tokens: int = 500, 
                 temperature: float = 0.7, try_local_first: bool = True) -> FallbackResult:
        """
        Generate response, trying providers in order.

        Args:
            messages: List of {"role": "system"/"user"/"assistant", "content": str}
            max_tokens: Maximum tokens to generate
            temperature: Randomness (0.0-1.0)
            try_local_first: Whether to try local Ollama first

        Returns:
            FallbackResult with text and metadata
        """
        start_time = time.time()

        # Try local first
        if try_local_first:
            try:
                from brain import ask_fast
                result = ask_fast(messages)
                latency = (time.time() - start_time) * 1000
                self.last_provider = "local"
                return FallbackResult(
                    text=result,
                    provider="local",
                    model=MODELS.get("fast", {}).get("name", "phi4-mini"),
                    latency_ms=latency,
                    success=True
                )
            except Exception as e:
                print(f"Local AI failed: {e}")

        # Try Groq
        if "groq" in self.providers:
            try:
                result = self._call_groq(messages, max_tokens, temperature)
                latency = (time.time() - start_time) * 1000
                self.last_provider = "groq"
                self.fallback_count += 1
                return FallbackResult(
                    text=result,
                    provider="groq",
                    model=self.providers["groq"]["model"],
                    latency_ms=latency,
                    success=True
                )
            except Exception as e:
                print(f"Groq failed: {e}")

        # Try Google
        if "google" in self.providers:
            try:
                result = self._call_google(messages, max_tokens, temperature)
                latency = (time.time() - start_time) * 1000
                self.last_provider = "google"
                self.fallback_count += 1
                return FallbackResult(
                    text=result,
                    provider="google",
                    model="gemini-pro",
                    latency_ms=latency,
                    success=True
                )
            except Exception as e:
                print(f"Google AI failed: {e}")

        # All failed
        latency = (time.time() - start_time) * 1000
        return FallbackResult(
            text="Sorry Boss, my brain is having trouble connecting. Please check your internet or try again later.",
            provider="none",
            model="none",
            latency_ms=latency,
            success=False,
            error="All AI providers failed"
        )

    def _call_groq(self, messages: List[Dict], max_tokens: int, temperature: float) -> str:
        """Call Groq API."""
        client = self.providers["groq"]["client"]
        model = self.providers["groq"]["model"]

        # Convert messages to Groq format
        groq_messages = []
        for msg in messages:
            groq_messages.append({
                "role": msg.get("role", "user"),
                "content": msg.get("content", "")
            })

        response = client.chat.completions.create(
            model=model,
            messages=groq_messages,
            max_tokens=max_tokens,
            temperature=temperature
        )

        return response.choices[0].message.content

    def _call_google(self, messages: List[Dict], max_tokens: int, temperature: float) -> str:
        """Call Google AI API."""
        model = self.providers["google"]["model"]

        # Convert to Google format (simple prompt)
        prompt = ""
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            if role == "system":
                prompt += f"Instructions: {content}\n\n"
            else:
                prompt += f"{role}: {content}\n"

        response = model.generate_content(
            prompt,
            generation_config={
                "max_output_tokens": max_tokens,
                "temperature": temperature
            }
        )

        return response.text

    def get_status(self) -> Dict:
        """Get status of all providers."""
        return {
            "local": {"available": True, "last_used": self.last_provider == "local"},
            "groq": {"available": "groq" in self.providers, "configured": bool(os.getenv("GROQ_API_KEY"))},
            "google": {"available": "google" in self.providers, "configured": bool(os.getenv("GOOGLE_API_KEY"))},
            "fallback_count": self.fallback_count,
            "last_provider": self.last_provider
        }

    def enable_provider(self, provider: str, api_key: str = None):
        """Enable a provider with API key."""
        if provider == "groq":
            os.environ["GROQ_API_KEY"] = api_key or os.getenv("GROQ_API_KEY", "")
            self._init_providers()
        elif provider == "google":
            os.environ["GOOGLE_API_KEY"] = api_key or os.getenv("GOOGLE_API_KEY", "")
            self._init_providers()

# Global instance
ai_fallback = AIFallback()

# ── Convenience functions ──

def smart_generate(messages: List[Dict], max_tokens: int = 500, 
                   temperature: float = 0.7) -> str:
    """Generate with automatic fallback."""
    result = ai_fallback.generate(messages, max_tokens, temperature)
    return result.text

def get_ai_status() -> Dict:
    """Get AI provider status."""
    return ai_fallback.get_status()

def enable_cloud_ai(provider: str, api_key: str):
    """Enable a cloud AI provider."""
    ai_fallback.enable_provider(provider, api_key)