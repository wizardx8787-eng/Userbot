import os
import re
import html
import json
import time
import glob
import random
import asyncio
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime
from telethon import TelegramClient, events, functions, types
from telethon.sessions import StringSession
from telethon.errors import FloodWaitError, MessageNotModifiedError
from deep_translator import GoogleTranslator
from gtts import gTTS
import yt_dlp

# ==========================================
# ⚙️ RAILWAY ENVIRONMENT VARIABLES
# (NEVER paste your keys here — add them in Railway Variables!)
# ==========================================
API_ID = int(os.environ.get("API_ID", 36734674))
API_HASH = os.environ.get("API_HASH", "818df1a4215ea58c4f9ffd91329348d2")
STRING_SESSION = os.environ.get("STRING_SESSION", "1BVtsOMMBu0D4bU6rwZSK9LPmLBk04dxctA6hDtpVgqoRN_5jVouOTTQRA7n-aceA8DFvphCeYvFmxv34vag3eZUSO6O3NUyjCXWVs433jYsdhQW4fHlxkCTKbmex4TsIo8ee5pJKkt212EgMBE7G3ZhqxLwsGfier4LMpBuTSDHBs0MUiXBqqEi_zFWx-zxLDXYjXkSeAt9Zfg1gnsak4ZncJfD7gVcv7KcpsJ8M3Gzzg-wJAUNF5SVZCucZSdau6yeWoL2CoQFwSrVIUyll4bxqdAilNukQyAmYx3LIaU-o0kEniXN1U4NIg7vgqNdpUQYVI5mgrhHw2JoufUxD3cijjf8fNwc=")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")  # Optional: Add in Railway Variables for .ai

if not API_ID or not API_HASH or not STRING_SESSION:
    raise SystemExit("❌ Missing API_ID, API_HASH, or STRING_SESSION in Railway Variables!")

client = TelegramClient(
    StringSession(STRING_SESSION),
    API_ID,
    API_HASH,
    connection_retries=None,
    auto_reconnect=True,
)

# ==========================================
# 🔤 BOLD FULL-CAPS PREMIUM FONT CONVERTER
# ==========================================
BOLD_CAPS_MAP = str.maketrans(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789",
    "𝗔𝗕𝗖𝗗𝗘𝗙𝗚𝗛𝗜𝗝𝗞𝗟𝗠𝗡𝗢𝗣𝗤𝗥𝗦𝗧𝗨𝗩𝗪𝗫𝗬𝗭𝗔𝗕𝗖𝗗𝗘𝗙𝗚𝗛𝗜𝗝𝗞𝗟𝗠𝗡𝗢𝗣𝗤𝗥𝗦𝗧𝗨𝗩𝗪𝗫𝗬𝗭𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵",
)

BOSS_TAG = "𝐁𝐎𝐒𝐒"
OWNER_NAME = "𝗞𝗥𝗜𝗦𝗛"


def fc(text: str) -> str:
    """Convert any text into big, bold, premium FULL-CAPS font."""
    if not text:
        return ""
    return str(text).translate(BOLD_CAPS_MAP)


# ==========================================
# ⚡ ULTRA-FAST SPAM SETTINGS
# ==========================================
SPAM_BATCH_SIZE = 25  # Sends 25 messages/stickers at once per burst

# ==========================================
# 📝 CUSTOM .RAD (RAID) TEXT LIST
# Add as many lines as you want (even 200+); each line sends as a separate message
# ==========================================
RAD_MESSAGES = [
    "Put your first custom text here...",
    "Put your second custom text here...",
    "Put your third custom text here...",
    "Put your fourth custom text here...",
]

# ==========================================
# 🎨 CUSTOM STICKERS LIST (Saved Messages IDs)
# Use .addstk on any sticker in any chat to add live, OR paste Saved Messages IDs here
# ==========================================
CUSTOM_STICKERS = [
    # Example: 1024, 1025, 1026
]

# ==========================================
# 🧩 WORDSEEK SOLVER ENGINE (4, 5, 6 LETTER WORDS)
# ==========================================
_BUILTIN_WORDS = {
    4: (
        "able acid aged also area army away baby back ball band bank base bath bear beat been beer bell belt "
        "best bill bird blow blue boat body bomb bond bone book boom born boss both bowl bulk burn bush busy "
        "call calm came camp card care case cash cast cell chat chip city club coal coat code cold come cook "
        "cool cope copy core cost crew crop dark data date dawn days dead deal dean dear debt deep deny desk "
        "dial dick diet disc disk does done door dose down draw drew drop drug dual duke dust duty each earn "
        "ease east easy edge else even ever evil exit face fact fail fair fall farm fast fate fear feed feel "
        "feet fell felt file fill film find fine fire firm fish five flat flow food foot ford form fort four "
        "free from fuel full fund gain game gate gave gear gene gift girl give glad goal goes gold golf gone "
        "good gray grew grey grow gulf hair half hall hand hang hard harm hate have head hear heat held hell "
        "help here hero high hill hire hold hole holy home hope host hour huge hung hunt hurt idea inch into "
        "iron item jack jane jean john join jump jury just keen keep kent kept kick kill kind king knee knew "
        "know lack lady laid lake land lane last late lead left less life lift like line link list live load "
        "loan lock logo long look lord lose loss lost love luck made mail main make male many mark mass matt "
        "meal mean meat meet menu mere mike mile milk mill mind mine miss mode mood moon more most move much "
        "must name navy near neck need news next nice nick nine none nose note okay once only onto open oral "
        "over pace pack page paid pain pair palm park part pass past path peak pick pink pipe plan play plot "
        "plug plus poll pool poor port post pull pure push race rail rain rank rare rate read real rear rely "
        "rent rest rice rich ride ring rise risk road rock role roll roof room root rose rule rush ruth safe "
        "said sake sale salt same sand save seat seed seek seem seen self sell send sent sept ship shop shot "
        "show shut sick side sign site size skin slip slow snow soft soil sold sole some song soon sort soul "
        "spot star stay step stop such suit sure take tale talk tall tank tape task team tech tell tend term "
        "test text than that them then they thin this thus till time tiny told toll tone tony took tool tour "
        "town tree trip true tune turn twin type unit upon used user vary vast very vice view vote wage wait "
        "wake walk wall want ward warm wash wave ways weak wear week well went were west what when whom wide "
        "wife wild will wind wine wing wire wise wish with wood word wore work yard yeah year your zero zone"
    ).split(),
    5: (
        "about above abuse actor acute admit adopt adult after again agent agree ahead alarm album alert alike "
        "alive allow alone along alter among anger angle angry apart apple apply arena argue arise array aside "
        "asset audio audit avoid award aware badly baker bases basic basis beach began begin begun being below "
        "bench billy birth black blame blind block blood board boost booth bound brain brand bread break breed "
        "brief bring broad broke brown build built buyer cable calif carry catch cause chain chair chart chase "
        "cheap check chest chief child china chose civil claim class clean clear click clock close coach coast "
        "could count court cover craft crane crash cream crime cross crowd crown curve cycle daily dance dated "
        "dealt death debut delay depth doing doubt dozen draft drama drawn dream dress drill drink drive drove "
        "dying eager early earth eight elite empty enemy enjoy enter entry equal error event every exact exist "
        "extra faith false fault fiber field fifth fifty fight final first fixed flash fleet floor fluid focus "
        "force forth forty forum found frame frank fraud fresh front fruit fully funny giant given glass globe "
        "going grace grade grand grant grass great green gross group grown guard guess guest guide happy harry "
        "heart heavy hence henry horse hotel house human ideal image index inner input issue japan jimmy joint "
        "jones judge known label large laser later laugh layer learn lease least leave legal level lewis light "
        "limit links lives local logic loose lower lucky lunch lying magic major maker march maria match maybe "
        "mayor meant media metal might minor minus mixed model money month moral motor mount mouse mouth movie "
        "music needs never newly night noise north noted novel nurse occur ocean offer often order other ought "
        "paint panel paper party peace peter phase phone photo piece pilot pitch place plain plane plant plate "
        "point pound power press price pride prime print prior prize proof proud prove queen quick quiet quite "
        "radio raise range rapid ratio reach react ready refer right rival river robin roger roman rough round "
        "route royal rural scale scene scope score sense serve seven shall shape share sharp sheet shelf shell "
        "shift shirt shock shoot short shown sight since sixth sixty sized skill slate sleep slide small smart "
        "smile smith smoke solid solve sorry sound south space spare speak speed spend spent split spoke sport "
        "staff stage stake stand start state steam steel stick still stock stone stood store storm story strip "
        "stuck study stuff style sugar suite super sweet table taken taste taxes teach teeth terry texas thank "
        "theft their theme there these thick thing think third those three threw throw tight times tired title "
        "today topic total touch tough tower track trade train treat trend trial tried tries truck truly trust "
        "truth twice under undue union unity until upper upset urban usage usual valid value video virus visit "
        "vital voice waste watch water wheel where which while white whole whose woman women world worry worse "
        "worst worth would wound write wrong wrote yield young youth"
    ).split(),
    6: (
        "abroad accept access across acting action active actual advice advise affair affect afford afraid agency "
        "agenda almost always amount animal annual answer anyone anyway appeal appear around arrive artist aspect "
        "assess assist assume attack attend august author avenue backed barely barrel basket battle beaten became "
        "become before behalf behind belief belong berlin better beyond bishop border bottle bottom bought branch "
        "breath bridge bright broken budget burden bureau button camera cancer cannot carbon career castle casual "
        "caught center centre chance change charge choice choose chosen church circle client closed closer coffee "
        "column combat coming common comply copper corner costed county couple course covers create credit crisis "
        "custom damage danger dealer debate decade decide defeat defend define degree demand depend deputy desert "
        "design desire detail detect device differ dinner direct doctor dollar domain double driven driver during "
        "easily eating editor effect effort eighth either eleven emerge empire employ enable ending energy engage "
        "engine enough ensure entire entity equity escape estate ethnic exceed except excess expand expect expert "
        "export extend extent fabric facing factor failed fairly fallen family famous father fellow female figure "
        "filing finger finish fiscal flight flying follow forced forest forget formal format former foster fought "
        "fourth french friend future garden gather gender german global golden ground growth guilty handed handle "
        "happen hardly headed health height hidden holder honest impact import income indeed injury inside intend "
        "intent invest island itself jersey joseph junior killed labour latest latter launch lawyer leader league "
        "leaves legacy length lesson letter lights likely linked liquid listen little living losing lucent luxury "
        "mainly making manage manner manual margin marine marked market martin master matter mature medium member "
        "memory mental merely merger method middle miller mining minute mirror mobile modern modest module moment "
        "morris mostly mother motion moving murder museum mutual myself narrow nation native nature nearby nearly "
        "nights nobody normal notice notion number object obtain office offset online option orange origin output "
        "oxford packed palace parent partly patent people period permit person phrase picked planet player please "
        "plenty pocket police policy prefer pretty prince prison profit proper proven public pursue raised random "
        "rarely rather rating reader really reason recall recent record reduce reform regard regime region relate "
        "relief remain remote remove repair repeat replay report rescue resort result retail retain return reveal "
        "review reward riding rising robust ruling safety salary sample saving saying scheme school screen search "
        "season second secret sector secure seeing select seller senior series server settle severe sexual should "
        "signal silent silver simple simply singer single sister slight smooth social solely sought source soviet "
        "speech spirit spoken spread spring square stable status steady stolen strain strand stream street stress "
        "strict strike string strong struck studio submit sudden suffer summer summit supply surely survey switch "
        "symbol system taking talent target taught tenant tender tennis thanks theory thirty though threat thrown "
        "ticket timely timing tissue toward travel treaty trying twelve twenty unable unique united unless unlike "
        "update useful valley varied vendor versus victim vision visual volume walker wealth weekly weight wholly "
        "window winner winter within wonder worker Wright writer yellow"
    ).split(),
}


