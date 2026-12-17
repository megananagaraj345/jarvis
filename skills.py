"""JARVIS skills: direct video play, open/close many apps & sites, stop. Runs before the old commands."""
import difflib, os, re, shutil, subprocess, sys, urllib.parse, webbrowser
import requests

TITLE = "sir"
WIN = sys.platform == "win32"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"

# name: (windows launch target, process to close or None)
APPS = {
 "notepad": ("notepad", "notepad.exe"), "calculator": ("calc", "CalculatorApp.exe"), "calc": ("calc", "CalculatorApp.exe"),
 "paint": ("mspaint", "mspaint.exe"), "command prompt": ("cmd", "cmd.exe"), "cmd": ("cmd", "cmd.exe"),
 "powershell": ("powershell", "powershell.exe"), "task manager": ("taskmgr", "Taskmgr.exe"),
 "file explorer": ("explorer", None), "explorer": ("explorer", None), "files": ("explorer", None),
 "settings": ("ms-settings:", None), "control panel": ("control", None), "camera": ("microsoft.windows.camera:", "WindowsCamera.exe"),
 "word": ("winword", "WINWORD.EXE"), "excel": ("excel", "EXCEL.EXE"), "powerpoint": ("powerpnt", "POWERPNT.EXE"),
 "outlook": ("outlook", "OUTLOOK.EXE"), "onenote": ("onenote", "ONENOTE.EXE"), "vs code": ("code", "Code.exe"),
 "visual studio code": ("code", "Code.exe"), "chrome": ("chrome", "chrome.exe"), "google chrome": ("chrome", "chrome.exe"),
 "edge": ("msedge", "msedge.exe"), "firefox": ("firefox", "firefox.exe"), "brave": ("brave", "brave.exe"),
 "spotify": ("spotify:", "Spotify.exe"), "whatsapp": ("whatsapp:", "WhatsApp.exe"), "teams": ("msteams:", "ms-teams.exe"),
 "vlc": ("vlc", "vlc.exe"), "snipping tool": ("snippingtool", "SnippingTool.exe"), "clock": ("ms-clock:", None),
 "store": ("ms-windows-store:", None), "calendar": ("outlookcal:", None), "mail": ("outlookmail:", None),
 "discord": ("discord", "Discord.exe"), "zoom": ("zoom", "Zoom.exe"), "telegram": ("telegram", "Telegram.exe"),
 "photos": ("ms-photos:", None), "terminal": ("wt", "WindowsTerminal.exe"), "obs": ("obs64", "obs64.exe"),
}
SITES = {
 "youtube": "https://www.youtube.com", "google": "https://www.google.com", "gmail": "https://mail.google.com",
 "maps": "https://maps.google.com", "google maps": "https://maps.google.com", "whatsapp": "https://web.whatsapp.com",
 "whatsapp web": "https://web.whatsapp.com", "instagram": "https://www.instagram.com", "facebook": "https://www.facebook.com",
 "twitter": "https://x.com", "x": "https://x.com", "linkedin": "https://www.linkedin.com", "github": "https://github.com",
 "chatgpt": "https://chatgpt.com", "claude": "https://claude.ai", "netflix": "https://www.netflix.com",
 "prime video": "https://www.primevideo.com", "hotstar": "https://www.hotstar.com", "amazon": "https://www.amazon.in",
 "flipkart": "https://www.flipkart.com", "spotify": "https://open.spotify.com", "drive": "https://drive.google.com",
 "google drive": "https://drive.google.com", "docs": "https://docs.google.com", "sheets": "https://sheets.google.com",
 "slides": "https://slides.google.com", "translate": "https://translate.google.com", "news": "https://news.google.com",
 "wikipedia": "https://www.wikipedia.org", "stack overflow": "https://stackoverflow.com", "reddit": "https://www.reddit.com",
 "pinterest": "https://www.pinterest.com", "telegram": "https://web.telegram.org", "canva": "https://www.canva.com",
 "meet": "https://meet.google.com", "google meet": "https://meet.google.com", "zomato": "https://www.zomato.com",
 "swiggy": "https://www.swiggy.com", "ola": "https://www.olacabs.com", "irctc": "https://www.irctc.co.in",
 "photos": "https://photos.google.com", "calendar": "https://calendar.google.com", "notion": "https://www.notion.so",
}
ALL = sorted(set(APPS) | set(SITES))


def launch(target):
    if WIN:
        os.startfile(target)
    elif shutil.which(target):
        subprocess.Popen([target], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        raise OSError(target)


def web(url):
    webbrowser.open(url)


MEM = {"query": None}
KEYMAP = {k.replace(" ", ""): k for k in ALL}
REF = re.compile(r"^(it|that|this|that one|this one|the song|that song|the video|that video|the music|music|a song|song|a video|video|again|it again|the same|same one|same song)?$")


def find_video(q):
    """First YouTube result for q -> (id, title). yt-dlp first, page scrape as backup."""
    try:
        import yt_dlp
        with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True, "extract_flat": True, "skip_download": True}) as y:
            info = y.extract_info("ytsearch1:" + q, download=False)
        e = (info.get("entries") or [None])[0]
        if e and e.get("id"):
            return e["id"], e.get("title")
    except Exception:
        pass
    try:
        r = requests.get("https://www.youtube.com/results", params={"search_query": q, "hl": "en"},
                         headers={"User-Agent": UA}, cookies={"CONSENT": "YES+1", "SOCS": "CAI"}, timeout=8)
        m = re.search(r'"videoRenderer":\{"videoId":"([\w-]{11})"', r.text) or re.search(r'"videoId":"([\w-]{11})"', r.text)
        if m:
            return m.group(1), None
    except Exception:
        pass
    return None, None


