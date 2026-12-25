import os
import re
import html
import time
import glob
import math
import shutil
import random
import asyncio
import urllib.parse
import urllib.request
from datetime import datetime
from telethon import TelegramClient, events, functions, types
from telethon.sessions import StringSession
from telethon.errors import FloodWaitError, MessageNotModifiedError
from deep_translator import GoogleTranslator
from gtts import gTTS
import yt_dlp

# ==========================================
# ⚙️ RAILWAY ENVIRONMENT VARIABLES
# ==========================================
API_ID = int(os.environ.get("API_ID", 36734674))
API_HASH = os.environ.get("API_HASH", "818df1a4215ea58c4f9ffd91329348d2")
STRING_SESSION = os.environ.get("STRING_SESSION", "1BVtsOMEBu0tg9_FIfbMqX42G9H0F-FZy3pYgbNI1eeV_kNymupWHczqEkrNWtxkXNXbWP8lt5LrEhXUiJe7JkCoRibQQkt-HEsk4GACImQ57iRoxRDMYSpIuQ_d5Zuffk_zqNIQ9Azm1_l3Hwt-Ejw-Tp2Us-LAXMPe_VIPGvYwvJthmB6o0KeE2i5Rm-GtKiwDH6P9UhHIoB4USyZpDkRefHDcTU4LwYDYXIYRBYY1COUHGE44XDwqGgtqqhJz7zbRYN99_YMtABJxer0NB8WTK3TB230CeUbpjF3VWEWx7Qo1q7wTPZ2Dc0-M8i7f6uSvPrHnjdzBklljfGnWP8P6usfhncv8=")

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
# 🖋️ MULTI-FONT MAFIA ENGINE (5 DANGEROUS FONTS)
# ==========================================
_SRC = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
_MAP_SERIF = str.maketrans(_SRC, "𝐀𝐁𝐂𝐃𝐄𝐅𝐆𝐇𝐈𝐉𝐊𝐋𝐌𝐍𝐎𝐏𝐐𝐑𝐒𝐓𝐔𝐕𝐖𝐗𝐘𝐙𝐀𝐁𝐂𝐃𝐄𝐅𝐆𝐇𝐈𝐉𝐊𝐋𝐌𝐍𝐎𝐏𝐐𝐑𝐒𝐓𝐔𝐕𝐖𝐗𝐘𝐙𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗")
_MAP_GOTH = str.maketrans(_SRC, "𝖆𝖇𝖈𝖉𝖊𝖋𝖌𝖍𝖎𝖏𝖐𝖑𝖒𝖓𝖔𝖕𝖖𝖗𝖘𝖙𝖚𝖛𝖜𝖝𝖞𝖟𝕬𝕭𝕮𝕯𝕰𝕱𝕲𝕳𝕴𝕵𝕶𝕷𝕸𝕹𝕺𝕻𝕼𝕽𝕾𝕿𝖀𝖁𝖂𝖃𝖄𝖅𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗")
_MAP_MONO = str.maketrans(_SRC, "𝚊𝚋𝚌𝚍𝚎𝚏𝚐𝚑𝚒𝚓𝚔𝚕𝚖𝚗𝚘𝚙𝚚𝚛𝚜𝚝𝚞𝚟𝚠𝚡𝚢𝚣𝙰𝙱𝙲𝙳𝙴𝙵𝙶𝙷𝙸𝙹𝙺𝙻𝙼𝙽𝙾𝙿𝚀𝚁𝚂𝚃𝚄𝚅𝚆𝚇𝚈𝚉𝟶𝟷𝟸𝟹𝟺𝟻𝟼𝟽𝟾𝟿")
_MAP_SMALL = str.maketrans(_SRC, "ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘǫʀꜱᴛᴜᴠᴡxʏᴢᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘǫʀꜱᴛᴜᴠᴡxʏᴢ0123456789")
_MAP_DOUBLE = str.maketrans(_SRC, "𝔸𝔹ℂ𝔻𝔼𝔽𝔾ℍ𝕀𝕁𝕂𝕃𝕄ℕ𝕆ℙℚℝ𝕊𝕋𝕌𝕍𝕎𝕏𝕐ℤ𝔸𝔹ℂ𝔻𝔼𝔽𝔾ℍ𝕀𝕁𝕂𝕃𝕄ℕ𝕆ℙℚℝ𝕊𝕋𝕌𝕍𝕎𝕏𝕐ℤ𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡")


def f_serif(t: str) -> str:
    return str(t).translate(_MAP_SERIF) if t else ""


def f_goth(t: str) -> str:
    return str(t).translate(_MAP_GOTH) if t else ""


def f_mono(t: str) -> str:
    return str(t).translate(_MAP_MONO) if t else ""


def f_small(t: str) -> str:
    return str(t).translate(_MAP_SMALL) if t else ""


def f_double(t: str) -> str:
    return str(t).translate(_MAP_DOUBLE) if t else ""


FONT_REGISTRY = {
    "serif": f_serif,
    "goth": f_goth,
    "mono": f_mono,
    "small": f_small,
    "double": f_double,
}

# Mafia Identity Tags
BOSS_GOTH = f_goth("BOSS")
OWNER_GOTH = f_goth("KRISH")
BOSS_SERIF = f_serif("BOSS")
OWNER_SERIF = f_serif("KRISH")
SYNDICATE = f_double("SYNDICATE V9")

# ==========================================
# ⚡ ROCKET-SPEED SPAM & RAID CONFIG
# ==========================================
SPAM_BATCH_SIZE = 25

RAD_MESSAGES = [
    "YOU JUST CROSSED THE WRONG BOSS.",
    "SILENCE WHEN THE MAFIA SPEAKS.",
    "NO MERCY. NO WARNING. GAME OVER.",
    "BOW DOWN TO THE SYNDICATE.",
]

CUSTOM_STICKERS = []

# ==========================================
# 🎛️ GLOBAL ENGINE STATE
# ==========================================
START_TIME = time.time()
SPAM_ACTIVE = False
LIVEBIO_TASK = None
ONLINE_TASK = None

STATE = {
    "autofont": False,
    "font_style": "serif",  # serif | goth | mono | small | double
    "autoquote": False,
    "autospoiler": False,
    "ghost_secs": 0,        # >0 auto-deletes your own normal messages
    "always_online": False,
    "afk": False,
    "afk_reason": f_serif("ON A MAFIA MISSION"),
    "afk_time": 0.0,
    "afk_notified": {},
    "pmpermit": False,
    "approved_users": set(),
    "pm_warns": {},
    "replyraid_users": set(),
    "autoreact": False,
    "autoreact_emoji": "☠️",
    "delog": False,
    "antiedit": False,
    "kwalert": False,
    "keywords": set(),
    "livebio": False,
    "autofwd_chats": set(),
    "filters": {},
    "notes": {},
    "msg_cache": {},        # msg_id -> (chat_id, sender_id, sender_name, text, is_private)
    "last_deleted": {},     # chat_id -> (sender_name, sender_id, text, ts)
    "deleted_dms": [],      # list of (sender_name, sender_id, text, ts)
    "orig_profile": None,
}


# ==========================================
# 🛡️ SAFE EDIT & MAFIA ANIMATION ENGINE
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


async def mafia_anim(event, title="EXECUTING", delay=0.10):
    """Rocket-fast Mafia danger loader."""
    t_goth = f_goth(title)
    t_mono = f_mono(title)
    frames = [
        f"☠️ <b>{BOSS_GOTH} • {t_goth}</b>\n<code>[🩸░░░░░░░░░] 25%</code>",
        f"🔥 <b>{BOSS_GOTH} • {t_mono}</b>\n<code>[🩸🩸🩸🩸🩸░░░░░] 65%</code>",
        f"⚡ <b>{BOSS_GOTH} • {t_goth}</b>\n<code>[🩸🩸🩸🩸🩸🩸🩸🩸🩸🩸] 100%</code>",
    ]
    for f in frames:
        await safe_edit(event, f)
        await asyncio.sleep(delay)


async def rocket_burst(count, coro_factory):
    """Fire 25 messages/stickers concurrently per burst."""
    global SPAM_ACTIVE
    SPAM_ACTIVE = True
    remaining = count
    while remaining > 0 and SPAM_ACTIVE:
        batch = min(SPAM_BATCH_SIZE, remaining)
        results = await asyncio.gather(*(coro_factory() for _ in range(batch)), return_exceptions=True)
        max_wait = max((r.seconds for r in results if isinstance(r, FloodWaitError)), default=0)
        remaining -= batch
        if max_wait > 0:
            await asyncio.sleep(max_wait + 0.4)
        elif remaining > 0:
            await asyncio.sleep(0.04)
    SPAM_ACTIVE = False