def _load_wordseek_dict():
    words = {4: set(_BUILTIN_WORDS[4]), 5: set(_BUILTIN_WORDS[5]), 6: set(_BUILTIN_WORDS[6])}
    for path in ("/usr/share/dict/words", "/usr/share/dict/american-english"):
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        w = line.strip()
                        if len(w) in (4, 5, 6) and w.isascii() and w.isalpha() and w.islower():
                            words[len(w)].add(w)
            except Exception:
                pass
    return {k: sorted(v) for k, v in words.items()}


WORDSEEK_DICT = _load_wordseek_dict()
WS_STARTERS = {4: "rate", 5: "crane", 6: "planet"}
WS_GREEN = {"🟩"}
WS_YELLOW = {"🟨", "🟧"}
WS_GRAY = {"🟥", "⬛", "⬜", "🟫"}
WS_ALL_COLORS = WS_GREEN | WS_YELLOW | WS_GRAY


def _new_ws_session(length=5):
    return {
        "active": True,
        "length": length,
        "greens": {},       # pos -> char
        "yellows": {},      # char -> set of forbidden positions
        "min_counts": {},   # char -> min occurrences
        "max_counts": {},   # char -> exact/max occurrences
        "tried": set(),
    }


def _ws_update_constraints(sess, word, colors):
    word = word.lower()
    sess["tried"].add(word)
    present_counts = Counter()
    gray_chars = set()

    for idx, (ch, col) in enumerate(zip(word, colors)):
        if col == "G":
            sess["greens"][idx] = ch
            present_counts[ch] += 1
        elif col == "Y":
            sess["yellows"].setdefault(ch, set()).add(idx)
            present_counts[ch] += 1
        else:
            gray_chars.add(ch)

    for ch, cnt in present_counts.items():
        if cnt > sess["min_counts"].get(ch, 0):
            sess["min_counts"][ch] = cnt

    for ch in gray_chars:
        exact = present_counts.get(ch, 0)
        if ch not in sess["max_counts"] or exact < sess["max_counts"][ch]:
            sess["max_counts"][ch] = exact


def _ws_best_guess(sess):
    length = sess["length"]
    pool = WORDSEEK_DICT.get(length, [])
    candidates = []
    greens = sess["greens"]
    yellows = sess["yellows"]
    min_c = sess["min_counts"]
    max_c = sess["max_counts"]
    tried = sess["tried"]

    for w in pool:
        if w in tried:
            continue
        ok = True
        for pos, ch in greens.items():
            if w[pos] != ch:
                ok = False
                break
        if not ok:
            continue
        for ch, bad_positions in yellows.items():
            if ch not in w or any(w[p] == ch for p in bad_positions):
                ok = False
                break
        if not ok:
            continue
        wc = Counter(w)
        for ch, mn in min_c.items():
            if wc[ch] < mn:
                ok = False
                break
        if not ok:
            continue
        for ch, mx in max_c.items():
            if wc[ch] > mx:
                ok = False
                break
        if ok:
            candidates.append(w)

    if not candidates:
        return None, 0

    freq = Counter(ch for w in candidates for ch in set(w))
    best = max(candidates, key=lambda w: sum(freq[ch] for ch in set(w)))
    return best, len(candidates)


def _parse_wordseek_feedback(text):
    """Extract (word, colors) tuples from a WordSeek bot reply message."""
    parsed = []
    for line in text.splitlines():
        colors = []
        for ch in line:
            if ch in WS_GREEN:
                colors.append("G")
            elif ch in WS_YELLOW:
                colors.append("Y")
            elif ch in WS_GRAY:
                colors.append("B")
        if len(colors) in (4, 5, 6):
            # Find an alphabetic word matching the length of colors on the same line
            words_in_line = re.findall(r"[A-Za-z]+", line)
            match_word = None
            for w in reversed(words_in_line):
                if len(w) == len(colors):
                    match_word = w.lower()
                    break
            if match_word:
                parsed.append((match_word, colors))
    return parsed


# ==========================================
# 🎛️ GLOBAL TOGGLE STATES (ON / OFF)
# ==========================================
START_TIME = time.time()
SPAM_ACTIVE = False
LIVEBIO_TASK = None
ONLINE_TASK = None

STATE = {
    "autofont": False,
    "autoquote": False,
    "always_online": False,
    "afk": False,
    "afk_reason": fc("BUSY RIGHT NOW"),
    "afk_time": 0.0,
    "afk_notified": {},
    "pmpermit": False,
    "approved_users": set(),
    "pm_warns": {},
    "replyraid_users": set(),
    "autoreact": False,
    "autoreact_emoji": "🔥",
    "delog": False,
    "antiedit": False,
    "kwalert": False,
    "keywords": set(),
    "livebio": False,
    "autofwd_chats": set(),
    "filters": {},
    "msg_cache": {},
    "orig_profile": None,
    "wordseek": {},  # chat_id -> session dict
}


# ==========================================
# 🛡️ SAFE HELPER & DANGER ANIMATION ENGINE
# ==========================================
async def safe_edit(event, text, parse_mode="html"):
    try:
        return await event.edit(text, parse_mode=parse_mode)
    except MessageNotModifiedError:
        return event
    except FloodWaitError as e:
        await asyncio.sleep(e.seconds)
        try:
            return await event.edit(text, parse_mode=parse_mode)
        except Exception:
            return event
    except Exception:
        return event


async def danger_anim(event, title="EXECUTING", delay=0.14):
    """Fast, snappy danger animation before command execution."""
    t = fc(title)
    frames = [
        f"☠️ <b>{BOSS_TAG} • {t}</b>\n<code>[⚡░░░░░░░░░]</code>",
        f"🔥 <b>{BOSS_TAG} • {t}</b>\n<code>[⚡⚡⚡⚡⚡░░░░░]</code>",
        f"⚡ <b>{BOSS_TAG} • {t}</b>\n<code>[⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡]</code>",
    ]
    for f in frames:
        await safe_edit(event, f)
        await asyncio.sleep(delay)


async def ultra_fast_burst(count, coro_factory):
    """Fire messages/stickers in concurrent bursts of 25 at once."""
    global SPAM_ACTIVE
    SPAM_ACTIVE = True
    remaining = count
    while remaining > 0 and SPAM_ACTIVE:
        batch = min(SPAM_BATCH_SIZE, remaining)
        tasks = [coro_factory() for _ in range(batch)]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        max_wait = 0
        for res in results:
            if isinstance(res, FloodWaitError):
                if res.seconds > max_wait:
                    max_wait = res.seconds

        remaining -= batch
        if max_wait > 0:
            await asyncio.sleep(max_wait + 0.5)
        elif remaining > 0:
            await asyncio.sleep(0.05)
    SPAM_ACTIVE = False


