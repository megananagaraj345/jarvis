"""Built-in PC commands: time, date, weather, system, volume, screenshot, notes, power."""
import datetime, os, re, subprocess, sys, urllib.parse
import psutil, requests
import config

T = config.USER_TITLE
NOTES = os.path.join(os.path.expanduser("~"), "jarvis_notes.txt")

def r(text, action=None):
    return {"reply": text, "action": action}

def press(k, n=1):
    import pyautogui
    for _ in range(n):
        pyautogui.press(k)

def power(act):
    if sys.platform != "win32":
        return
    cmd = {"lock": "rundll32.exe user32.dll,LockWorkStation", "shutdown": "shutdown /s /t 5", "restart": "shutdown /r /t 5"}[act]
    subprocess.Popen(cmd, shell=True)

def handle(low):
    if re.search(r"\bwhat('?s| is)? (the )?time\b|\bcurrent time\b|^time$", low):
        return r(datetime.datetime.now().strftime("It is %I:%M %p, ") + T + ".")
    if re.search(r"\b(today'?s date|what('?s| is) (the )?date|what day)\b", low):
        return r(datetime.datetime.now().strftime("Today is %A, %d %B %Y."))
    if re.search(r"\b(weather|temperature)\b", low):
        try:
            t = requests.get("https://wttr.in/" + urllib.parse.quote(config.CITY or "") + "?format=%l:+%C,+%t", timeout=7).text.strip()
            return r(t)
        except Exception:
            return r("I can't reach the weather service right now.")
    if re.search(r"system status|cpu|ram usage|memory usage|battery", low):
        b = psutil.sensors_battery()
        s = f"CPU {psutil.cpu_percent(interval=0.3):.0f} percent, memory {psutil.virtual_memory().percent:.0f} percent"
        return r(s + (f", battery {b.percent:.0f} percent." if b else "."))
    if re.search(r"volume up|increase (the )?volume|louder", low): press("volumeup", 5); return r("Volume up.")
    if re.search(r"volume down|decrease (the )?volume|lower (the )?volume|quieter", low): press("volumedown", 5); return r("Volume down.")
    if re.search(r"\b(unmute|mute)\b", low): press("volumemute"); return r("Done.")
    if re.search(r"next (song|track)", low): press("nexttrack"); return r("Next track.")
    if re.search(r"previous (song|track)", low): press("prevtrack"); return r("Previous track.")
    if re.search(r"screenshot", low):
        try:
            import pyautogui
            d = os.path.join(os.path.expanduser("~"), "Pictures"); os.makedirs(d, exist_ok=True)
            p = os.path.join(d, datetime.datetime.now().strftime("jarvis_%Y%m%d_%H%M%S.png")); pyautogui.screenshot(p)
            return r("Screenshot saved in your Pictures folder.")
        except Exception:
            return r("I couldn't take the screenshot.")
    m = re.match(r"^(?:take a note|note|remember)\s+(.+)$", low)
    if m:
        open(NOTES, "a", encoding="utf-8").write(datetime.datetime.now().strftime("[%d %b %H:%M] ") + m.group(1) + "\n")
        return r("Noted.")
    if re.search(r"read (my )?notes", low):
        try: return r("Your notes: " + " ".join(open(NOTES, encoding="utf-8").read().splitlines()[-5:]))
        except Exception: return r("You have no notes yet.")
    if re.search(r"lock (my |the )?(computer|pc|laptop|screen)", low): return r("Locking now.", "lock")
    if re.search(r"shut ?down", low): return r(f"Are you sure you want to shut down, {T}? Say yes to confirm.", "confirm_shutdown")
    if re.search(r"\brestart\b|\breboot\b", low): return r(f"Are you sure you want to restart, {T}? Say yes to confirm.", "confirm_restart")
    return None