# ==========================================
# 📥 MEDIA & TOOL WORKERS (THREADED FOR ZERO LAG)
# ==========================================
def _download_video_sync(url, out_prefix):
    has_ffmpeg = shutil.which("ffmpeg") is not None
    fmt = (
        "bestvideo[filesize<42M][ext=mp4]+bestaudio[ext=m4a]/"
        "best[filesize<48M][ext=mp4][acodec!=none][vcodec!=none]/"
        "best[ext=mp4][acodec!=none][vcodec!=none]/"
        "best[acodec!=none][vcodec!=none]/best"
        if has_ffmpeg
        else "best[filesize<48M][ext=mp4][acodec!=none][vcodec!=none]/"
             "best[ext=mp4][acodec!=none][vcodec!=none]/"
             "best[acodec!=none][vcodec!=none]/best"
    )
    ydl_opts = {
        "outtmpl": f"{out_prefix}.%(ext)s",
        "format": fmt,
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "extractor_args": {"youtube": {"player_client": ["android", "ios", "web"]}},
    }
    if has_ffmpeg:
        ydl_opts["merge_output_format"] = "mp4"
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
        "extractor_args": {"youtube": {"player_client": ["android", "ios", "web"]}},
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(query, download=True)
        if "entries" in info and info["entries"]:
            info = info["entries"][0]
        title = info.get("title", query)
        uploader = info.get("uploader", "Boss Syndicate")
    files = glob.glob(f"{out_prefix}.*")
    return (files[0] if files else None), title, uploader


def _generate_qr_sync(text, filename):
    encoded = urllib.parse.quote(text)
    url = f"https://api.qrserver.com/v1/create-qr-code/?size=500x500&data={encoded}"
    urllib.request.urlretrieve(url, filename)
    return filename


def _translate_sync(text, lang):
    return GoogleTranslator(source="auto", target=lang).translate(text)


def _tts_sync(text, filename):
    gTTS(text=text, lang="en").save(filename)


# ==========================================
# 📖 MAFIA SYNDICATE HELP MENU (MUSIC-BOT CARD STYLE)
# ==========================================
HELP_TEXT = f"""
╔══════════════════════════╗
  ☠️ <b>{BOSS_GOTH} {OWNER_GOTH} • {SYNDICATE}</b> ☠️
╚══════════════════════════╝
<i>✦ {f_small("tap any command to copy • both . and / work")} ✦</i>

╭─❍ <b>{f_goth("IDENTITY & FLEX")}</b>
├─ <code>.boss</code> — {f_small("mafia boss card with your pfp")}
├─ <code>.alive</code> | <code>.ping</code> | <code>.stats</code> | <code>.status</code>
├─ <code>.setfont &lt;serif|goth|mono|small|double&gt;</code>
├─ <code>.font on/off</code> | <code>.quote on/off</code> | <code>.sp on/off</code>
╰─ <code>.online on/off</code> | <code>.ghost &lt;sec/off&gt;</code>

╭─❍ <b>{f_goth("SPY & INTEL VAULT")}</b>
├─ <code>.dmdel</code> — {f_small("24h deleted dms vault")}
├─ <code>.snipe</code> — {f_small("catch last deleted msg here")}
├─ <code>.copy &lt;link&gt;</code> — {f_small("extract restricted channel post")}
├─ <code>.delog on/off</code> | <code>.antiedit on/off</code>
├─ <code>.kwalert on &lt;word&gt;</code> | <code>.autofwd on/off</code>
╰─ <code>.whois</code> | <code>.id</code> | <code>.save</code>

╭─❍ <b>{f_goth("WARFARE & 25X BURST")}</b>
├─ <code>.spam &lt;n&gt; &lt;msg&gt;</code> | <code>.delayspam &lt;s&gt; &lt;n&gt; &lt;msg&gt;</code>
├─ <code>.rad &lt;n&gt;</code> | <code>.addrad &lt;lines&gt;</code> | <code>.clearrad</code>
├─ <code>.stkspam &lt;n&gt;</code> | <code>.addstk</code> | <code>.delstk</code> | <code>.getstk</code>
├─ <code>.dmspam &lt;@u&gt; &lt;n&gt; &lt;msg&gt;</code> | <code>.gcast &lt;msg&gt;</code>
╰─ <code>.replyraid on/off</code> | <code>.stop</code>

╭─❍ <b>{f_goth("SMART & MEDIA ARSENAL")}</b>
├─ <code>.dl &lt;link&gt;</code> — {f_small("ig/yt/x/fb video with audio")}
├─ <code>.song &lt;name&gt;</code> | <code>.v2a</code> — {f_small("music & video-to-mp3")}
├─ <code>.timer &lt;sec&gt; &lt;msg&gt;</code> | <code>.schedule &lt;min&gt; &lt;msg&gt;</code>
├─ <code>.note &lt;k&gt; &lt;v&gt;</code> | <code>.get &lt;k&gt;</code> | <code>.notes</code> | <code>.delnote &lt;k&gt;</code>
╰─ <code>.calc &lt;math&gt;</code> | <code>.qr &lt;txt&gt;</code> | <code>.remind &lt;m&gt; &lt;msg&gt;</code> | <code>.tr &lt;lang&gt;</code> | <code>.tts</code> | <code>.q</code>

╭─❍ <b>{f_goth("MAFIA & LOVE ANIMATIONS")}</b>
├─ <code>.mafia</code> | <code>.kill</code> | <code>.shoot</code> | <code>.warning</code> | <code>.hack</code> | <code>.bomb</code>
├─ <code>.love</code> | <code>.hug</code> | <code>.heart</code> | <code>.kiss</code> | <code>.propose</code> | <code>.rose</code>
╰─ <code>.slap</code> | <code>.moon</code> | <code>.loading &lt;txt&gt;</code> | <code>.type &lt;txt&gt;</code>

╭─❍ <b>{f_goth("AUTOMATION, ADMIN & FUN")}</b>
├─ <code>.afk on/off</code> | <code>.pmpermit on/off</code> | <code>.approve</code>
├─ <code>.autoreact on/off</code> | <code>.livebio on/off</code> | <code>.filter</code>
├─ <code>.ban</code> | <code>.unban</code> | <code>.mute</code> | <code>.unmute</code> | <code>.kick</code> | <code>.pin</code> | <code>.unpin</code>
├─ <code>.purge</code> | <code>.delme &lt;n&gt;</code> | <code>.readall</code> | <code>.tagall</code> | <code>.zombies</code>
╰─ <code>.clone</code> | <code>.revert</code> | <code>.mock</code> | <code>.fake</code> | <code>.dice</code> | <code>.flip</code> | <code>.eval</code>
"""


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]help$"))
async def help_cmd(event):
    await mafia_anim(event, "OPENING SYNDICATE ARSENAL", delay=0.09)
    await safe_edit(event, HELP_TEXT)


# ==========================================
# 👑 MAFIA BOSS CARD WITH USER PFP (.boss)
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]boss$"))
async def boss_cmd(event):
    me = await client.get_me()
    uptime = int(time.time() - START_TIME)
    hrs, rem = divmod(uptime, 3600)
    mins, secs = divmod(rem, 60)

    await mafia_anim(event, "SUMMONING THE DON", delay=0.11)

    uname = f"@{html.escape(me.username)}" if me.username else f_mono("CLASSIFIED")
    active_font = f_mono(STATE["font_style"].upper())

    caption = (
        f"╔══════════════════════════╗\n"
        f"   ☠️ <b>{BOSS_GOTH} {OWNER_GOTH}</b> ☠️\n"
        f"╚══════════════════════════╝\n"
        f"<blockquote>"
        f"╭─❍ <b>{f_double('THE UNDERWORLD DON')}</b>\n"
        f"├─ 👑 <b>{f_serif('NAME')}:</b> {OWNER_SERIF}\n"
        f"├─ 🩸 <b>{f_serif('HANDLE')}:</b> {uname}\n"
        f"├─ 🆔 <b>{f_serif('UID')}:</b> <code>{me.id}</code>\n"
        f"├─ ⚡ <b>{f_serif('ENGINE')}:</b> {f_mono('V9 ROCKET-MAFIA')}\n"
        f"├─ 🖋️ <b>{f_serif('FONT')}:</b> {active_font}\n"
        f"├─ ⏱️ <b>{f_serif('UPTIME')}:</b> <code>{hrs}H {mins}M {secs}S</code>\n"
        f"├─ 🚀 <b>{f_serif('BURST')}:</b> <code>{SPAM_BATCH_SIZE}X</code> | 💣 <b>{f_serif('RAIDS')}:</b> <code>{len(RAD_MESSAGES)}</code>\n"
        f"╰─ 🔥 <b>{f_serif('STATUS')}:</b> {f_goth('UNTOUCHABLE')}"
        f"</blockquote>\n"
        f"<i>✦ {f_small('fear is temporary • respect is permanent')} ✦</i>"
    )

    pfp = None
    try:
        pfp = await client.download_profile_photo("me")
        if pfp:
            await client.send_file(
                event.chat_id,
                pfp,
                caption=caption,
                parse_mode="html",
                reply_to=event.reply_to_msg_id,
            )
            await event.delete()
        else:
            await safe_edit(event, caption)
    except Exception:
        await safe_edit(event, caption)
    finally:
        if pfp and os.path.exists(pfp):
            try:
                os.remove(pfp)
            except Exception:
                pass