def clean(arg):
    q = re.sub(r"\b(on|in|from|at)\s+you\s?tube\b", "", arg)
    q = re.sub(r"\byou\s?tube\b", "", q)
    q = re.sub(r"\b(the video|video|videos)\b", "", q)
    q = re.sub(r"^(and|then|me|the|a|an)\s+", "", q.strip())
    return re.sub(r"\s+", " ", q).strip(" ,.")


def play(arg):
    q = clean(arg)
    if REF.match(q):
        q = MEM["query"]
    if not q:
        return {"reply": f"What should I play, {TITLE}?", "action": None}
    MEM["query"] = q
    vid, title = find_video(q)
    if vid:
        return {"reply": f"Playing {(title or q)[:60]}.", "action": "play", "video": vid, "query": q}
    web("https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(q))
    return {"reply": f"I couldn't reach YouTube search, so I opened the results for {q}. Check your internet and that yt-dlp is installed.", "action": None}


def lookup(n):
    n = re.sub(r"\b(the|app|application|software|program|website|site|please)\b", "", n)
    n = re.sub(r"\s+", " ", n).strip(" ,.")
    if n in APPS or n in SITES:
        return n
    if n.replace(" ", "") in KEYMAP:
        return KEYMAP[n.replace(" ", "")]
    m = difflib.get_close_matches(n, ALL, 1, 0.8)
    return m[0] if m else None


def open_target(raw):
    key = lookup(raw)
    if not key:
        q = raw.strip()
        web("https://www.google.com/search?q=" + urllib.parse.quote_plus(q))
        return {"reply": f"I couldn't find an app called {q}, {TITLE}, so I searched the web for it.", "action": None}
    if key in APPS:
        try:
            launch(APPS[key][0])
            return {"reply": f"Opening {key}.", "action": None}
        except Exception:
            if key not in SITES:
                return {"reply": f"{key} doesn't seem to be installed on this computer.", "action": None}
    web(SITES[key])
    return {"reply": f"Opening {key}.", "action": None}


def close_app(raw):
    key = lookup(raw)
    proc = APPS.get(key, (None, None))[1] if key else None
    if not proc:
        return {"reply": f"I don't know how to close {raw}, {TITLE}.", "action": None}
    try:
        cmd = ["taskkill", "/IM", proc, "/F"] if WIN else ["pkill", "-f", proc.split(".")[0]]
        ok = subprocess.run(cmd, capture_output=True).returncode == 0
    except Exception:
        ok = False
    return {"reply": f"Closed {key}." if ok else f"{key} isn't running.", "action": None}


def handle(low):
    low = re.sub(r"\b(jarvis|please|hey|can you|could you|would you)\b", "", low)
    low = re.sub(r"\s+", " ", low).strip(" ,.?!")
    if not low:
        return None
    if re.match(r"^(stop|quiet|be quiet|shut up|goodbye|good bye|enough|cancel)\b", low):
        return {"reply": "Okay.", "action": "stop"}
    m = re.match(r"^(close|quit|exit|kill)\s+(.+)$", low)
    if m:
        return close_app(m.group(2))
    m = re.match(r"^(?:(?:open|launch|start|go to)\s+[\w ]{1,20}?\s+(?:and|then)\s+)?(?:play|watch)\b\s*(.*)$", low)
    if m:
        return play(m.group(1))
    if re.match(r"^(open|start|launch|show)\b", low) and re.search(r"\b(video|videos|song|songs|trailer|reel|movie)\b", low):
        return play(re.sub(r"^(open|start|launch|show)\s+", "", low))
    if (re.search(r"\b(song|video|movie|trailer)$", low) and len(low.split()) <= 7
            and not re.match(r"^(tell|what|who|how|why|when|where|is|are|can|do|does|search|open|go)\b", low)):
        MEM["query"] = clean(low)
        return {"reply": f"Got it, {MEM['query']}. Say play it whenever you're ready.", "action": None}
    m = re.match(r"^(?:search|google)\s+(?:for\s+)?(.+?)(?:\s+on\s+(you\s?tube|google))?$", low)
    if m:
        q, where = m.group(1), m.group(2) or ""
        base = "https://www.youtube.com/results?search_query=" if "tube" in where else "https://www.google.com/search?q="
        web(base + urllib.parse.quote_plus(q))
        return {"reply": f"Searching for {q}.", "action": None}
    m = re.match(r"^(?:open|launch|start|run|go to)\s+(.+)$", low)
    if m:
        rest = m.group(1)
        parts = re.split(r"\s+(?:and|then)\s+", rest)
        if len(parts) > 1 and all(lookup(p) for p in parts):
            for p in parts:
                open_target(p)
            return {"reply": "Opening " + " and ".join(parts) + ".", "action": None}
        return open_target(rest)
    return None