def _download_video_sync(url, out_prefix):
    ydl_opts = {
        "outtmpl": f"{out_prefix}.%(ext)s",
        "format": "best[filesize<48M][ext=mp4]/best[ext=mp4]/best",
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "merge_output_format": "mp4",
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        title = info.get("title", "Video")
    files = glob.glob(f"{out_prefix}.*")
    return (files[0] if files else None), title


def _download_song_sync(query, out_prefix):
    ydl_opts = {
        "outtmpl": f"{out_prefix}.%(ext)s",
        "format": "bestaudio[ext=m4a]/bestaudio/best",
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "default_search": "ytsearch1",
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(query, download=True)
        if "entries" in info and info["entries"]:
            info = info["entries"][0]
        title = info.get("title", query)
        uploader = info.get("uploader", "Boss Music")
    files = glob.glob(f"{out_prefix}.*")
    return (files[0] if files else None), title, uploader


def _ask_gemini_sync(prompt_text):
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"
    )
    payload = {
        "contents": [{"parts": [{"text": prompt_text}]}],
        "systemInstruction": {
            "parts": [
                {
                    "text": (
                        "You are a sharp, smart, witty AI assistant inside a Telegram userbot. "
                        "Give clear, direct, accurate, and concise answers without unnecessary filler."
                    )
                }
            ]
        },
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    candidates = body.get("candidates", [])
    if not candidates:
        return "No response generated."
    parts = candidates[0].get("content", {}).get("parts", [])
    return "".join(p.get("text", "") for p in parts).strip() or "Empty response."


def _generate_qr_sync(text, filename):
    encoded = urllib.parse.quote(text)
    url = f"https://api.qrserver.com/v1/create-qr-code/?size=500x500&data={encoded}"
    urllib.request.urlretrieve(url, filename)
    return filename


def _translate_sync(text, lang):
    return GoogleTranslator(source="auto", target=lang).translate(text)


def _tts_sync(text, filename):
    tts = gTTS(text=text, lang="en")
    tts.save(filename)


# ==========================================
# 📖 PREMIUM FULL-CAPS HELP MENU (.help & Saved Messages)
# ==========================================
HELP_TEXT = f"""
╔══════════════════════╗
   ☠️ <b>{BOSS_TAG} • {OWNER_NAME} 𝗩𝟲</b> ☠️
╚══════════════════════╝
<i>({fc("TAP ANY COMMAND TO COPY — BOTH . AND / WORK")})</i>

<b>🧩 {fc("WORDSEEK AUTO-SOLVER (4, 5, 6 LETTERS)")}</b>
• <code>.ws on 4</code> | <code>.ws on 5</code> | <code>.ws on 6</code> — {fc("AUTO-GUESS WORDSEEK")}
• <code>.ws off</code> — {fc("TURN OFF WORDSEEK SOLVER")}
• <code>.ws reset</code> — {fc("RESET CURRENT ROUND")}

<b>⚡ {fc("ULTRA-FAST SPAM & LIVE MANAGER (25X)")}</b>
• <code>.spam &lt;count&gt; &lt;text&gt;</code> — {fc("FAST BOLD CAPS SPAM")}
• <code>.delayspam &lt;sec&gt; &lt;count&gt; &lt;text&gt;</code> — {fc("DELAY SPAM")}
• <code>.rad &lt;count&gt;</code> — {fc("DANGER RAID FROM CUSTOM LIST")}
• <code>.addrad &lt;text&gt;</code> — {fc("ADD 1 OR 200+ RAID LINES LIVE")}
• <code>.clearrad</code> — {fc("CLEAR ALL RAID LINES")}
• <code>.stkspam &lt;count&gt;</code> — {fc("CUSTOM STICKER BURST SPAM")}
• <code>.addstk</code> | <code>.delstk</code> | <code>.getstk</code> — {fc("LIVE STICKER MANAGER")}
• <code>.dmspam &lt;@user&gt; &lt;count&gt; &lt;text&gt;</code> — {fc("DM BURST SPAM")}
• <code>.gcast &lt;text&gt;</code> — {fc("BROADCAST TO ALL GROUPS")}
• <code>.replyraid on</code> | <code>.replyraid off</code> — {fc("AUTO REPLY RAID")}
• <code>.stop</code> — {fc("STOP ALL SPAMS INSTANTLY")}

<b>👑 {fc("PREMIUM STYLE, AI & FLEX")}</b>
• <code>.boss</code> — {fc("PREMIUM ANIMATED BOSS CARD")}
• <code>.font on</code> | <code>.font off</code> — {fc("AUTO BOLD CAPS ON ALL CHATS")}
• <code>.quote on</code> | <code>.quote off</code> — {fc("AUTO BLOCKQUOTE ON ALL CHATS")}
• <code>.online on</code> | <code>.online off</code> — {fc("24/7 ALWAYS ONLINE")}
• <code>.ai &lt;question&gt;</code> — {fc("SMART GEMINI AI")}
• <code>.stats</code> — {fc("ACCOUNT DASHBOARD")}

<b>📥 {fc("MEDIA, MUSIC & TOOLS")}</b>
• <code>.dl &lt;link&gt;</code> — {fc("DOWNLOAD VIDEO (IG/YT/X/FB)")}
• <code>.song &lt;name&gt;</code> — {fc("DOWNLOAD SONG AS AUDIO")}
• <code>.qr &lt;text/link&gt;</code> — {fc("GENERATE QR CODE")}
• <code>.remind &lt;min&gt; &lt;msg&gt;</code> — {fc("SET REMINDER")}
• <code>.save</code> | <code>.q</code> | <code>.tts &lt;text&gt;</code>

<b>☠️ {fc("LOVE, CUTE & DANGER ANIMATIONS")}</b>
• <code>.love</code> | <code>.hug</code> | <code>.heart</code> | <code>.kiss</code>
• <code>.propose</code> | <code>.rose</code> | <code>.slap</code> | <code>.bomb</code> | <code>.moon</code>
• <code>.loading &lt;text&gt;</code> | <code>.type &lt;text&gt;</code> | <code>.hack</code>

<b>🤖 {fc("AUTOMATION & SPY (ON / OFF)")}</b>
• <code>.afk on &lt;reason&gt;</code> | <code>.afk off</code>
• <code>.pmpermit on</code> | <code>.pmpermit off</code> | <code>.approve</code>
• <code>.autoreact on &lt;emoji&gt;</code> | <code>.autoreact off</code>
• <code>.delog on</code> | <code>.delog off</code> — {fc("DELETED MSG LOGGER")}
• <code>.antiedit on</code> | <code>.antiedit off</code> — {fc("EDITED MSG LOGGER")}
• <code>.kwalert on &lt;word&gt;</code> | <code>.kwalert off</code>
• <code>.autofwd on</code> | <code>.autofwd off</code>
• <code>.livebio on</code> | <code>.livebio off</code>
• <code>.filter &lt;word&gt; &lt;reply&gt;</code> | <code>.delfilter &lt;word&gt;</code>

<b>🛠️ {fc("GROUP, ADMIN & UTILITY")}</b>
• <code>.ping</code> | <code>.alive</code> | <code>.purge</code> | <code>.delme &lt;count&gt;</code> | <code>.readall</code>
• <code>.tagall &lt;msg&gt;</code> | <code>.whois</code> | <code>.info</code> | <code>.id</code> | <code>.tr &lt;lang&gt;</code> | <code>.zombies</code>
• <code>.ban</code> | <code>.unban</code> | <code>.mute</code> | <code>.unmute</code> | <code>.pin</code>
• <code>.mock</code> | <code>.fake typing/voice/game</code> | <code>.clone</code> | <code>.revert</code> | <code>.eval</code>
"""


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]help$"))
async def help_cmd(event):
    await danger_anim(event, "LOADING COMMANDS", delay=0.12)
    await safe_edit(event, HELP_TEXT)


# ==========================================
# 🧩 WORDSEEK AUTO-SOLVER COMMANDS (.ws on 4/5/6 | .ws off | .ws reset)
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^[./](?:ws|wordseek)\s+(on|off|reset)(?:\s+(4|5|6))?$"))
async def wordseek_cmd(event):
    action = event.pattern_match.group(1).lower()
    size_str = event.pattern_match.group(2)
    cid = event.chat_id

    if action == "off":
        STATE["wordseek"].pop(cid, None)
        return await safe_edit(event, f"🔴 <b>{BOSS_TAG} • {fc('WORDSEEK SOLVER OFF')}</b>")

    if action == "reset":
        cur = STATE["wordseek"].get(cid)
        length = int(size_str) if size_str else (cur["length"] if cur else 5)
        STATE["wordseek"][cid] = _new_ws_session(length)
        return await safe_edit(
            event,
            f"🔄 <b>{BOSS_TAG} • {fc('WORDSEEK RESET')} ({length} {fc('LETTERS')})</b>",
        )

    # action == "on"
    length = int(size_str) if size_str else 5
    STATE["wordseek"][cid] = _new_ws_session(length)
    starter = WS_STARTERS[length]
    await danger_anim(event, f"WORDSEEK {length}L ON", delay=0.1)
    await safe_edit(
        event,
        f"🧩 <b>{BOSS_TAG} • {fc('WORDSEEK AUTO-SOLVER ON')}</b>\n"
        f"• <b>{fc('MODE')}:</b> <code>{length} {fc('LETTERS')}</code>\n"
        f"• <b>{fc('SENDING STARTER')}:</b> <code>{starter.upper()}</code> ⚡",
    )
    await asyncio.sleep(0.5)
    STATE["wordseek"][cid]["tried"].add(starter)
    await client.send_message(cid, starter)


# ==========================================
# ✨ AUTO BOLD FULL-CAPS (.font) & AUTO QUOTE (.quote)
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]font (on|off)$"))
async def font_toggle(event):
    STATE["autofont"] = event.pattern_match.group(1) == "on"
    status = fc("ON") + " 🟢" if STATE["autofont"] else fc("OFF") + " 🔴"
    await safe_edit(event, f"🔤 <b>{fc('AUTO BOLD CAPS FONT')}:</b> <code>{status}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]quote (on|off)$"))
async def quote_toggle(event):
    STATE["autoquote"] = event.pattern_match.group(1) == "on"
    status = fc("ON") + " 🟢" if STATE["autoquote"] else fc("OFF") + " 🔴"
    await safe_edit(event, f"💬 <b>{fc('AUTO BLOCKQUOTE MODE')}:</b> <code>{status}</code>")


@client.on(events.NewMessage(outgoing=True))
async def auto_style_handler(event):
    if not (STATE["autofont"] or STATE["autoquote"]):
        return
    if not event.raw_text:
        return
    txt = event.raw_text
    if txt.startswith((".", "/")):
        return
    # Do not restyle plain WordSeek guesses when solver is active in this chat
    if event.chat_id in STATE["wordseek"] and txt.isalpha() and len(txt) in (4, 5, 6):
        return
    styled = fc(txt) if STATE["autofont"] else txt
    safe_txt = html.escape(styled)
    if STATE["autoquote"]:
        safe_txt = f"<blockquote>{safe_txt}</blockquote>"
    await safe_edit(event, safe_txt, parse_mode="html")


# ==========================================
# 🟢 24/7 ALWAYS ONLINE (.online on/off)
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]online (on|off)$"))
async def online_toggle(event):
    global ONLINE_TASK
    mode = event.pattern_match.group(1)
    if mode == "on":
        STATE["always_online"] = True
        if not ONLINE_TASK or ONLINE_TASK.done():
            ONLINE_TASK = asyncio.create_task(always_online_loop())
        await safe_edit(event, f"🟢 <b>{fc('24/7 ALWAYS ONLINE')}:</b> <code>{fc('ON')}</code>")
    else:
        STATE["always_online"] = False
        if ONLINE_TASK and not ONLINE_TASK.done():
            ONLINE_TASK.cancel()
        await safe_edit(event, f"🔴 <b>{fc('24/7 ALWAYS ONLINE')}:</b> <code>{fc('OFF')}</code>")


async def always_online_loop():
    while STATE["always_online"]:
        try:
            await client(functions.account.UpdateStatusRequest(offline=False))
        except Exception:
            pass
        await asyncio.sleep(45)