# ==========================================
# ⚙️ STATUS, PING, ALIVE & STATS
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]status$"))
async def status_cmd(event):
    def _b(flag):
        return f"🟢 {f_mono('ON')}" if flag else f"🔴 {f_mono('OFF')}"

    ghost_str = f"🟢 {f_mono(str(STATE['ghost_secs']) + 'S')}" if STATE["ghost_secs"] > 0 else f"🔴 {f_mono('OFF')}"
    await safe_edit(
        event,
        f"╔══════════════════════╗\n"
        f"  ⚙️ <b>{f_goth('SYNDICATE STATUS')}</b> ⚙️\n"
        f"╚══════════════════════╝\n"
        f"<blockquote>"
        f"╭─❍ <b>{f_double('ACTIVE MODULES')}</b>\n"
        f"├─ <b>{f_serif('FONT')}:</b> {_b(STATE['autofont'])} ({f_mono(STATE['font_style'].upper())})\n"
        f"├─ <b>{f_serif('QUOTE')}:</b> {_b(STATE['autoquote'])} | <b>{f_serif('SPOILER')}:</b> {_b(STATE['autospoiler'])}\n"
        f"├─ <b>{f_serif('GHOST')}:</b> {ghost_str} | <b>{f_serif('ONLINE')}:</b> {_b(STATE['always_online'])}\n"
        f"├─ <b>{f_serif('AFK')}:</b> {_b(STATE['afk'])} | <b>{f_serif('PM GUARD')}:</b> {_b(STATE['pmpermit'])}\n"
        f"├─ <b>{f_serif('REACT')}:</b> {_b(STATE['autoreact'])} | <b>{f_serif('LIVE BIO')}:</b> {_b(STATE['livebio'])}\n"
        f"├─ <b>{f_serif('DELOG')}:</b> {_b(STATE['delog'])} | <b>{f_serif('ANTI-EDIT')}:</b> {_b(STATE['antiedit'])}\n"
        f"╰─ <b>{f_serif('KW ALERT')}:</b> {_b(STATE['kwalert'])} | <b>{f_serif('NOTES')}:</b> <code>{len(STATE['notes'])}</code>"
        f"</blockquote>",
    )


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]ping$"))
async def ping_cmd(event):
    start = time.perf_counter()
    await mafia_anim(event, "RADAR PING", delay=0.09)
    ms = round((time.perf_counter() - start) * 1000, 2)
    await safe_edit(
        event,
        f"╭─❍ ☠️ <b>{BOSS_GOTH} • {f_double('PONG!')}</b> ⚡\n"
        f"├─ <b>{f_serif('OWNER')}:</b> {OWNER_SERIF}\n"
        f"├─ <b>{f_serif('LATENCY')}:</b> <code>{ms} MS</code>\n"
        f"╰─ <b>{f_serif('ENGINE')}:</b> {f_mono('ROCKET-FAST')} 🔥",
    )


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]alive$"))
async def alive_cmd(event):
    uptime = int(time.time() - START_TIME)
    hrs, rem = divmod(uptime, 3600)
    mins, secs = divmod(rem, 60)
    await mafia_anim(event, "SYSTEM PULSE", delay=0.09)
    await safe_edit(
        event,
        f"╔══════════════════════╗\n"
        f"  ☠️ <b>{BOSS_GOTH} {OWNER_GOTH} {f_double('ONLINE')}</b> ☠️\n"
        f"╚══════════════════════╝\n"
        f"<blockquote>"
        f"╭─❍ <b>{f_serif('SYNDICATE CORE')}</b>\n"
        f"├─ ⏱️ <b>{f_small('uptime')}:</b> <code>{hrs}H {mins}M {secs}S</code>\n"
        f"├─ ⚡ <b>{f_small('mode')}:</b> {f_mono('MAFIA DANGER V9')}\n"
        f"╰─ 📖 <b>{f_small('commands')}:</b> <code>.help</code>"
        f"</blockquote>",
    )


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]stats$"))
async def stats_cmd(event):
    await mafia_anim(event, "SCANNING EMPIRE", delay=0.10)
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
        f"╭─❍ 📊 <b>{BOSS_GOTH} • {f_double('EMPIRE STATS')}</b>\n"
        f"├─ 👤 <b>{f_serif('DMS')}:</b> <code>{dms}</code>\n"
        f"├─ 👥 <b>{f_serif('GROUPS')}:</b> <code>{groups}</code>\n"
        f"├─ 📢 <b>{f_serif('CHANNELS')}:</b> <code>{channels}</code>\n"
        f"├─ 🤖 <b>{f_serif('BOTS')}:</b> <code>{bots}</code>\n"
        f"╰─ 📩 <b>{f_serif('UNREAD')}:</b> <code>{unread}</code>",
    )


# ==========================================
# 🌟 SMART, SPY & VAULT FEATURES
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]dmdel$"))
async def dmdel_cmd(event):
    now = time.time()
    STATE["deleted_dms"] = [i for i in STATE["deleted_dms"] if now - i[3] <= 86400]
    if not STATE["deleted_dms"]:
        return await safe_edit(event, f"📭 <b>{BOSS_GOTH} • {f_mono('NO DELETED DMS IN LAST 24H.')}</b>")

    lines = [f"🕵️ <b>{BOSS_GOTH} • {f_double('DELETED DM VAULT (24H)')}</b>\n"]
    for idx, (sname, sid, txt, ts) in enumerate(STATE["deleted_dms"][-20:], 1):
        t_str = datetime.fromtimestamp(ts).strftime("%I:%M %p")
        lines.append(
            f"<b>{idx}. {html.escape(f_serif(sname))}</b> (<code>{sid}</code>) • <i>{t_str}</i>\n"
            f"<blockquote>{html.escape(txt[:250])}</blockquote>"
        )
    await safe_edit(event, "\n".join(lines)[:4000])


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]snipe$"))
async def snipe_cmd(event):
    data = STATE["last_deleted"].get(event.chat_id)
    if not data:
        return await safe_edit(event, f"❌ <b>{f_mono('NO RECENTLY DELETED MESSAGE HERE.')}</b>")
    sname, sid, txt, ts = data
    t_str = datetime.fromtimestamp(ts).strftime("%I:%M:%S %p")
    await safe_edit(
        event,
        f"╭─❍ 🎯 <b>{BOSS_GOTH} • {f_double('SNIPED TARGET')}</b>\n"
        f"├─ <b>{f_serif('FROM')}:</b> {html.escape(f_serif(sname))} (<code>{sid}</code>)\n"
        f"╰─ <b>{f_serif('TIME')}:</b> <code>{t_str}</code>\n"
        f"<blockquote>{html.escape(txt[:3000])}</blockquote>",
    )


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]timer (\d+) (.+)"))
async def timer_cmd(event):
    secs = int(event.pattern_match.group(1))
    msg = f_serif(event.pattern_match.group(2))
    await safe_edit(event, f"⏳ {html.escape(msg)}")

    async def _self_destruct():
        await asyncio.sleep(secs)
        try:
            await event.delete()
        except Exception:
            pass

    asyncio.create_task(_self_destruct())


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]schedule ([\d\.]+) (.+)"))
async def schedule_cmd(event):
    mins = float(event.pattern_match.group(1))
    msg = f_serif(event.pattern_match.group(2))
    await safe_edit(event, f"🕒 <b>{f_mono('SCHEDULED FOR')} <code>{mins}M</code>!</b>")
    await asyncio.sleep(1.2)
    try:
        await event.delete()
    except Exception:
        pass

    async def _send_later():
        await asyncio.sleep(mins * 60)
        try:
            await client.send_message(event.chat_id, msg)
        except Exception:
            pass

    asyncio.create_task(_send_later())


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]copy\s+(https?://t\.me/\S+)"))
async def copy_cmd(event):
    link = event.pattern_match.group(1).strip()
    await mafia_anim(event, "EXTRACTING INTEL", delay=0.10)
    try:
        m_priv = re.match(r"https?://t\.me/c/(\d+)/(\d+)", link)
        m_pub = re.match(r"https?://t\.me/([A-Za-z0-9_]+)/(\d+)", link)
        if m_priv:
            chat_id, msg_id = int(f"-100{m_priv.group(1)}"), int(m_priv.group(2))
        elif m_pub:
            chat_id, msg_id = m_pub.group(1), int(m_pub.group(2))
        else:
            return await safe_edit(event, f"❌ <b>{f_mono('INVALID TELEGRAM LINK!')}</b>")

        msg = await client.get_messages(chat_id, ids=msg_id)
        if not msg:
            return await safe_edit(event, f"❌ <b>{f_mono('POST NOT FOUND OR NO ACCESS!')}</b>")

        if msg.media:
            file = await msg.download_media()
            if file:
                try:
                    cap = msg.text or f"🔒 <b>{BOSS_GOTH} • {f_serif('EXTRACTED MEDIA')}</b>"
                    await client.send_file("me", file, caption=cap, parse_mode="html")
                finally:
                    if os.path.exists(file):
                        os.remove(file)
        elif msg.text:
            await client.send_message("me", msg.text)

        await safe_edit(event, f"✅ <b>{f_mono('SAVED TO SAVED MESSAGES!')}</b>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>{f_mono('COPY ERROR')}:</b> <code>{html.escape(str(e)[:250])}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]note (\S+) ([\s\S]+)"))
async def note_add_cmd(event):
    key = event.pattern_match.group(1).lower()
    val = event.pattern_match.group(2).strip()
    STATE["notes"][key] = val
    await safe_edit(event, f"📌 <b>{f_serif('NOTE SAVED')}:</b> <code>{html.escape(key)}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]get (\S+)$"))
async def note_get_cmd(event):
    key = event.pattern_match.group(1).lower()
    if key in STATE["notes"]:
        await safe_edit(event, html.escape(STATE["notes"][key]))
    else:
        await safe_edit(event, f"❌ <b>{f_mono('NOTE NOT FOUND')}:</b> <code>{html.escape(key)}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]delnote (\S+)$"))
