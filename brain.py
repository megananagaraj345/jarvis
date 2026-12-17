import config
_h = []
SYS = (f"You are JARVIS, a witty, concise voice assistant. Address the user as '{config.USER_TITLE}'. "
       "Reply in at most 3 short sentences, plain text only, no markdown, no emojis.")

def ask(text):
    try:
        import ollama
        _h.append({"role": "user", "content": text}); del _h[:-12]
        r = ollama.chat(model=config.MODEL, messages=[{"role": "system", "content": SYS}] + _h)["message"]["content"].strip()
        _h.append({"role": "assistant", "content": r})
        return r
    except Exception:
        return f"My AI brain is offline, {config.USER_TITLE}. Please make sure Ollama is running."
