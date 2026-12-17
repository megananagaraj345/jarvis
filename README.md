# JARVIS - free voice assistant with a live dashboard

Voice-controlled Windows assistant: sci-fi dashboard, clap-to-wake, plays YouTube songs inside the dashboard, opens apps and websites, remembers the conversation, and answers questions offline with Ollama.

## Install (Windows)
1. Download this repo (Code > Download ZIP) and extract it to a new folder.
2. Double-click `INSTALL_WINDOWS.bat` (once).
3. Double-click `START_JARVIS.bat`, open Chrome/Edge, click INITIALIZE, allow the microphone.

Or download `JARVIS.exe` from **Releases** (you still need Ollama and `ollama pull llama3.2:3b` for AI chat).

## Commands
- "Jarvis, open YouTube and play Butta Bomma song" / "play it"
- "open ChatGPT / WhatsApp / Chrome / Notepad / Spotify ..."
- "pause", "resume", "stop" (stops media), "stop Jarvis" (sleep; clap twice to wake)

Settings (name, language, model, city) are in `config.py`.