async def note_del_cmd(event):
    key = event.pattern_match.group(1).lower()
    STATE["notes"].pop(key, None)
    await safe_edit(event, f"🗑️ <b>{f_mono('NOTE DELETED')}:</b> <code>{html.escape(key)}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]notes$"))
async def notes_list_cmd(event):
    if not STATE["notes"]:
        return await safe_edit(event, f"📭 <b>{f_mono('NO SAVED NOTES YET.')}</b>")
    items = "\n".join(f"• <code>{html.escape(k)}</code>" for k in sorted(STATE["notes"]))
    await safe_edit(event, f"📂 <b>{BOSS_GOTH} • {f_double('SAVED NOTES')}</b>\n\n{items}")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]calc (.+)"))
async def calc_cmd(event):
    expr = event.pattern_match.group(1).strip()
    try:
        allowed = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}
        allowed.update({"abs": abs, "round": round, "min": min, "max": max, "pow": pow})
        ans = eval(expr, {"__builtins__": {}}, allowed)
        await safe_edit(
            event,
            f"🧮 <b>{f_serif('CALC')}:</b> <code>{html.escape(expr)}</code>\n"
            f"⚡ <b>{f_serif('RESULT')}:</b> <code>{html.escape(str(ans))}</code>",
        )
    except Exception as e:
        await safe_edit(event, f"❌ <b>{f_mono('MATH ERROR')}:</b> <code>{html.escape(str(e))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]v2a$"))
async def v2a_cmd(event):
    reply = await event.get_reply_message()
    if not reply or not reply.media:
        return await safe_edit(event, f"❌ <b>{f_mono('REPLY TO A VIDEO WITH .v2a!')}</b>")
    await mafia_anim(event, "EXTRACTING AUDIO", delay=0.10)
    vid_path = None
    aud_path = f"v2a_{event.chat_id}_{event.id}.mp3"
    try:
        vid_path = await reply.download_media()
        if not vid_path:
            return await safe_edit(event, f"❌ <b>{f_mono('COULD NOT DOWNLOAD VIDEO!')}</b>")
        proc = await asyncio.create_subprocess_exec(
            "ffmpeg", "-y", "-i", vid_path, "-vn", "-ab", "192k", aud_path,
            stdout=asyncio.subprocess.DEVNULL,
            stderr=asyncio.subprocess.DEVNULL,
        )
        await proc.communicate()
        if proc.returncode != 0 or not os.path.exists(aud_path):
            return await safe_edit(event, f"❌ <b>{f_mono('FFMPEG FAILED OR NOT INSTALLED!')}</b>")
        await client.send_file(
            event.chat_id,
            aud_path,
            caption=f"🎧 <b>{BOSS_GOTH} • {f_serif('EXTRACTED AUDIO')}</b>",
            parse_mode="html",
            reply_to=reply.id,
        )
        await event.delete()
    except FileNotFoundError:
        await safe_edit(event, f"❌ <b>{f_mono('FFMPEG NOT FOUND ON SERVER!')}</b>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>{f_mono('V2A ERROR')}:</b> <code>{html.escape(str(e)[:200])}</code>")
    finally:
        for p in (vid_path, aud_path):
            if p and os.path.exists(p):
                try:
                    os.remove(p)
                except Exception:
                    pass


# ==========================================
# ✨ AUTO MULTI-FONT, QUOTE, SPOILER & GHOST MODE
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]setfont (serif|goth|mono|small|double)$"))
async def setfont_cmd(event):
    style = event.pattern_match.group(1)
    STATE["font_style"] = style
    STATE["autofont"] = True
    sample = FONT_REGISTRY[style](f"BOSS KRISH {style.upper()} ACTIVE")
    await safe_edit(event, f"🖋️ <b>{f_serif('FONT SWITCHED')}:</b>\n<blockquote>{sample}</blockquote>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]font (on|off)$"))
async def font_toggle(event):
    STATE["autofont"] = event.pattern_match.group(1) == "on"
    st = f"🟢 {f_mono('ON')} ({STATE['font_style'].upper()})" if STATE["autofont"] else f"🔴 {f_mono('OFF')}"
    await safe_edit(event, f"🔤 <b>{f_serif('AUTO FONT')}:</b> {st}")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]quote (on|off)$"))
async def quote_toggle(event):
    STATE["autoquote"] = event.pattern_match.group(1) == "on"
    st = f"🟢 {f_mono('ON')}" if STATE["autoquote"] else f"🔴 {f_mono('OFF')}"
    await safe_edit(event, f"💬 <b>{f_serif('AUTO QUOTE')}:</b> {st}")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]sp (on|off)$"))
async def spoiler_toggle(event):
    STATE["autospoiler"] = event.pattern_match.group(1) == "on"
    st = f"🟢 {f_mono('ON')}" if STATE["autospoiler"] else f"🔴 {f_mono('OFF')}"
    await safe_edit(event, f"🕶️ <b>{f_serif('AUTO SPOILER')}:</b> {st}")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]ghost (\d+|off)$"))
async def ghost_cmd(event):
    arg = event.pattern_match.group(1)
    if arg == "off":
        STATE["ghost_secs"] = 0
        await safe_edit(event, f"👻 <b>{f_serif('GHOST MODE')}:</b> 🔴 {f_mono('OFF')}")
    else:
        STATE["ghost_secs"] = int(arg)
        await safe_edit(event, f"👻 <b>{f_serif('GHOST MODE')}:</b> 🟢 {f_mono(arg + 'S AUTO-DELETE')}")


@client.on(events.NewMessage(outgoing=True))
async def auto_style_and_ghost_handler(event):
    txt = event.raw_text or ""
    if txt.startswith((".", "/")):
        return

    if txt and (STATE["autofont"] or STATE["autoquote"] or STATE["autospoiler"]):
        styled = FONT_REGISTRY[STATE["font_style"]](txt) if STATE["autofont"] else txt
        safe_txt = html.escape(styled)
        if STATE["autospoiler"]:
            safe_txt = f"<tg-spoiler>{safe_txt}</tg-spoiler>"
        if STATE["autoquote"]:
            safe_txt = f"<blockquote>{safe_txt}</blockquote>"
        await safe_edit(event, safe_txt, parse_mode="html")

    if STATE["ghost_secs"] > 0:
        delay = STATE["ghost_secs"]

        async def _vanish():
            await asyncio.sleep(delay)
            try:
                await event.delete()
            except Exception:
                pass

        asyncio.create_task(_vanish())


# ==========================================
# 🟢 24/7 ALWAYS ONLINE
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]online (on|off)$"))
async def online_toggle(event):
    global ONLINE_TASK
    if event.pattern_match.group(1) == "on":
        STATE["always_online"] = True
        if not ONLINE_TASK or ONLINE_TASK.done():
            ONLINE_TASK = asyncio.create_task(always_online_loop())
        await safe_edit(event, f"🟢 <b>{f_serif('24/7 ALWAYS ONLINE')}:</b> {f_mono('ON')}")
    else:
        STATE["always_online"] = False
        if ONLINE_TASK and not ONLINE_TASK.done():
            ONLINE_TASK.cancel()
        await safe_edit(event, f"🔴 <b>{f_serif('24/7 ALWAYS ONLINE')}:</b> {f_mono('OFF')}")


async def always_online_loop():
    while STATE["always_online"]:
        try:
            await client(functions.account.UpdateStatusRequest(offline=False))
        except Exception:
            pass
        await asyncio.sleep(45)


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
        return await safe_edit(event, f"❌ <b>{f_mono('PROVIDE A VALID LINK!')}</b> <code>.dl https://...</code>")

    await mafia_anim(event, "DOWNLOADING MEDIA", delay=0.10)
    out_prefix = f"dl_{event.chat_id}_{event.id}"
    try:
        filepath, title = await asyncio.to_thread(_download_video_sync, url.strip(), out_prefix)
        if not filepath or not os.path.exists(filepath):
            return await safe_edit(event, f"❌ <b>{f_mono('DOWNLOAD FAILED! CHECK LINK.')}</b>")

        await safe_edit(event, f"📤 <b>{BOSS_GOTH} • {f_mono('UPLOADING TO TELEGRAM...')}</b> ⚡")
        await client.send_file(
            event.chat_id,
            filepath,
            caption=f"🎬 <b>{html.escape(f_serif(str(title)[:200]))}</b>",
            parse_mode="html",
            supports_streaming=True,
            reply_to=event.reply_to_msg_id,
        )
        await event.delete()
    except Exception as e:
        await safe_edit(event, f"❌ <b>{f_mono('DOWNLOAD ERROR')}:</b>\n<code>{html.escape(str(e)[:250])}</code>")
    finally:
        for f in glob.glob(f"{out_prefix}.*"):
            try:
                os.remove(f)
            except Exception:
                pass


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]song (.+)"))
async def song_cmd(event):
    query = event.pattern_match.group(1).strip()
    await mafia_anim(event, "HUNTING TRACK", delay=0.10)
    out_prefix = f"song_{event.chat_id}_{event.id}"
    try:
        filepath, title, uploader = await asyncio.to_thread(_download_song_sync, query, out_prefix)
        if not filepath or not os.path.exists(filepath):
            return await safe_edit(event, f"❌ <b>{f_mono('SONG NOT FOUND!')}</b>")
        await safe_edit(event, f"📤 <b>{BOSS_GOTH} • {f_mono('UPLOADING AUDIO...')}</b> 🎧")
        await client.send_file(
            event.chat_id,
            filepath,
            caption=f"🎧 <b>{html.escape(f_serif(title))}</b>\n👤 <i>{html.escape(f_small(uploader))}</i>",
            parse_mode="html",
            attributes=[types.DocumentAttributeAudio(duration=0, title=title, performer=uploader)],
            reply_to=event.reply_to_msg_id,
        )
        await event.delete()
    except Exception as e:
        await safe_edit(event, f"❌ <b>{f_mono('SONG ERROR')}:</b> <code>{html.escape(str(e)[:250])}</code>")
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
        return await safe_edit(event, f"❌ <b>{f_mono('GIVE TEXT OR LINK!')}</b>")
    filename = f"qr_{event.chat_id}_{event.id}.png"
    await mafia_anim(event, "GENERATING QR", delay=0.10)
    try:
        await asyncio.to_thread(_generate_qr_sync, text, filename)
        await client.send_file(
            event.chat_id,
            filename,
            caption=f"🔲 <b>{f_serif('QR CODE')}:</b> <code>{html.escape(text[:100])}</code>",
            parse_mode="html",
            reply_to=event.reply_to_msg_id,
        )
        await event.delete()
    except Exception as e:
        await safe_edit(event, f"❌ <b>{f_mono('QR ERROR')}:</b> <code>{html.escape(str(e))}</code>")
    finally:
        if os.path.exists(filename):
            os.remove(filename)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]remind ([\d\.]+) (.+)"))