# ==========================================
# 🧠 SMART GEMINI AI (.ai)
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]ai(?:\s+([\s\S]+))?$"))
async def ai_cmd(event):
    if not GEMINI_API_KEY:
        return await safe_edit(
            event,
            f"❌ <b>{fc('GEMINI_API_KEY MISSING!')}</b>\n"
            f"<i>{fc('ADD GEMINI_API_KEY IN RAILWAY VARIABLES')}</i>",
        )
    query = (event.pattern_match.group(1) or "").strip()
    reply = await event.get_reply_message()
    if reply and reply.text:
        full_prompt = f"Message: {reply.text}\n\nInstruction: {query}" if query else reply.text
    elif query:
        full_prompt = query
    else:
        return await safe_edit(event, f"❌ <b>{fc('ASK SOMETHING!')}</b> <code>.ai roast him</code>")

    await danger_anim(event, "AI ENGINE ACTIVE", delay=0.12)
    try:
        answer = await asyncio.to_thread(_ask_gemini_sync, full_prompt)
        formatted = html.escape(fc(answer[:3800]))
        await safe_edit(
            event,
            f"☠️ <b>{BOSS_TAG} • {fc('AI RESPONSE')}</b> ⚡\n<blockquote>{formatted}</blockquote>",
        )
    except Exception as e:
        await safe_edit(event, f"❌ <b>{fc('AI ERROR')}:</b> <code>{html.escape(fc(str(e)[:250]))}</code>")


# ==========================================
# 👑 PREMIUM ANIMATED BOSS CARD (.boss) & STATS (.stats)
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]boss$"))
async def boss_cmd(event):
    me = await client.get_me()
    uptime = int(time.time() - START_TIME)
    hrs, rem = divmod(uptime, 3600)
    mins, secs = divmod(rem, 60)

    frames = [
        f"☠️ <b>{fc('ACCESSING SYSTEM...')}</b>\n<code>[██░░░░░░░░] 20%</code>",
        f"🔥 <b>{fc('VERIFYING')} {BOSS_TAG} {OWNER_NAME}...</b>\n<code>[██████░░░░] 60%</code>",
        f"⚡ <b>{fc('UNLEASHING POWER...')}</b>\n<code>[██████████] 100%</code>",
    ]
    for f in frames:
        await safe_edit(event, f)
        await asyncio.sleep(0.18)

    uname = f"@{html.escape(me.username)}" if me.username else fc("PRIVATE")
    await safe_edit(
        event,
        f"╔══════════════════════╗\n"
        f"   👑 <b>{BOSS_TAG} 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗘𝗗𝗜𝗧𝗜𝗢𝗡</b> 👑\n"
        f"╚══════════════════════╝\n"
        f"<blockquote>"
        f"⚡ <b>{fc('OWNER')}:</b> {OWNER_NAME}\n"
        f"☠️ <b>{fc('HANDLE')}:</b> {uname}\n"
        f"🔥 <b>{fc('STATUS')}:</b> <code>{fc('UNSTOPPABLE ⚡')}</code>\n"
        f"⏱️ <b>{fc('UPTIME')}:</b> <code>{hrs}H {mins}M {secs}S</code>\n"
        f"🚀 <b>{fc('BURST SPEED')}:</b> <code>{SPAM_BATCH_SIZE}X ULTRA-FAST</code>\n"
        f"💣 <b>{fc('RAID LINES')}:</b> <code>{len(RAD_MESSAGES)}</code> | <b>{fc('STICKERS')}:</b> <code>{len(CUSTOM_STICKERS)}</code>"
        f"</blockquote>\n"
        f"✦ <i>{fc('POWERED BY')} {BOSS_TAG} {OWNER_NAME}</i> ✦",
    )


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]stats$"))
async def stats_cmd(event):
    await danger_anim(event, "SCANNING ACCOUNT", delay=0.12)
    dms = groups = channels = bots = unread = 0
    async for d in client.iter_dialogs():
        if d.unread_count > 0:
            unread += 1
        if d.is_user:
            if getattr(d.entity, "bot", False):
                bots += 1
            else:
                dms += 1
        elif d.is_group:
            groups += 1
        elif d.is_channel:
            channels += 1
    await safe_edit(
        event,
        f"📊 <b>{BOSS_TAG} • {fc('ACCOUNT DASHBOARD')}</b>\n\n"
        f"<blockquote>"
        f"• <b>{fc('PRIVATE DMS')}:</b> <code>{dms}</code>\n"
        f"• <b>{fc('GROUPS')}:</b> <code>{groups}</code>\n"
        f"• <b>{fc('CHANNELS')}:</b> <code>{channels}</code>\n"
        f"• <b>{fc('BOTS')}:</b> <code>{bots}</code>\n"
        f"• <b>{fc('UNREAD CHATS')}:</b> <code>{unread}</code>"
        f"</blockquote>",
    )


# ==========================================
# ⚡ PING & ALIVE (WITH DANGER ANIMATION)
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]ping$"))
async def ping_cmd(event):
    start = time.perf_counter()
    await danger_anim(event, "CHECKING SPEED", delay=0.11)
    ms = round((time.perf_counter() - start) * 1000, 2)
    await safe_edit(
        event,
        f"☠️ <b>{BOSS_TAG} • {fc('PONG!')}</b> ⚡\n"
        f"• <b>{fc('OWNER')}:</b> {OWNER_NAME}\n"
        f"• <b>{fc('SPEED')}:</b> <code>{ms} MS</code>\n"
        f"• <b>{fc('MODE')}:</b> <code>{fc('ULTRA-FAST')} 🔥</code>",
    )


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]alive$"))
async def alive_cmd(event):
    uptime = int(time.time() - START_TIME)
    hrs, rem = divmod(uptime, 3600)
    mins, secs = divmod(rem, 60)
    await danger_anim(event, "SYSTEM CHECK", delay=0.12)
    await safe_edit(
        event,
        f"☠️ <b>{BOSS_TAG} {OWNER_NAME} {fc('IS ALIVE')}</b> ☠️\n\n"
        f"• <b>{fc('UPTIME')}:</b> <code>{hrs}H {mins}M {secs}S</code>\n"
        f"• <b>{fc('STATUS')}:</b> <code>{fc('DANGER MODE ACTIVE ⚡')}</code>\n"
        f"• <b>{fc('HELP')}:</b> <code>.help</code>",
    )


# ==========================================
# 📥 MEDIA, SONG, QR & REMINDER
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]dl(?:\s+(.+))?$"))
async def dl_cmd(event):
    url = event.pattern_match.group(1)
    if not url:
        reply = await event.get_reply_message()
        if reply and reply.text:
            url = reply.text.strip()
    if not url or not url.startswith(("http://", "https://")):
        return await safe_edit(event, f"❌ <b>{fc('PROVIDE A VALID LINK!')}</b> <code>.dl https://...</code>")

    await danger_anim(event, "DOWNLOADING VIDEO", delay=0.12)
    out_prefix = f"dl_{event.chat_id}_{event.id}"
    try:
        filepath, title = await asyncio.to_thread(_download_video_sync, url.strip(), out_prefix)
        if not filepath or not os.path.exists(filepath):
            return await safe_edit(event, f"❌ <b>{fc('DOWNLOAD FAILED! CHECK LINK.')}</b>")

        await safe_edit(event, f"📤 <b>{BOSS_TAG} • {fc('UPLOADING TO TELEGRAM...')}</b> ⚡")
        safe_title = html.escape(fc(str(title)[:200]))
        await client.send_file(
            event.chat_id,
            filepath,
            caption=f"🎬 <b>{safe_title}</b>",
            parse_mode="html",
            supports_streaming=True,
            reply_to=event.reply_to_msg_id,
        )
        await event.delete()
    except Exception as e:
        await safe_edit(event, f"❌ <b>{fc('DOWNLOAD ERROR')}:</b>\n<code>{html.escape(fc(str(e)[:250]))}</code>")
    finally:
        for f in glob.glob(f"{out_prefix}.*"):
            try:
                os.remove(f)
            except Exception:
                pass


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]song (.+)"))
async def song_cmd(event):
    query = event.pattern_match.group(1).strip()
    await danger_anim(event, "SEARCHING SONG", delay=0.12)
    out_prefix = f"song_{event.chat_id}_{event.id}"
    try:
        filepath, title, uploader = await asyncio.to_thread(_download_song_sync, query, out_prefix)
        if not filepath or not os.path.exists(filepath):
            return await safe_edit(event, f"❌ <b>{fc('SONG NOT FOUND!')}</b>")
        await safe_edit(event, f"📤 <b>{BOSS_TAG} • {fc('UPLOADING AUDIO...')}</b> 🎧")
        await client.send_file(
            event.chat_id,
            filepath,
            caption=f"🎧 <b>{html.escape(fc(title))}</b>\n👤 <i>{html.escape(fc(uploader))}</i>",
            parse_mode="html",
            attributes=[types.DocumentAttributeAudio(duration=0, title=title, performer=uploader)],
            reply_to=event.reply_to_msg_id,
        )
        await event.delete()
    except Exception as e:
        await safe_edit(event, f"❌ <b>{fc('SONG ERROR')}:</b> <code>{html.escape(fc(str(e)[:250]))}</code>")
    finally:
        for f in glob.glob(f"{out_prefix}.*"):
            try:
                os.remove(f)
            except Exception:
                pass


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]qr(?:\s+(.+))?$"))
async def qr_cmd(event):
    text = event.pattern_match.group(1)
    if not text:
        reply = await event.get_reply_message()
        if reply and reply.text:
            text = reply.text.strip()
    if not text:
        return await safe_edit(event, f"❌ <b>{fc('GIVE TEXT OR LINK!')}</b> <code>.qr https://...</code>")
    filename = f"qr_{event.chat_id}_{event.id}.png"
    await danger_anim(event, "GENERATING QR", delay=0.12)
    try:
        await asyncio.to_thread(_generate_qr_sync, text, filename)
        await client.send_file(
            event.chat_id,
            filename,
            caption=f"🔲 <b>{fc('QR CODE')}:</b> <code>{html.escape(fc(text[:100]))}</code>",
            parse_mode="html",
            reply_to=event.reply_to_msg_id,
        )
        await event.delete()
    except Exception as e:
        await safe_edit(event, f"❌ <b>{fc('QR ERROR')}:</b> <code>{html.escape(fc(str(e)))}</code>")
    finally:
        if os.path.exists(filename):
            os.remove(filename)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]remind ([\d\.]+) (.+)"))