async def remind_cmd(event):
    mins = float(event.pattern_match.group(1))
    msg = f_serif(event.pattern_match.group(2))
    await safe_edit(event, f"⏰ <b>{f_mono('REMINDER LOCKED FOR')} <code>{mins}M</code>!</b>")

    async def _wait_and_remind():
        await asyncio.sleep(mins * 60)
        try:
            await client.send_message(
                event.chat_id,
                f"⏰ <b>{BOSS_GOTH} • {f_double('REMINDER!')}</b>\n<blockquote>{html.escape(msg)}</blockquote>",
                parse_mode="html",
            )
        except Exception:
            pass

    asyncio.create_task(_wait_and_remind())


# ==========================================
# ☠️ MAFIA, DANGER & LOVE ANIMATIONS
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]mafia$"))
async def mafia_cmd(event):
    frames = [
        f"🚬 <b>{f_mono('ENTERING THE ROOM...')}</b>",
        f"🕶️ <b>{f_serif('EVERYONE GOES SILENT...')}</b>",
        f"🔫 <b>{f_double('LOCKED & LOADED.')}</b>",
        f"☠️ <b>{BOSS_GOTH} {OWNER_GOTH}</b>\n<blockquote><i>{f_small('you talk too much. we act.')}</i></blockquote>",
    ]
    for f in frames:
        await safe_edit(event, f)
        await asyncio.sleep(0.5)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]shoot$"))
async def shoot_cmd(event):
    frames = [
        "🔫              🧍",
        "🔫 💥💨         🧍",
        "🔫      💨      🧍",
        "🔫          💥  😵",
        f"☠️ <b>{f_goth('TARGET ELIMINATED BY')} {BOSS_GOTH}!</b> 🩸",
    ]
    for f in frames:
        await safe_edit(event, f)
        await asyncio.sleep(0.38)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]kill$"))
async def kill_cmd(event):
    frames = [
        f"🔪 <b>{f_mono('LOCKING TARGET...')}</b>",
        f"🩸 <b>{f_double('NO ESCAPE...')}</b>",
        f"☠️ <b>{f_goth('REST IN PEACE.')}</b>\n<i>— {BOSS_SERIF} {OWNER_SERIF}</i>",
    ]
    for f in frames:
        await safe_edit(event, f)
        await asyncio.sleep(0.45)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]warning$"))
async def warning_cmd(event):
    frames = [
        f"⚠️ <b>{f_double('WARNING 1/3')}</b>",
        f"🚨 <b>{f_double('WARNING 2/3')}</b>",
        f"☠️ <b>{f_goth('FINAL WARNING')}</b>\n<blockquote>{f_mono('CROSS THE LINE AND FACE THE SYNDICATE.')}</blockquote>",
    ]
    for f in frames:
        await safe_edit(event, f)
        await asyncio.sleep(0.45)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]love$"))
async def love_cmd(event):
    frames = [
        "🤍🤍🤍🤍🤍\n🤍🤍❤️🤍🤍\n🤍🤍🤍🤍🤍",
        "🤍❤️🤍❤️🤍\n❤️❤️❤️❤️❤️\n🤍❤️❤️❤️🤍\n🤍🤍❤️🤍🤍",
        f"🤍💖🤍💖🤍\n💖💖💖💖💖\n🤍💖💖💖🤍\n🤍🤍💖🤍🤍\n\n✨ <b>{f_goth('I Love You')}</b> ❤️",
    ]
    for f in frames:
        await safe_edit(event, f)
        await asyncio.sleep(0.48)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]hug$"))
async def hug_cmd(event):
    for f in [
        "🏃‍♂️ 💨 💨        🧍‍♀️",
        "      🏃‍♂️ 💨    🧍‍♀️",
        f"         💖 🫂 💖\n✨ <b>{f_serif('WARM HUG FOR YOU!')}</b> 🫂",
    ]:
        await safe_edit(event, f)
        await asyncio.sleep(0.45)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]heart$"))
async def heart_cmd(event):
    for h in ["❤️", "🧡", "💛", "💚", "💙", "💜", "💖", "❤️‍🔥"]:
        await safe_edit(event, f"{h * 3}\n{h} <b>{f_serif('FOR YOU')}</b> {h}\n{h * 3}")
        await asyncio.sleep(0.32)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]kiss$"))
async def kiss_cmd(event):
    for f in [
        "😘            😊",
        "😘     💋     😊",
        f"😘           😍💖\n💋 <b>{f_goth('Mwaaahhh!')}</b> ❤️",
    ]:
        await safe_edit(event, f)
        await asyncio.sleep(0.45)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]propose$"))
async def propose_cmd(event):
    for f in [
        "🚶‍♂️ 🌹          🧍‍♀️",
        "          🧎‍♂️ 💍 🧍‍♀️",
        f"          🧎‍♂️ 💍 😍✨\n💍 <b>{f_goth('Will You Be Mine Forever?')}</b> ❤️",
    ]:
        await safe_edit(event, f)
        await asyncio.sleep(0.55)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]rose$"))
async def rose_cmd(event):
    for f in ["🌱", "🌿", "🌷", f"💐 🌹 <b>{f_serif('A ROSE FOR YOU!')}</b> 🌹 💐"]:
        await safe_edit(event, f)
        await asyncio.sleep(0.42)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]slap$"))
async def slap_cmd(event):
    for f in [
        "😈 ✋         😳",
        "😈       ✋   😳",
        f"😈          💥😵\n🖐️ <b>{f_goth('SLAPPED BY')} {BOSS_GOTH}!</b> 🔥",
    ]:
        await safe_edit(event, f)
        await asyncio.sleep(0.4)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]bomb$"))
async def bomb_cmd(event):
    for f in [
        f"💣 <b>{f_mono('DETONATING IN 3...')}</b>",
        f"💣 <b>{f_mono('DETONATING IN 2...')}</b>",
        f"💣 <b>{f_mono('DETONATING IN 1...')}</b>",
        f"💥🔥💥🔥💥\n<b>{f_double('BOOOOOM!!')}</b> 💥🔥",
    ]:
        await safe_edit(event, f)
        await asyncio.sleep(0.5)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]moon$"))
async def moon_cmd(event):
    for m in ["🌑", "🌒", "🌓", "🌔", "🌕", "🌖", "🌗", "🌘", f"🌕 ✨ <b>{f_goth('Good Night!')}</b> ✨"]:
        await safe_edit(event, m)
        await asyncio.sleep(0.32)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]loading (.+)"))
async def loading_cmd(event):
    text = html.escape(f_serif(event.pattern_match.group(1)))
    for b in ["[██░░░░░░░░] 20%", "[████░░░░░░] 40%", "[██████░░░░] 60%", "[████████░░] 80%", "[██████████] 100% ✅"]:
        await safe_edit(event, f"⚡ <b>{text}</b>\n<code>{b}</code>")
        await asyncio.sleep(0.32)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]hack$"))
async def hack_cmd(event):
    for s in [
        f"☠️ <b>{f_mono('BREACHING FIREWALL...')}</b> [██░░░░░░░░] 20%",
        f"🔓 <b>{f_mono('INJECTING PAYLOAD...')}</b> [█████░░░░░] 50%",
        f"📡 <b>{f_mono('SIPHONING DATABASE...')}</b> [████████░░] 80%",
        f"✅ <b>{f_goth('SYSTEM OWNED BY')} {BOSS_GOTH}!</b> [██████████] 100% ⚡",
    ]:
        await safe_edit(event, s)
        await asyncio.sleep(0.45)


# ==========================================
# 🔥 25X ROCKET BURST SPAM & LIVE RAID MANAGER
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]stop$"))
async def stop_cmd(event):
    global SPAM_ACTIVE
    SPAM_ACTIVE = False
    await safe_edit(event, f"🛑 <b>{BOSS_GOTH} • {f_mono('ALL OPERATIONS HALTED.')}</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]spam (\d+) (.+)"))
async def spam_cmd(event):
    count = int(event.pattern_match.group(1))
    text = f_serif(event.pattern_match.group(2))
    reply_to = event.reply_to_msg_id
    await mafia_anim(event, "ROCKET SPAM", delay=0.09)
    await event.delete()
    await rocket_burst(count, lambda: client.send_message(event.chat_id, text, reply_to=reply_to))


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]delayspam ([\d\.]+) (\d+) (.+)"))
async def delayspam_cmd(event):
    global SPAM_ACTIVE
    delay = float(event.pattern_match.group(1))
    count = int(event.pattern_match.group(2))
    text = f_serif(event.pattern_match.group(3))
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


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]addrad\s+([\s\S]+)"))
async def addrad_cmd(event):
    lines = [ln.strip() for ln in event.pattern_match.group(1).splitlines() if ln.strip()]
    if not lines:
        return await safe_edit(event, f"❌ <b>{f_mono('NO VALID LINES FOUND!')}</b>")
    RAD_MESSAGES.extend(lines)
    await safe_edit(
        event,
        f"✅ <b>{f_serif('LOADED')} <code>{len(lines)}</code> {f_serif('RAID LINES!')}</b>\n"
        f"• <b>{f_small('total ammo')}:</b> <code>{len(RAD_MESSAGES)}</code>",
    )


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]clearrad$"))
async def clearrad_cmd(event):
    RAD_MESSAGES.clear()
    await safe_edit(event, f"🗑️ <b>{f_mono('RAID AMMO CLEARED.')}</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]rad (\d+)$"))
async def rad_cmd(event):
    count = int(event.pattern_match.group(1))
    if not RAD_MESSAGES:
        return await safe_edit(event, f"❌ <b>{f_mono('RAID LIST EMPTY! USE .addrad')}</b>")
    reply_to = event.reply_to_msg_id
    await mafia_anim(event, "MAFIA RAID LAUNCH", delay=0.09)
    await event.delete()
    await rocket_burst(
        count,
        lambda: client.send_message(event.chat_id, f_serif(random.choice(RAD_MESSAGES)), reply_to=reply_to),
    )


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]addstk$"))
async def addstk_cmd(event):
    reply = await event.get_reply_message()
    if not reply or not reply.sticker:
        return await safe_edit(event, f"❌ <b>{f_mono('REPLY TO A STICKER WITH .addstk!')}</b>")
    try:
        saved = await client.send_file("me", reply.media)
        if saved.id not in CUSTOM_STICKERS:
            CUSTOM_STICKERS.append(saved.id)
        await safe_edit(event, f"✅ <b>{f_serif('STICKER LOADED!')}</b> <code>{saved.id}</code> | {f_small('total')}: <code>{len(CUSTOM_STICKERS)}</code>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>{f_mono('ERROR')}:</b> <code>{html.escape(str(e))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]delstk$"))
async def delstk_cmd(event):
    if CUSTOM_STICKERS:
        rem = CUSTOM_STICKERS.pop()
        await safe_edit(event, f"🗑️ <b>{f_mono('REMOVED')} <code>{rem}</code> | {f_mono('LEFT')}: <code>{len(CUSTOM_STICKERS)}</code></b>")
    else:
        await safe_edit(event, f"❌ <b>{f_mono('STICKER LIST EMPTY!')}</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]getstk$"))
async def getstk_cmd(event):
    reply = await event.get_reply_message()
    if not reply or not reply.sticker:
        return await safe_edit(event, f"❌ <b>{f_mono('REPLY TO A STICKER!')}</b>")
    await safe_edit(event, f"🆔 <b>{f_serif('STICKER ID')}:</b> <code>{reply.id}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]stkspam (\d+)$"))
async def stkspam_cmd(event):
    count = int(event.pattern_match.group(1))
    if not CUSTOM_STICKERS:
        return await safe_edit(event, f"❌ <b>{f_mono('NO STICKERS! USE .addstk FIRST.')}</b>")
    reply_to = event.reply_to_msg_id
    await mafia_anim(event, "STICKER STORM", delay=0.09)
    await event.delete()
    msgs = await client.get_messages("me", ids=CUSTOM_STICKERS)
    if not isinstance(msgs, list):
        msgs = [msgs]
    media_list = [m.media for m in msgs if m and m.media]
    if media_list:
        await rocket_burst(count, lambda: client.send_file(event.chat_id, random.choice(media_list), reply_to=reply_to))


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]dmspam (\S+) (\d+) (.+)"))
async def dmspam_cmd(event):
    target = event.pattern_match.group(1)
    count = int(event.pattern_match.group(2))
    text = f_serif(event.pattern_match.group(3))
    await mafia_anim(event, "DM ASSAULT", delay=0.09)
    await safe_edit(event, f"🚀 <b>{f_serif('DM BURST ON')}</b> <code>{html.escape(target)}</code>")
    await rocket_burst(count, lambda: client.send_message(target, text))


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]gcast (.+)"))
async def gcast_cmd(event):
    text = f_serif(event.pattern_match.group(1))
    await mafia_anim(event, "GLOBAL BROADCAST", delay=0.09)
    group_ids = [d.id async for d in client.iter_dialogs() if d.is_group]
    sent = 0
    for i in range(0, len(group_ids), 10):
        chunk = group_ids[i : i + 10]
        res = await asyncio.gather(*(client.send_message(gid, text) for gid in chunk), return_exceptions=True)
        sent += sum(1 for r in res if not isinstance(r, Exception))
        await asyncio.sleep(0.2)
    await safe_edit(event, f"✅ <b>{f_serif('BROADCASTED TO')} <code>{sent}</code> {f_serif('GROUPS!')}</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]replyraid (on|off)$"))
async def replyraid_toggle(event):
    reply = await event.get_reply_message()
    if not reply:
        return await safe_edit(event, f"❌ <b>{f_mono('REPLY TO A TARGET!')}</b>")
    uid = reply.sender_id
    if event.pattern_match.group(1) == "on":
        STATE["replyraid_users"].add(uid)
        await safe_edit(event, f"☠️ <b>{f_goth('REPLY RAID LOCKED ON')}</b> <code>{uid}</code>")
    else:
        STATE["replyraid_users"].discard(uid)
        await safe_edit(event, f"✅ <b>{f_mono('REPLY RAID REMOVED FOR')}</b> <code>{uid}</code>")


# ==========================================
# 🤖 AUTOMATION & SPY TOGGLES
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]afk (on|off)(?: (.+))?"))
async def afk_toggle(event):
    if event.pattern_match.group(1) == "on":
        reason = f_serif(event.pattern_match.group(2) or "ON A MAFIA MISSION")
        STATE["afk"] = True
        STATE["afk_reason"] = reason
        STATE["afk_time"] = time.time()
        STATE["afk_notified"].clear()
        await safe_edit(event, f"🌙 <b>{BOSS_GOTH} • {f_double('AFK ACTIVE')}</b>\n<b>{f_small('reason')}:</b> <code>{html.escape(reason)}</code>")
    else:
        STATE["afk"] = False
        STATE["afk_notified"].clear()
        await safe_edit(event, f"☀️ <b>{BOSS_GOTH} {f_serif('IS BACK! (AFK OFF)')}</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]pmpermit (on|off)$"))
async def pmpermit_toggle(event):
    STATE["pmpermit"] = event.pattern_match.group(1) == "on"
    st = f"🟢 {f_mono('ON')}" if STATE["pmpermit"] else f"🔴 {f_mono('OFF')}"
    await safe_edit(event, f"🛡️ <b>{f_serif('PM GUARD')}:</b> {st}")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]approve$"))
async def approve_cmd(event):
    if event.is_private:
        STATE["approved_users"].add(event.chat_id)
        STATE["pm_warns"].pop(event.chat_id, None)
        await safe_edit(event, f"✅ <b>{f_serif('APPROVED BY')} {BOSS_GOTH}.</b>")
    else:
        await safe_edit(event, f"❌ <b>{f_mono('WORKS ONLY IN DM.')}</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]autoreact (on|off)(?: (.+))?"))
async def autoreact_toggle(event):
    if event.pattern_match.group(1) == "on":
        STATE["autoreact"] = True
        if event.pattern_match.group(2):
            STATE["autoreact_emoji"] = event.pattern_match.group(2).strip()
        await safe_edit(event, f"✨ <b>{f_serif('AUTO-REACT ON')}:</b> {html.escape(STATE['autoreact_emoji'])}")
    else:
        STATE["autoreact"] = False
        await safe_edit(event, f"🔴 <b>{f_mono('AUTO-REACT OFF')}</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]delog (on|off)$"))
async def delog_toggle(event):
    STATE["delog"] = event.pattern_match.group(1) == "on"
    await safe_edit(event, f"🕵️ <b>{f_serif('DELETE LOGGER')}:</b> {'🟢 ' + f_mono('ON') if STATE['delog'] else '🔴 ' + f_mono('OFF')}")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]antiedit (on|off)$"))
async def antiedit_toggle(event):
    STATE["antiedit"] = event.pattern_match.group(1) == "on"
    await safe_edit(event, f"📝 <b>{f_serif('ANTI-EDIT')}:</b> {'🟢 ' + f_mono('ON') if STATE['antiedit'] else '🔴 ' + f_mono('OFF')}")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]kwalert (on|off)(?: (.+))?"))