async def remind_cmd(event):
    mins = float(event.pattern_match.group(1))
    msg = fc(event.pattern_match.group(2))
    await safe_edit(event, f"⏰ <b>{fc('REMINDER SET FOR')} <code>{mins}M</code>!</b>")

    async def _wait_and_remind():
        await asyncio.sleep(mins * 60)
        try:
            await client.send_message(
                event.chat_id,
                f"⏰ <b>{BOSS_TAG} • {fc('REMINDER!')}</b>\n<blockquote>{html.escape(msg)}</blockquote>",
                parse_mode="html",
            )
        except Exception:
            pass

    asyncio.create_task(_wait_and_remind())


# ==========================================
# ❤️ LOVE, CUTE & DANGER ANIMATIONS
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]love$"))
async def love_cmd(event):
    frames = [
        "🤍🤍🤍🤍🤍🤍🤍\n🤍🤍🤍🤍🤍🤍🤍\n🤍🤍🤍❤️🤍🤍🤍\n🤍🤍🤍🤍🤍🤍🤍\n🤍🤍🤍🤍🤍🤍🤍",
        "🤍🤍🤍🤍🤍🤍🤍\n🤍❤️🤍🤍🤍❤️🤍\n🤍🤍❤️❤️❤️🤍🤍\n🤍🤍🤍❤️🤍🤍🤍\n🤍🤍🤍🤍🤍🤍🤍",
        "🤍❤️❤️🤍❤️❤️🤍\n❤️❤️❤️❤️❤️❤️❤️\n❤️❤️❤️❤️❤️❤️❤️\n🤍❤️❤️❤️❤️❤️🤍\n🤍🤍❤️❤️❤️🤍🤍\n🤍🤍🤍❤️🤍🤍🤍",
        "🤍💖💖🤍💖💖🤍\n💖💖💖💖💖💖💖\n💖💖💖💖💖💖💖\n🤍💖💖💖💖💖🤍\n🤍🤍💖💖💖🤍🤍\n🤍🤍🤍💖🤍🤍🤍",
        f"🤍❤️❤️🤍❤️❤️🤍\n❤️❤️❤️❤️❤️❤️❤️\n❤️❤️❤️❤️❤️❤️❤️\n🤍❤️❤️❤️❤️❤️🤍\n🤍🤍❤️❤️❤️🤍🤍\n🤍🤍🤍❤️🤍🤍🤍\n\n✨ <b>{fc('I LOVE YOU')}</b> ❤️✨",
    ]
    for f in frames:
        await safe_edit(event, f)
        await asyncio.sleep(0.5)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]hug$"))
async def hug_cmd(event):
    frames = [
        "🏃‍♂️ 💨 💨 💨        🧍‍♀️",
        "      🏃‍♂️ 💨 💨    🧍‍♀️",
        "            🏃‍♂️ 💨 🧍‍♀️",
        "               🫂✨",
        f"         💖 🫂 💖\n\n✨ <b>{fc('SENDING YOU A BIG WARM HUG!')}</b> 🫂❤️",
    ]
    for f in frames:
        await safe_edit(event, f)
        await asyncio.sleep(0.45)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]heart$"))
async def heart_cmd(event):
    for h in ["❤️", "🧡", "💛", "💚", "💙", "💜", "💖", "💝", "❤️‍🔥"]:
        await safe_edit(event, f"{h * 3}\n{h} <b>{fc('FOR YOU')}</b> {h}\n{h * 3}")
        await asyncio.sleep(0.32)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]kiss$"))
async def kiss_cmd(event):
    frames = [
        "😘            😊",
        "😘 💋         😊",
        "😘     💋     😊",
        "😘         💋 😊",
        f"😘           😍💖\n\n💋 <b>{fc('MWAAAHHH!')}</b> ❤️✨",
    ]
    for f in frames:
        await safe_edit(event, f)
        await asyncio.sleep(0.45)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]propose$"))
async def propose_cmd(event):
    frames = [
        "🚶‍♂️ 🌹          🧍‍♀️",
        "     🚶‍♂️ 🌹     🧍‍♀️",
        "          🧎‍♂️ 💍 🧍‍♀️",
        f"          🧎‍♂️ 💍 😍✨\n\n💍 <b>{fc('WILL YOU BE MINE FOREVER?')}</b> ❤️",
    ]
    for f in frames:
        await safe_edit(event, f)
        await asyncio.sleep(0.55)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]rose$"))
async def rose_cmd(event):
    frames = [
        "🌱",
        "🌿",
        "🌷",
        "🌹✨",
        f"💐 🌹 <b>{fc('A BEAUTIFUL ROSE FOR YOU!')}</b> 🌹 💐",
    ]
    for f in frames:
        await safe_edit(event, f)
        await asyncio.sleep(0.45)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]slap$"))
async def slap_cmd(event):
    frames = [
        "😈 ✋         😳",
        "😈    ✋      😳",
        "😈       ✋   😳",
        f"😈          💥😵\n\n🖐️ <b>{fc('SLAPPED BY')} {BOSS_TAG}!</b> 🔥",
    ]
    for f in frames:
        await safe_edit(event, f)
        await asyncio.sleep(0.4)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]bomb$"))
async def bomb_cmd(event):
    frames = [
        f"💣 <b>{fc('BOMB PLANTED...')}</b> 3️⃣",
        f"💣 <b>{fc('BOMB PLANTED...')}</b> 2️⃣",
        f"💣 <b>{fc('BOMB PLANTED...')}</b> 1️⃣",
        f"💥🔥💥🔥💥\n<b>{fc('BOOOOOM!!')}</b> 💥🔥",
    ]
    for f in frames:
        await safe_edit(event, f)
        await asyncio.sleep(0.55)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]moon$"))
async def moon_cmd(event):
    for m in ["🌑", "🌒", "🌓", "🌔", "🌕", "🌖", "🌗", "🌘", f"🌕 ✨ <b>{fc('GOOD NIGHT!')}</b> ✨"]:
        await safe_edit(event, m)
        await asyncio.sleep(0.35)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]loading (.+)"))
async def loading_cmd(event):
    text = html.escape(fc(event.pattern_match.group(1)))
    bars = [
        "[██░░░░░░░░] 20%",
        "[████░░░░░░] 40%",
        "[██████░░░░] 60%",
        "[████████░░] 80%",
        "[██████████] 100% ✅",
    ]
    for b in bars:
        await safe_edit(event, f"⚡ <b>{text}</b>\n<code>{b}</code>")
        await asyncio.sleep(0.35)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]hack$"))
async def hack_cmd(event):
    steps = [
        f"☠️ <b>{fc('INITIALIZING HACK...')}</b> [██░░░░░░░░] 20%",
        f"🔓 <b>{fc('BYPASSING FIREWALL...')}</b> [█████░░░░░] 50%",
        f"📡 <b>{fc('EXTRACTING DATA...')}</b> [████████░░] 80%",
        f"✅ <b>{fc('SYSTEM HACKED BY')} {BOSS_TAG}!</b> [██████████] 100% ⚡",
    ]
    for s in steps:
        await safe_edit(event, s)
        await asyncio.sleep(0.5)


# ==========================================
# 🔥 ULTRA-FAST BURST SPAM + DANGER RAID LAUNCH
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]stop$"))
async def stop_cmd(event):
    global SPAM_ACTIVE
    SPAM_ACTIVE = False
    await safe_edit(event, f"🛑 <b>{BOSS_TAG} • {fc('ALL SPAM TASKS STOPPED.')}</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]spam (\d+) (.+)"))
async def spam_cmd(event):
    count = int(event.pattern_match.group(1))
    text = fc(event.pattern_match.group(2))
    reply_to = event.reply_to_msg_id
    await danger_anim(event, "LAUNCHING SPAM", delay=0.1)
    await event.delete()
    await ultra_fast_burst(
        count,
        lambda: client.send_message(event.chat_id, text, reply_to=reply_to),
    )


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]delayspam ([\d\.]+) (\d+) (.+)"))
async def delayspam_cmd(event):
    global SPAM_ACTIVE
    delay = float(event.pattern_match.group(1))
    count = int(event.pattern_match.group(2))
    text = fc(event.pattern_match.group(3))
    reply_to = event.reply_to_msg_id
    await event.delete()
    SPAM_ACTIVE = True
    for _ in range(count):
        if not SPAM_ACTIVE:
            break
        try:
            await client.send_message(event.chat_id, text, reply_to=reply_to)
            await asyncio.sleep(delay)
        except FloodWaitError as e:
            await asyncio.sleep(e.seconds)
        except Exception:
            break
    SPAM_ACTIVE = False


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]addrad ([\s\S]+)"))
async def addrad_cmd(event):
    raw = event.pattern_match.group(1)
    lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
    if not lines:
        return await safe_edit(event, f"❌ <b>{fc('NO VALID TEXT FOUND!')}</b>")
    RAD_MESSAGES.extend(lines)
    await safe_edit(
        event,
        f"✅ <b>{fc('ADDED')} <code>{len(lines)}</code> {fc('RAID LINES!')}</b>\n"
        f"• <b>{fc('TOTAL RAID LINES')}:</b> <code>{len(RAD_MESSAGES)}</code>",
    )


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]clearrad$"))
async def clearrad_cmd(event):
    RAD_MESSAGES.clear()
    await safe_edit(event, f"🗑️ <b>{fc('ALL RAID MESSAGES CLEARED.')}</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]rad (\d+)$"))
async def rad_cmd(event):
    count = int(event.pattern_match.group(1))
    if not RAD_MESSAGES:
        return await safe_edit(event, f"❌ <b>{fc('RAID LIST EMPTY! USE .addrad')}</b>")
    reply_to = event.reply_to_msg_id
    await danger_anim(event, "DANGER RAID LAUNCH", delay=0.11)
    await event.delete()
    await ultra_fast_burst(
        count,
        lambda: client.send_message(event.chat_id, fc(random.choice(RAD_MESSAGES)), reply_to=reply_to),
    )


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]addstk$"))
async def addstk_cmd(event):
    reply = await event.get_reply_message()
    if not reply or not reply.sticker:
        return await safe_edit(event, f"❌ <b>{fc('REPLY TO ANY STICKER WITH .addstk!')}</b>")
    try:
        saved = await client.send_file("me", reply.media)
        if saved.id not in CUSTOM_STICKERS:
            CUSTOM_STICKERS.append(saved.id)
        await safe_edit(
            event,
            f"✅ <b>{fc('STICKER ADDED LIVE!')}</b>\n"
            f"• <b>{fc('ID')}:</b> <code>{saved.id}</code> | <b>{fc('TOTAL')}:</b> <code>{len(CUSTOM_STICKERS)}</code>",
        )
    except Exception as e:
        await safe_edit(event, f"❌ <b>{fc('ERROR')}:</b> <code>{html.escape(fc(str(e)))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]delstk$"))