async def kwalert_toggle(event):
    if event.pattern_match.group(1) == "on":
        STATE["kwalert"] = True
        if event.pattern_match.group(2):
            STATE["keywords"].add(event.pattern_match.group(2).lower().strip())
        await safe_edit(event, f"🔔 <b>{f_serif('KW ALERT ON')}:</b> <code>{html.escape(', '.join(STATE['keywords']) or 'NONE')}</code>")
    else:
        STATE["kwalert"] = False
        await safe_edit(event, f"🔕 <b>{f_mono('KW ALERT OFF')}</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]autofwd (on|off)$"))
async def autofwd_toggle(event):
    if event.pattern_match.group(1) == "on":
        STATE["autofwd_chats"].add(event.chat_id)
        await safe_edit(event, f"⏩ <b>{f_serif('AUTO-FORWARD ON')}</b>")
    else:
        STATE["autofwd_chats"].discard(event.chat_id)
        await safe_edit(event, f"⏹️ <b>{f_mono('AUTO-FORWARD OFF')}</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]livebio (on|off)$"))
async def livebio_toggle(event):
    global LIVEBIO_TASK
    if event.pattern_match.group(1) == "on":
        STATE["livebio"] = True
        if not LIVEBIO_TASK or LIVEBIO_TASK.done():
            LIVEBIO_TASK = asyncio.create_task(live_bio_loop())
        await safe_edit(event, f"⏱️ <b>{f_serif('LIVE BIO CLOCK ON')}</b>")
    else:
        STATE["livebio"] = False
        if LIVEBIO_TASK and not LIVEBIO_TASK.done():
            LIVEBIO_TASK.cancel()
        await safe_edit(event, f"🔴 <b>{f_mono('LIVE BIO CLOCK OFF')}</b>")


async def live_bio_loop():
    while STATE["livebio"]:
        now = f_mono(datetime.now().strftime("%I:%M %p"))
        try:
            await client(functions.account.UpdateProfileRequest(about=f"☠️ {BOSS_GOTH} {OWNER_GOTH} | 🕒 {now}"))
        except FloodWaitError as e:
            await asyncio.sleep(e.seconds)
        except Exception:
            pass
        await asyncio.sleep(60)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]filter (\S+) (.+)"))
async def add_filter(event):
    word = event.pattern_match.group(1).lower()
    STATE["filters"][word] = f_serif(event.pattern_match.group(2))
    await safe_edit(event, f"✅ <b>{f_serif('FILTER LOCKED')}:</b> <code>{html.escape(word)}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]delfilter (\S+)"))
async def del_filter(event):
    word = event.pattern_match.group(1).lower()
    STATE["filters"].pop(word, None)
    await safe_edit(event, f"🗑️ <b>{f_mono('FILTER REMOVED')}:</b> <code>{html.escape(word)}</code>")


# ==========================================
# 📥 INCOMING, DELETED & EDITED WATCHERS
# ==========================================
@client.on(events.NewMessage(incoming=True))
async def incoming_handler(event):
    if event.text:
        sender = await event.get_sender()
        sname = getattr(sender, "first_name", None) or getattr(sender, "title", None) or "User"
        STATE["msg_cache"][event.id] = (event.chat_id, event.sender_id, sname, event.text, event.is_private)
        if len(STATE["msg_cache"]) > 1500:
            STATE["msg_cache"].pop(next(iter(STATE["msg_cache"])))

    if event.chat_id in STATE["autofwd_chats"]:
        try:
            await event.forward_to("me")
        except Exception:
            pass

    if event.sender_id in STATE["replyraid_users"] and RAD_MESSAGES:
        try:
            await event.reply(f_serif(random.choice(RAD_MESSAGES)))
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
                        f"🔔 <b>{f_double('KEYWORD ALERT')}: '{html.escape(kw)}'</b>\n\n<blockquote>{html.escape(event.text)}</blockquote>",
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
        if now - STATE["afk_notified"].get(event.chat_id, 0) > 60:
            STATE["afk_notified"][event.chat_id] = now
            mins = int((now - STATE["afk_time"]) // 60)
            try:
                await event.reply(
                    f"🌙 <b>{BOSS_GOTH} {f_serif('IS AWAY')}</b> ({mins}M AGO)\n"
                    f"<b>{f_small('status')}:</b> <code>{html.escape(STATE['afk_reason'])}</code>",
                    parse_mode="html",
                )
            except Exception:
                pass

    if STATE["pmpermit"] and event.is_private and event.sender_id not in STATE["approved_users"]:
        warns = STATE["pm_warns"].get(event.sender_id, 0) + 1
        STATE["pm_warns"][event.sender_id] = warns
        try:
            if warns >= 3:
                await event.reply(f"🚫 <b>{f_goth('BLOCKED BY')} {BOSS_GOTH}.</b>", parse_mode="html")
                await client(functions.contacts.BlockRequest(event.sender_id))
            else:
                await event.reply(f"🛡️ <b>{BOSS_GOTH} {f_serif('PM GUARD')}:</b> {f_mono('WAIT FOR APPROVAL.')} ({warns}/3)", parse_mode="html")
        except Exception:
            pass


@client.on(events.MessageEdited(incoming=True))
async def edited_handler(event):
    if not event.text:
        return
    old_data = STATE["msg_cache"].get(event.id)
    if old_data:
        cid, sid, sname, old_text, is_priv = old_data
        if old_text != event.text:
            STATE["msg_cache"][event.id] = (cid, sid, sname, event.text, is_priv)
            if STATE["antiedit"]:
                try:
                    await client.send_message(
                        "me",
                        f"📝 <b>{f_double('EDITED MSG')}</b>\n"
                        f"• <b>{f_serif('FROM')}:</b> {html.escape(f_serif(sname))} (<code>{sid}</code>)\n"
                        f"• <b>{f_small('old')}:</b> {html.escape(old_text)}\n"
                        f"• <b>{f_small('new')}:</b> {html.escape(event.text)}",
                        parse_mode="html",
                    )
                except Exception:
                    pass


@client.on(events.MessageDeleted())
async def deleted_handler(event):
    now = time.time()
    for msg_id in event.deleted_ids:
        if msg_id in STATE["msg_cache"]:
            cid, sid, sname, text, is_priv = STATE["msg_cache"].pop(msg_id)
            STATE["last_deleted"][cid] = (sname, sid, text, now)
            if is_priv:
                STATE["deleted_dms"].append((sname, sid, text, now))
                STATE["deleted_dms"] = [i for i in STATE["deleted_dms"] if now - i[3] <= 86400]
            if STATE["delog"]:
                try:
                    await client.send_message(
                        "me",
                        f"🗑️ <b>{f_double('DELETED MSG')}</b>\n"
                        f"• <b>{f_serif('FROM')}:</b> {html.escape(f_serif(sname))} (<code>{sid}</code>)\n"
                        f"<blockquote>{html.escape(text)}</blockquote>",
                        parse_mode="html",
                    )
                except Exception:
                    pass


# ==========================================
# 🛠️ GROUP, ADMIN & UTILITY ARSENAL
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]purge$"))
async def purge_cmd(event):
    reply = await event.get_reply_message()
    if not reply:
        return await safe_edit(event, f"❌ <b>{f_mono('REPLY TO A MESSAGE!')}</b>")
    try:
        msgs = [m.id async for m in client.iter_messages(event.chat_id, min_id=reply.id - 1)]
        await client.delete_messages(event.chat_id, msgs)
    except Exception as e:
        await safe_edit(event, f"❌ <b>{f_mono('ERROR')}:</b> <code>{html.escape(str(e))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]delme (\d+)$"))
async def delme_cmd(event):
    count = int(event.pattern_match.group(1))
    await event.delete()
    msgs = [m.id async for m in client.iter_messages(event.chat_id, from_user="me", limit=count)]
    if msgs:
        await client.delete_messages(event.chat_id, msgs)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]readall$"))
async def readall_cmd(event):
    await mafia_anim(event, "CLEARING UNREADS", delay=0.10)
    done = 0
    async for d in client.iter_dialogs():
        if d.unread_count > 0:
            try:
                await client.send_read_acknowledge(d.id)
                done += 1
            except Exception:
                pass
    await safe_edit(event, f"✅ <b>{f_serif('MARKED')} <code>{done}</code> {f_serif('CHATS READ!')}</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]tagall(?: (.+))?"))
async def tagall_cmd(event):
    raw = event.pattern_match.group(1)
    text = f"📢 <b>{html.escape(f_serif(raw))}</b>" if raw else f"📢 <b>{f_goth('ATTENTION EVERYONE!')}</b>"
    await event.delete()
    mentions = []
    try:
        async for user in client.iter_participants(event.chat_id):
            if not user.bot:
                mentions.append(f"<a href='tg://user?id={user.id}'>{html.escape(f_small(user.first_name or 'user'))}</a>")
            if len(mentions) == 5:
                await client.send_message(event.chat_id, f"{text}\n" + " ".join(mentions), parse_mode="html")
                mentions = []
                await asyncio.sleep(1.1)
        if mentions:
            await client.send_message(event.chat_id, f"{text}\n" + " ".join(mentions), parse_mode="html")
    except Exception:
        pass


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]save$"))
async def save_cmd(event):
    reply = await event.get_reply_message()
    if not reply or not reply.media:
        return await safe_edit(event, f"❌ <b>{f_mono('REPLY TO ANY MEDIA!')}</b>")
    await event.delete()
    file = None
    try:
        file = await reply.download_media()
        if file:
            await client.send_file("me", file, caption=f"🔒 <b>{BOSS_GOTH} • {f_serif('SAVED MEDIA')}</b>", parse_mode="html")
    except Exception:
        pass
    finally:
        if file and os.path.exists(file):
            os.remove(file)


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]q$"))
async def quote_cmd(event):
    reply = await event.get_reply_message()
    if not reply:
        return await safe_edit(event, f"❌ <b>{f_mono('REPLY TO A MESSAGE!')}</b>")
    await mafia_anim(event, "FORGING QUOTE", delay=0.10)
    try:
        async with client.conversation("@QuotLyBot", timeout=15) as conv:
            await reply.forward_to("@QuotLyBot")
            resp = await conv.get_response()
            if resp and resp.media:
                await client.send_file(event.chat_id, resp.media, reply_to=reply.id)
                await event.delete()
            else:
                await safe_edit(event, f"❌ <b>{f_mono('QUOTE FAILED.')}</b>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>{f_mono('ERROR')}:</b> <code>{html.escape(str(e))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]id$"))