async def delstk_cmd(event):
    if CUSTOM_STICKERS:
        removed = CUSTOM_STICKERS.pop()
        await safe_edit(event, f"🗑️ <b>{fc('REMOVED STICKER')} (<code>{removed}</code>). {fc('TOTAL')}: <code>{len(CUSTOM_STICKERS)}</code></b>")
    else:
        await safe_edit(event, f"❌ <b>{fc('STICKER LIST IS EMPTY!')}</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]getstk$"))
async def getstk_cmd(event):
    reply = await event.get_reply_message()
    if not reply or not reply.sticker:
        return await safe_edit(event, f"❌ <b>{fc('REPLY TO A STICKER WITH .getstk!')}</b>")
    await safe_edit(event, f"✅ <b>{fc('STICKER ID')}:</b> <code>{reply.id}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]stkspam (\d+)$"))
async def stkspam_cmd(event):
    count = int(event.pattern_match.group(1))
    if not CUSTOM_STICKERS:
        return await safe_edit(
            event,
            f"❌ <b>{fc('NO STICKERS ADDED YET!')}</b>\n"
            f"<i>{fc('REPLY TO ANY STICKER WITH')} <code>.addstk</code> {fc('FIRST.')}</i>",
        )
    reply_to = event.reply_to_msg_id
    await danger_anim(event, "STICKER BURST", delay=0.1)
    await event.delete()

    msgs = await client.get_messages("me", ids=CUSTOM_STICKERS)
    if not isinstance(msgs, list):
        msgs = [msgs]
    media_list = [m.media for m in msgs if m and m.media]
    if not media_list:
        return

    await ultra_fast_burst(
        count,
        lambda: client.send_file(event.chat_id, random.choice(media_list), reply_to=reply_to),
    )


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]dmspam (\S+) (\d+) (.+)"))
async def dmspam_cmd(event):
    target = event.pattern_match.group(1)
    count = int(event.pattern_match.group(2))
    text = fc(event.pattern_match.group(3))
    await danger_anim(event, "DM BURST LAUNCH", delay=0.11)
    await safe_edit(event, f"🚀 <b>{fc('DM SPAM STARTED ON')}</b> <code>{html.escape(target)}</code>")
    await ultra_fast_burst(
        count,
        lambda: client.send_message(target, text),
    )


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]gcast (.+)"))
async def gcast_cmd(event):
    text = fc(event.pattern_match.group(1))
    await danger_anim(event, "BROADCASTING", delay=0.12)
    group_ids = [d.id async for d in client.iter_dialogs() if d.is_group]
    sent = 0
    for i in range(0, len(group_ids), 10):
        chunk = group_ids[i : i + 10]
        results = await asyncio.gather(
            *(client.send_message(gid, text) for gid in chunk),
            return_exceptions=True,
        )
        sent += sum(1 for r in results if not isinstance(r, Exception))
        await asyncio.sleep(0.2)
    await safe_edit(event, f"✅ <b>{fc('BROADCAST DONE! SENT TO')} <code>{sent}</code> {fc('GROUPS.')}</b>")


# ==========================================
# 🎯 REPLY RAID (ON / OFF)
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]replyraid (on|off)$"))
async def replyraid_toggle(event):
    mode = event.pattern_match.group(1)
    reply = await event.get_reply_message()
    if not reply:
        return await safe_edit(event, f"❌ <b>{fc('REPLY TO A USER MESSAGE!')}</b>")
    uid = reply.sender_id
    if mode == "on":
        STATE["replyraid_users"].add(uid)
        await safe_edit(event, f"☠️ <b>{fc('REPLY RAID ON FOR')}</b> <code>{uid}</code>")
    else:
        STATE["replyraid_users"].discard(uid)
        await safe_edit(event, f"✅ <b>{fc('REPLY RAID OFF FOR')}</b> <code>{uid}</code>")


# ==========================================
# 🤖 AUTOMATION & SPY TOGGLES (ALL ON / OFF)
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]afk (on|off)(?: (.+))?"))
async def afk_toggle(event):
    mode = event.pattern_match.group(1)
    raw_reason = event.pattern_match.group(2) or "BUSY RIGHT NOW"
    reason_fc = fc(raw_reason)
    if mode == "on":
        STATE["afk"] = True
        STATE["afk_reason"] = reason_fc
        STATE["afk_time"] = time.time()
        STATE["afk_notified"].clear()
        await safe_edit(
            event,
            f"🌙 <b>{BOSS_TAG} • {fc('AFK MODE ON')}</b>\n"
            f"<b>{fc('STATUS')}:</b> <code>{BOSS_TAG} {html.escape(reason_fc)}</code>",
        )
    else:
        STATE["afk"] = False
        STATE["afk_notified"].clear()
        await safe_edit(event, f"☀️ <b>{BOSS_TAG} {fc('IS BACK ONLINE! (AFK OFF)')}</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]pmpermit (on|off)$"))
async def pmpermit_toggle(event):
    STATE["pmpermit"] = event.pattern_match.group(1) == "on"
    status = fc("ON") + " 🟢" if STATE["pmpermit"] else fc("OFF") + " 🔴"
    await safe_edit(event, f"🛡️ <b>{fc('PM PERMIT')}:</b> <code>{status}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]approve$"))
async def approve_cmd(event):
    if event.is_private:
        STATE["approved_users"].add(event.chat_id)
        STATE["pm_warns"].pop(event.chat_id, None)
        await safe_edit(event, f"✅ <b>{fc('USER APPROVED BY')} {BOSS_TAG}.</b>")
    else:
        await safe_edit(event, f"❌ <b>{fc('WORKS ONLY IN DM.')}</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]autoreact (on|off)(?: (.+))?"))
async def autoreact_toggle(event):
    mode = event.pattern_match.group(1)
    emoji = event.pattern_match.group(2)
    if mode == "on":
        STATE["autoreact"] = True
        if emoji:
            STATE["autoreact_emoji"] = emoji.strip()
        await safe_edit(event, f"✨ <b>{fc('AUTO-REACT ON')}:</b> {html.escape(STATE['autoreact_emoji'])}")
    else:
        STATE["autoreact"] = False
        await safe_edit(event, f"🔴 <b>{fc('AUTO-REACT OFF')}</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]delog (on|off)$"))
async def delog_toggle(event):
    STATE["delog"] = event.pattern_match.group(1) == "on"
    status = fc("ON") + " 🟢" if STATE["delog"] else fc("OFF") + " 🔴"
    await safe_edit(event, f"🕵️ <b>{fc('DELETED MSG LOGGER')}:</b> <code>{status}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]antiedit (on|off)$"))
async def antiedit_toggle(event):
    STATE["antiedit"] = event.pattern_match.group(1) == "on"
    status = fc("ON") + " 🟢" if STATE["antiedit"] else fc("OFF") + " 🔴"
    await safe_edit(event, f"📝 <b>{fc('ANTI-EDIT LOGGER')}:</b> <code>{status}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]kwalert (on|off)(?: (.+))?"))
async def kwalert_toggle(event):
    mode = event.pattern_match.group(1)
    word = event.pattern_match.group(2)
    if mode == "on":
        STATE["kwalert"] = True
        if word:
            STATE["keywords"].add(word.lower().strip())
        words_str = html.escape(fc(", ".join(STATE["keywords"]) or "NONE"))
        await safe_edit(event, f"🔔 <b>{fc('KEYWORD ALERT ON')}</b> | <code>{words_str}</code>")
    else:
        STATE["kwalert"] = False
        await safe_edit(event, f"🔕 <b>{fc('KEYWORD ALERT OFF')}</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]autofwd (on|off)$"))
async def autofwd_toggle(event):
    mode = event.pattern_match.group(1)
    if mode == "on":
        STATE["autofwd_chats"].add(event.chat_id)
        await safe_edit(event, f"⏩ <b>{fc('AUTO-FORWARD ON')}</b>")
    else:
        STATE["autofwd_chats"].discard(event.chat_id)
        await safe_edit(event, f"⏹️ <b>{fc('AUTO-FORWARD OFF')}</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]livebio (on|off)$"))
async def livebio_toggle(event):
    global LIVEBIO_TASK
    mode = event.pattern_match.group(1)
    if mode == "on":
        STATE["livebio"] = True
        if not LIVEBIO_TASK or LIVEBIO_TASK.done():
            LIVEBIO_TASK = asyncio.create_task(live_bio_loop())
        await safe_edit(event, f"⏱️ <b>{fc('LIVE BIO CLOCK ON')}</b>")
    else:
        STATE["livebio"] = False
        if LIVEBIO_TASK and not LIVEBIO_TASK.done():
            LIVEBIO_TASK.cancel()
        await safe_edit(event, f"🔴 <b>{fc('LIVE BIO CLOCK OFF')}</b>")


async def live_bio_loop():
    while STATE["livebio"]:
        now = fc(datetime.now().strftime("%I:%M %p"))
        try:
            await client(functions.account.UpdateProfileRequest(about=f"⚡ {BOSS_TAG} {OWNER_NAME} | 🕒 {now}"))
        except FloodWaitError as e:
            await asyncio.sleep(e.seconds)
        except Exception:
            pass
        await asyncio.sleep(60)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]filter (\S+) (.+)"))
async def add_filter(event):
    word = event.pattern_match.group(1).lower()
    reply = fc(event.pattern_match.group(2))
    STATE["filters"][word] = reply
    await safe_edit(event, f"✅ <b>{fc('FILTER SAVED')}:</b> <code>{html.escape(fc(word))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]delfilter (\S+)"))
async def del_filter(event):
    word = event.pattern_match.group(1).lower()
    STATE["filters"].pop(word, None)
    await safe_edit(event, f"🗑️ <b>{fc('FILTER REMOVED')}:</b> <code>{html.escape(fc(word))}</code>")


# ==========================================
# 📥 INCOMING, WORDSEEK, DELETED & EDITED HANDLERS
# ==========================================
@client.on(events.NewMessage(incoming=True))
async def incoming_handler(event):
    # 🧩 WordSeek Auto-Guesser
    if event.chat_id in STATE["wordseek"] and event.text:
        sess = STATE["wordseek"][event.chat_id]
        low_txt = event.text.lower()
        # Detect win or new game to auto-reset
        if any(k in low_txt for k in ("guessed the word", "congrats", "game over", "the word was", "new game started")):
            STATE["wordseek"][event.chat_id] = _new_ws_session(sess["length"])
        else:
            parsed = _parse_wordseek_feedback(event.text)
            if parsed:
                # Auto-adjust length if bot returned a 4/5/6-letter board
                board_len = len(parsed[-1][1])
                if board_len != sess["length"]:
                    sess = _new_ws_session(board_len)
                    STATE["wordseek"][event.chat_id] = sess

                won = False
                for w, cols in parsed:
                    if all(c == "G" for c in cols):
                        won = True
                        break
                    _ws_update_constraints(sess, w, cols)

                if won:
                    STATE["wordseek"][event.chat_id] = _new_ws_session(sess["length"])
                else:
                    guess, _ = _ws_best_guess(sess)
                    if guess:
                        sess["tried"].add(guess)
                        await asyncio.sleep(0.75)
                        try:
                            await client.send_message(event.chat_id, guess)
                        except Exception:
                            pass

    if (STATE["delog"] or STATE["antiedit"]) and event.text:
        STATE["msg_cache"][event.id] = (event.chat_id, event.sender_id, event.text)
        if len(STATE["msg_cache"]) > 600:
            STATE["msg_cache"].pop(next(iter(STATE["msg_cache"])))

    if event.chat_id in STATE["autofwd_chats"]:
        try:
            await event.forward_to("me")
        except Exception:
            pass

    if event.sender_id in STATE["replyraid_users"] and RAD_MESSAGES:
        try:
            await event.reply(fc(random.choice(RAD_MESSAGES)))
        except Exception:
            pass

    if STATE["autoreact"]:
        try:
            await client(
                functions.messages.SendReactionRequest(
                    peer=event.chat_id,
                    msg_id=event.id,
                    reaction=[types.ReactionEmoji(emoticon=STATE["autoreact_emoji"])],
                )
            )
        except Exception:
            pass

    if STATE["kwalert"] and event.text:
        low = event.text.lower()
        for kw in STATE["keywords"]:
            if kw in low:
                try:
                    await client.send_message(
                        "me",
                        f"🔔 <b>{fc('KEYWORD DETECTED')} '{html.escape(fc(kw))}':</b>\n\n{html.escape(fc(event.text))}",
                        parse_mode="html",
                    )
                except Exception:
                    pass
                break

    if event.text and event.text.lower() in STATE["filters"]:
        try:
            await event.reply(STATE["filters"][event.text.lower()])
        except Exception:
            pass

    if STATE["afk"] and (event.is_private or event.mentioned):
        now = time.time()
        last_sent = STATE["afk_notified"].get(event.chat_id, 0)
        if now - last_sent > 60:
            STATE["afk_notified"][event.chat_id] = now
            mins = int((now - STATE["afk_time"]) // 60)
            try:
                await event.reply(
                    f"🌙 <b>{BOSS_TAG} {fc('IS CURRENTLY AFK')}</b> ({mins}M AGO)\n"
                    f"<b>{fc('STATUS')}:</b> <code>{BOSS_TAG} {html.escape(STATE['afk_reason'])}</code>",
                    parse_mode="html",
                )
            except Exception:
                pass

    if STATE["pmpermit"] and event.is_private and event.sender_id not in STATE["approved_users"]:
        warns = STATE["pm_warns"].get(event.sender_id, 0) + 1
        STATE["pm_warns"][event.sender_id] = warns
        try:
            if warns >= 3:
                await event.reply(f"🚫 <b>{fc('BLOCKED FOR SPAMMING')} {BOSS_TAG} {fc('DM.')}</b>", parse_mode="html")
                await client(functions.contacts.BlockRequest(event.sender_id))
            else:
                await event.reply(
                    f"🛡️ <b>{BOSS_TAG} {fc('PM GUARD')}:</b> {fc('WAIT FOR APPROVAL.')} ({warns}/3)",
                    parse_mode="html",
                )
        except Exception:
            pass


@client.on(events.MessageEdited(incoming=True))
async def edited_handler(event):
    if not STATE["antiedit"] or not event.text:
        return
    old_data = STATE["msg_cache"].get(event.id)
    if old_data:
        _, sender_id, old_text = old_data
        if old_text != event.text:
            STATE["msg_cache"][event.id] = (event.chat_id, sender_id, event.text)
            try:
                await client.send_message(
                    "me",
                    f"📝 <b>{fc('EDITED MESSAGE DETECTED')}</b>\n"
                    f"• <b>{fc('FROM')}:</b> <code>{sender_id}</code>\n"
                    f"• <b>{fc('OLD')}:</b> {html.escape(fc(old_text))}\n"
                    f"• <b>{fc('NEW')}:</b> {html.escape(fc(event.text))}",
                    parse_mode="html",
                )
            except Exception:
                pass


@client.on(events.MessageDeleted())
async def deleted_handler(event):
    if not STATE["delog"]:
        return
    for msg_id in event.deleted_ids:
        if msg_id in STATE["msg_cache"]:
            _, sender_id, text = STATE["msg_cache"].pop(msg_id)
            try:
                await client.send_message(
                    "me",
                    f"🗑️ <b>{fc('DELETED MESSAGE')}</b>\n"
                    f"• <b>{fc('FROM')}:</b> <code>{sender_id}</code>\n"
                    f"• <b>{fc('TEXT')}:</b> {html.escape(fc(text))}",
                    parse_mode="html",
                )
            except Exception:
                pass


# ==========================================
# 🛠️ GROUP, ADMIN & UTILITY TOOLS
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]purge$"))
async def purge_cmd(event):
    reply = await event.get_reply_message()
    if not reply:
        return await safe_edit(event, f"❌ <b>{fc('REPLY TO A MESSAGE WITH .purge!')}</b>")
    try:
        msgs = [m.id async for m in client.iter_messages(event.chat_id, min_id=reply.id - 1)]
        await client.delete_messages(event.chat_id, msgs)
    except Exception as e:
        await safe_edit(event, f"❌ <b>{fc('ERROR')}:</b> <code>{html.escape(fc(str(e)))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]delme (\d+)$"))
async def delme_cmd(event):
    count = int(event.pattern_match.group(1))
    await event.delete()
    msgs = [m.id async for m in client.iter_messages(event.chat_id, from_user="me", limit=count)]
    if msgs:
        await client.delete_messages(event.chat_id, msgs)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]readall$"))
async def readall_cmd(event):
    await danger_anim(event, "MARKING ALL READ", delay=0.12)
    done = 0
    async for d in client.iter_dialogs():
        if d.unread_count > 0:
            try:
                await client.send_read_acknowledge(d.id)
                done += 1
            except Exception:
                pass
    await safe_edit(event, f"✅ <b>{fc('MARKED')} <code>{done}</code> {fc('CHATS AS READ!')}</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]tagall(?: (.+))?"))
async def tagall_cmd(event):
    raw_text = event.pattern_match.group(1)
    text = f"📢 <b>{html.escape(fc(raw_text))}</b>" if raw_text else f"📢 <b>{fc('ATTENTION EVERYONE!')}</b>"
    await event.delete()
    mentions = []
    try:
        async for user in client.iter_participants(event.chat_id):
            if not user.bot:
                name = html.escape(fc(user.first_name or "USER"))
                mentions.append(f"<a href='tg://user?id={user.id}'>{name}</a>")
            if len(mentions) == 5:
                await client.send_message(event.chat_id, f"{text}\n" + " ".join(mentions), parse_mode="html")
                mentions = []
                await asyncio.sleep(1.2)
        if mentions:
            await client.send_message(event.chat_id, f"{text}\n" + " ".join(mentions), parse_mode="html")
    except Exception:
        pass


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]save$"))
async def save_cmd(event):
    reply = await event.get_reply_message()
    if not reply or not reply.media:
        return await safe_edit(event, f"❌ <b>{fc('REPLY TO ANY MEDIA!')}</b>")
    await event.delete()
    file = None
    try:
        file = await reply.download_media()
        if file:
            await client.send_file("me", file, caption=f"🔒 <b>{fc('SAVED MEDIA')}</b>", parse_mode="html")
    except Exception:
        pass
    finally:
        if file and os.path.exists(file):
            os.remove(file)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]q$"))
async def quote_cmd(event):
    reply = await event.get_reply_message()
    if not reply:
        return await safe_edit(event, f"❌ <b>{fc('REPLY TO A MESSAGE WITH .q!')}</b>")
    await danger_anim(event, "CREATING QUOTE", delay=0.12)
    try:
        async with client.conversation("@QuotLyBot", timeout=15) as conv:
            await reply.forward_to("@QuotLyBot")
            resp = await conv.get_response()
            if resp and resp.media:
                await client.send_file(event.chat_id, resp.media, reply_to=reply.id)
                await event.delete()
            else:
                await safe_edit(event, f"❌ <b>{fc('COULD NOT CREATE STICKER.')}</b>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>{fc('QUOTE ERROR')}:</b> <code>{html.escape(fc(str(e)))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]id$"))