async def id_cmd(event):
    reply = await event.get_reply_message()
    uid = reply.sender_id if reply else event.sender_id
    await safe_edit(event, f"🆔 <b>{f_serif('CHAT')}:</b> <code>{event.chat_id}</code>\n🆔 <b>{f_serif('USER')}:</b> <code>{uid}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./](info|whois)$"))
async def whois_cmd(event):
    reply = await event.get_reply_message()
    await mafia_anim(event, "DOXXING TARGET", delay=0.10)
    try:
        uid = reply.sender_id if reply else event.sender_id
        full = await client(functions.users.GetFullUserRequest(uid))
        user = full.users[0]
        fname = html.escape(f_serif(user.first_name or "N/A"))
        uname = f"@{html.escape(user.username)}" if user.username else f_mono("NONE")
        bio = html.escape(full.full_user.about or "NO BIO")
        dc_id = getattr(user.photo, "dc_id", "N/A") if user.photo else "N/A"
        caption = (
            f"╭─❍ ☠️ <b>{BOSS_GOTH} • {f_double('TARGET DOSSIER')}</b>\n"
            f"├─ <b>{f_serif('NAME')}:</b> {fname}\n"
            f"├─ <b>{f_serif('HANDLE')}:</b> {uname}\n"
            f"├─ <b>{f_serif('ID')}:</b> <code>{user.id}</code> | <b>{f_serif('DC')}:</b> <code>{dc_id}</code>\n"
            f"╰─ <b>{f_serif('COMMON GROUPS')}:</b> <code>{full.full_user.common_chats_count}</code>\n"
            f"<blockquote>{bio}</blockquote>"
        )
        photo = await client.download_profile_photo(user.id)
        if photo:
            await client.send_file(event.chat_id, photo, caption=caption, parse_mode="html")
            await event.delete()
            os.remove(photo)
        else:
            await safe_edit(event, caption)
    except Exception as e:
        await safe_edit(event, f"❌ <b>{f_mono('ERROR')}:</b> <code>{html.escape(str(e))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]tr (\w+)$"))
async def tr_cmd(event):
    lang = event.pattern_match.group(1)
    reply = await event.get_reply_message()
    if not reply or not reply.text:
        return await safe_edit(event, f"❌ <b>{f_mono('REPLY TO A TEXT MESSAGE!')}</b>")
    try:
        translated = await asyncio.to_thread(_translate_sync, reply.text, lang)
        await safe_edit(event, f"🌐 <b>{f_serif('TRANSLATED')} ({lang.upper()}):</b>\n<blockquote>{html.escape(translated)}</blockquote>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>{f_mono('ERROR')}:</b> <code>{html.escape(str(e))}</code>")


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
    await mafia_anim(event, "PURGING ZOMBIES", delay=0.10)
    removed = 0
    try:
        async for user in client.iter_participants(event.chat_id):
            if user.deleted:
                try:
                    await client.kick_participant(event.chat_id, user.id)
                    removed += 1
                except Exception:
                    pass
        await safe_edit(event, f"🧟 <b>{f_serif('PURGED')} <code>{removed}</code> {f_serif('DELETED ACCOUNTS.')}</b>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>{f_mono('ERROR')}:</b> <code>{html.escape(str(e))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./](ban|unban|mute|unmute|kick)$"))
async def admin_actions(event):
    act = event.pattern_match.group(1)
    reply = await event.get_reply_message()
    if not reply:
        return await safe_edit(event, f"❌ <b>{f_mono('REPLY TO A TARGET!')}</b>")
    try:
        if act == "ban":
            await mafia_anim(event, "EXECUTING BAN", delay=0.09)
            await client.edit_permissions(event.chat_id, reply.sender_id, view_messages=False)
            await safe_edit(event, f"☠️ <b>{f_goth('BANNED BY')} {BOSS_GOTH}!</b> 🔨")
        elif act == "unban":
            await client.edit_permissions(event.chat_id, reply.sender_id, view_messages=True)
            await safe_edit(event, f"✅ <b>{f_serif('UNBANNED BY')} {BOSS_GOTH}.</b>")
        elif act == "mute":
            await mafia_anim(event, "SILENCING TARGET", delay=0.09)
            await client.edit_permissions(event.chat_id, reply.sender_id, send_messages=False)
            await safe_edit(event, f"🔇 <b>{f_goth('MUTED BY')} {BOSS_GOTH}!</b>")
        elif act == "unmute":
            await client.edit_permissions(event.chat_id, reply.sender_id, send_messages=True)
            await safe_edit(event, f"🔊 <b>{f_serif('UNMUTED BY')} {BOSS_GOTH}.</b>")
        elif act == "kick":
            await mafia_anim(event, "KICKING TARGET", delay=0.09)
            await client.kick_participant(event.chat_id, reply.sender_id)
            await safe_edit(event, f"🥾 <b>{f_goth('KICKED BY')} {BOSS_GOTH}!</b>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>{f_mono('ERROR')}:</b> <code>{html.escape(str(e))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./](pin|unpin)$"))
async def pin_actions(event):
    act = event.pattern_match.group(1)
    reply = await event.get_reply_message()
    if not reply:
        return await safe_edit(event, f"❌ <b>{f_mono('REPLY TO A MESSAGE!')}</b>")
    try:
        if act == "pin":
            await client.pin_message(event.chat_id, reply.id)
            await safe_edit(event, f"📌 <b>{f_serif('PINNED.')}</b>")
        else:
            await client.unpin_message(event.chat_id, reply.id)
            await safe_edit(event, f"📍 <b>{f_serif('UNPINNED.')}</b>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>{f_mono('ERROR')}:</b> <code>{html.escape(str(e))}</code>")


# ==========================================
# 🎭 FUN, GAMES & IDENTITY TOOLS
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]dice$"))
async def dice_cmd(event):
    await safe_edit(event, f"🎲 <b>{BOSS_GOTH} {f_serif('ROLLED')}:</b> <code>{random.randint(1, 6)}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]flip$"))
async def flip_cmd(event):
    res = random.choice(["HEADS", "TAILS"])
    await safe_edit(event, f"🪙 <b>{f_double(res)}!</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]type (.+)"))
async def type_cmd(event):
    text = f_serif(event.pattern_match.group(1))
    out = ""
    for ch in text:
        out += ch
        await safe_edit(event, out + "▌", parse_mode=None)
        await asyncio.sleep(0.07)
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
        return await safe_edit(event, f"❌ <b>{f_mono('REPLY TO A TARGET!')}</b>")
    await mafia_anim(event, "STEALING IDENTITY", delay=0.10)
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
        await safe_edit(event, f"🎭 <b>{f_goth('IDENTITY CLONED!')}</b>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>{f_mono('ERROR')}:</b> <code>{html.escape(str(e))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]revert$"))
async def revert_cmd(event):
    if STATE["orig_profile"]:
        fn, ln = STATE["orig_profile"]
        try:
            await client(functions.account.UpdateProfileRequest(first_name=fn, last_name=ln))
            await safe_edit(event, f"✅ <b>{f_serif('ORIGINAL IDENTITY RESTORED!')}</b>")
        except Exception as e:
            await safe_edit(event, f"❌ <b>{f_mono('ERROR')}:</b> <code>{html.escape(str(e))}</code>")
    else:
        await safe_edit(event, f"❌ <b>{f_mono('NO BACKUP PROFILE FOUND.')}</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]eval (.+)"))
async def eval_cmd(event):
    try:
        res = eval(event.pattern_match.group(1))
        await safe_edit(event, f"💻 <b>{f_mono('OUTPUT')}:</b>\n<code>{html.escape(str(res)[:3500])}</code>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>{f_mono('ERROR')}:</b>\n<code>{html.escape(str(e))}</code>")


# ==========================================
# 🚀 START SYNDICATE ENGINE & AUTO-PIN GUIDE
# ==========================================
async def start_bot():
    await client.start()
    print("☠️ 𝐁𝐎𝐒𝐒 𝐊𝐑𝐈𝐒𝐇 Syndicate V9 Rocket Engine is Online!")

    guide_msg = await client.send_message(
        "me",
        f"🚀 <b>{BOSS_GOTH} {OWNER_GOTH} • {SYNDICATE} {f_mono('ONLINE!')}</b>\n"
        f"{HELP_TEXT}",
        parse_mode="html",
    )
    try:
        await client.pin_message("me", guide_msg.id)
    except Exception:
        pass

    await client.run_until_disconnected()


if __name__ == "__main__":
    client.loop.run_until_complete(start_bot())