async def id_cmd(event):
    reply = await event.get_reply_message()
    uid = reply.sender_id if reply else event.sender_id
    await safe_edit(
        event,
        f"🆔 <b>{fc('CHAT ID')}:</b> <code>{event.chat_id}</code>\n🆔 <b>{fc('USER ID')}:</b> <code>{uid}</code>",
    )


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./](info|whois)$"))
async def whois_cmd(event):
    reply = await event.get_reply_message()
    await danger_anim(event, "SCANNING TARGET", delay=0.12)
    try:
        uid = reply.sender_id if reply else event.sender_id
        full = await client(functions.users.GetFullUserRequest(uid))
        user = full.users[0]
        fname = html.escape(fc(user.first_name or "N/A"))
        uname = f"@{html.escape(user.username)}" if user.username else fc("NONE")
        bio = html.escape(fc(full.full_user.about or "NO BIO"))
        common = full.full_user.common_chats_count
        dc_id = getattr(user.photo, "dc_id", "N/A") if user.photo else "N/A"
        caption = (
            f"☠️ <b>{BOSS_TAG} • {fc('TARGET PROFILE')}</b>\n\n"
            f"• <b>{fc('NAME')}:</b> {fname}\n"
            f"• <b>{fc('USERNAME')}:</b> {uname}\n"
            f"• <b>{fc('ID')}:</b> <code>{user.id}</code>\n"
            f"• <b>{fc('DC ID')}:</b> <code>{dc_id}</code>\n"
            f"• <b>{fc('COMMON GROUPS')}:</b> <code>{common}</code>\n"
            f"• <b>{fc('BIO')}:</b> <blockquote>{bio}</blockquote>"
        )
        photo = await client.download_profile_photo(user.id)
        if photo:
            await client.send_file(event.chat_id, photo, caption=caption, parse_mode="html")
            await event.delete()
            os.remove(photo)
        else:
            await safe_edit(event, caption)
    except Exception as e:
        await safe_edit(event, f"❌ <b>{fc('ERROR')}:</b> <code>{html.escape(fc(str(e)))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]tr (\w+)$"))
async def tr_cmd(event):
    lang = event.pattern_match.group(1)
    reply = await event.get_reply_message()
    if not reply or not reply.text:
        return await safe_edit(event, f"❌ <b>{fc('REPLY TO A TEXT MESSAGE!')}</b>")
    try:
        translated = await asyncio.to_thread(_translate_sync, reply.text, lang)
        await safe_edit(
            event,
            f"🌐 <b>{fc('TRANSLATED')} ({html.escape(fc(lang))}):</b>\n\n{html.escape(fc(translated))}",
        )
    except Exception as e:
        await safe_edit(event, f"❌ <b>{fc('TRANSLATE ERROR')}:</b> <code>{html.escape(fc(str(e)))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]tts (.+)"))
async def tts_cmd(event):
    text = event.pattern_match.group(1)
    await event.delete()
    filename = f"voice_{event.chat_id}_{event.id}.mp3"
    try:
        await asyncio.to_thread(_tts_sync, text, filename)
        await client.send_file(event.chat_id, filename, voice_note=True, reply_to=event.reply_to_msg_id)
    except Exception:
        pass
    finally:
        if os.path.exists(filename):
            os.remove(filename)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]zombies$"))
async def zombies_cmd(event):
    await danger_anim(event, "CLEANING ZOMBIES", delay=0.12)
    removed = 0
    try:
        async for user in client.iter_participants(event.chat_id):
            if user.deleted:
                try:
                    await client.kick_participant(event.chat_id, user.id)
                    removed += 1
                except Exception:
                    pass
        await safe_edit(event, f"🧟 <b>{fc('CLEANED')} <code>{removed}</code> {fc('DELETED ACCOUNTS.')}</b>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>{fc('ERROR')}:</b> <code>{html.escape(fc(str(e)))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]ban$"))
async def ban_cmd(event):
    reply = await event.get_reply_message()
    if not reply:
        return await safe_edit(event, f"❌ <b>{fc('REPLY TO A USER MESSAGE!')}</b>")
    await danger_anim(event, "EXECUTING BAN", delay=0.11)
    try:
        await client.edit_permissions(event.chat_id, reply.sender_id, view_messages=False)
        await safe_edit(event, f"☠️ <b>{fc('USER BANNED BY')} {BOSS_TAG}!</b> 🔨")
    except Exception as e:
        await safe_edit(event, f"❌ <b>{fc('ERROR')}:</b> <code>{html.escape(fc(str(e)))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]unban$"))
async def unban_cmd(event):
    reply = await event.get_reply_message()
    if not reply:
        return await safe_edit(event, f"❌ <b>{fc('REPLY TO A USER MESSAGE!')}</b>")
    try:
        await client.edit_permissions(event.chat_id, reply.sender_id, view_messages=True)
        await safe_edit(event, f"✅ <b>{fc('USER UNBANNED BY')} {BOSS_TAG}.</b>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>{fc('ERROR')}:</b> <code>{html.escape(fc(str(e)))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]mute$"))
async def mute_cmd(event):
    reply = await event.get_reply_message()
    if not reply:
        return await safe_edit(event, f"❌ <b>{fc('REPLY TO A USER MESSAGE!')}</b>")
    await danger_anim(event, "SILENCING TARGET", delay=0.11)
    try:
        await client.edit_permissions(event.chat_id, reply.sender_id, send_messages=False)
        await safe_edit(event, f"🔇 <b>{fc('USER MUTED BY')} {BOSS_TAG}!</b>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>{fc('ERROR')}:</b> <code>{html.escape(fc(str(e)))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]unmute$"))
async def unmute_cmd(event):
    reply = await event.get_reply_message()
    if not reply:
        return await safe_edit(event, f"❌ <b>{fc('REPLY TO A USER MESSAGE!')}</b>")
    try:
        await client.edit_permissions(event.chat_id, reply.sender_id, send_messages=True)
        await safe_edit(event, f"🔊 <b>{fc('USER UNMUTED BY')} {BOSS_TAG}.</b>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>{fc('ERROR')}:</b> <code>{html.escape(fc(str(e)))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]pin$"))
async def pin_cmd(event):
    reply = await event.get_reply_message()
    if not reply:
        return await safe_edit(event, f"❌ <b>{fc('REPLY TO A MESSAGE!')}</b>")
    try:
        await client.pin_message(event.chat_id, reply.id)
        await safe_edit(event, f"📌 <b>{fc('MESSAGE PINNED.')}</b>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>{fc('ERROR')}:</b> <code>{html.escape(fc(str(e)))}</code>")


# ==========================================
# 🎭 FUN & FLEX TOOLS
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]type (.+)"))
async def type_cmd(event):
    text = fc(event.pattern_match.group(1))
    out = ""
    for ch in text:
        out += ch
        await safe_edit(event, out + "▌", parse_mode=None)
        await asyncio.sleep(0.08)
    await safe_edit(event, out, parse_mode=None)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]mock$"))
async def mock_cmd(event):
    reply = await event.get_reply_message()
    if reply and reply.text:
        mocked = "".join(c.upper() if i % 2 else c.lower() for i, c in enumerate(reply.text))
        await safe_edit(event, mocked, parse_mode=None)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]fake (typing|voice|game)$"))
async def fake_cmd(event):
    act = event.pattern_match.group(1)
    await event.delete()
    mapping = {"typing": "typing", "voice": "record-audio", "game": "game"}
    async with client.action(event.chat_id, mapping[act]):
        await asyncio.sleep(15)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]clone$"))
async def clone_cmd(event):
    reply = await event.get_reply_message()
    if not reply:
        return await safe_edit(event, f"❌ <b>{fc('REPLY TO A USER MESSAGE!')}</b>")
    await danger_anim(event, "CLONING IDENTITY", delay=0.12)
    try:
        me = await client.get_me()
        if not STATE["orig_profile"]:
            STATE["orig_profile"] = (me.first_name or "", me.last_name or "")
        target = await client.get_entity(reply.sender_id)
        await client(
            functions.account.UpdateProfileRequest(
                first_name=getattr(target, "first_name", "") or "",
                last_name=getattr(target, "last_name", "") or "",
            )
        )
        await safe_edit(event, f"🎭 <b>{fc('PROFILE CLONED!')}</b>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>{fc('ERROR')}:</b> <code>{html.escape(fc(str(e)))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]revert$"))
async def revert_cmd(event):
    if STATE["orig_profile"]:
        fn, ln = STATE["orig_profile"]
        try:
            await client(functions.account.UpdateProfileRequest(first_name=fn, last_name=ln))
            await safe_edit(event, f"✅ <b>{fc('ORIGINAL PROFILE RESTORED!')}</b>")
        except Exception as e:
            await safe_edit(event, f"❌ <b>{fc('ERROR')}:</b> <code>{html.escape(fc(str(e)))}</code>")
    else:
        await safe_edit(event, f"❌ <b>{fc('NO ORIGINAL PROFILE SAVED.')}</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]eval (.+)"))
async def eval_cmd(event):
    code_str = event.pattern_match.group(1)
    try:
        res = eval(code_str)
        out = html.escape(str(res)[:3500])
        await safe_edit(event, f"💻 <b>{fc('OUTPUT')}:</b>\n<code>{out}</code>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>{fc('ERROR')}:</b>\n<code>{html.escape(fc(str(e)))}</code>")


# ==========================================
# 🚀 START USERBOT & AUTO-SEND GUIDE TO SAVED MESSAGES
# ==========================================
async def start_bot():
    await client.start()
    print("☠️ 𝐁𝐎𝐒𝐒 KRISH Userbot V6 is Online!")

    guide_msg = await client.send_message(
        "me",
        f"🚀 <b>{BOSS_TAG} • {OWNER_NAME} {fc('USERBOT V6 STARTED!')}</b>\n"
        f"{HELP_TEXT}\n"
        f"<b>📌 {fc('QUICK EXAMPLES')}:</b>\n"
        f"• <code>.ws on 5</code> — {fc('AUTO-SOLVE 5-LETTER WORDSEEK (ALSO 4 & 6)')}\n"
        f"• <code>.boss</code> — {fc('ANIMATED BOSS FLEX CARD')}\n"
        f"• <code>.font on</code> &amp; <code>.quote on</code> — {fc('AUTO BOLD CAPS + BLOCKQUOTE')}\n"
        f"• <code>.addstk</code> — {fc('REPLY TO STICKER TO ADD LIVE, THEN')} <code>.stkspam 25</code>\n"
        f"• <code>.addrad</code> — {fc('PASTE 1 OR 200+ LINES LIVE, THEN')} <code>.rad 50</code>\n"
        f"• <code>.stop</code> — {fc('STOP ANY SPAM INSTANTLY')}",
        parse_mode="html",
    )
    try:
        await client.pin_message("me", guide_msg.id)
    except Exception:
        pass

    await client.run_until_disconnected()


if __name__ == "__main__":
    client.loop.run_until_complete(start_bot())
