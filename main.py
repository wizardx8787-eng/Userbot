import os
import re
import html
import time
import glob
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
STRING_SESSION = os.environ.get("STRING_SESSION", "1BVtsOMMBu0D4bU6rwZSK9LPmLBk04dxctA6hDtpVgqoRN_5jVouOTTQRA7n-aceA8DFvphCeYvFmxv34vag3eZUSO6O3NUyjCXWVs433jYsdhQW4fHlxkCTKbmex4TsIo8ee5pJKkt212EgMBE7G3ZhqxLwsGfier4LMpBuTSDHBs0MUiXBqqEi_zFWx-zxLDXYjXkSeAt9Zfg1gnsak4ZncJfD7gVcv7KcpsJ8M3Gzzg-wJAUNF5SVZCucZSdau6yeWoL2CoQFwSrVIUyll4bxqdAilNukQyAmYx3LIaU-o0kEniXN1U4NIg7vgqNdpUQYVI5mgrhHw2JoufUxD3cijjf8fNwc=")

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
# 🔤 ROYAL SERIF FULL-CAPS FONT CONVERTER
# ==========================================
SERIF_CAPS_MAP = str.maketrans(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789",
    "𝐀𝐁𝐂𝐃𝐄𝐅𝐆𝐇𝐈𝐉𝐊𝐋𝐌𝐍𝐎𝐏𝐐𝐑𝐒𝐓𝐔𝐕𝐖𝐗𝐘𝐙𝐀𝐁𝐂𝐃𝐄𝐅𝐆𝐇𝐈𝐉𝐊𝐋𝐌𝐍𝐎𝐏𝐐𝐑𝐒𝐓𝐔𝐕𝐖𝐗𝐘𝐙𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗",
)

BOSS_TAG = "𝐁𝐎𝐒𝐒"
OWNER_NAME = "𝐊𝐑𝐈𝐒𝐇"


def fc(text: str) -> str:
    """Convert any text into royal SERIF FULL-CAPS font."""
    if not text:
        return ""
    return str(text).translate(SERIF_CAPS_MAP)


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
# 🎛️ GLOBAL TOGGLE STATES (ON / OFF)
# ==========================================
START_TIME = time.time()
SPAM_ACTIVE = False
LIVEBIO_TASK = None
ONLINE_TASK = None

STATE = {
    "autofont": False,
    "autoquote": False,
    "autospoiler": False,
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
    "msg_cache": {},        # msg_id -> (chat_id, sender_id, sender_name, text, is_private)
    "last_deleted": {},     # chat_id -> (sender_name, sender_id, text, ts)
    "deleted_dms": [],      # list of (sender_name, sender_id, text, ts) for last 24h
    "orig_profile": None,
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


async def danger_anim(event, title="EXECUTING", delay=0.12):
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
        "extractor_args": {"youtube": {"player_client": ["android", "ios", "web"]}},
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
# 📖 ROYAL SERIF HELP MENU (.help & Saved Messages)
# ==========================================
HELP_TEXT = f"""
╔══════════════════════╗
   ☠️ <b>{BOSS_TAG} • {OWNER_NAME} 𝐕𝟖</b> ☠️
╚══════════════════════╝
<i>({fc("TAP ANY COMMAND TO COPY — BOTH . AND / WORK")})</i>

<b>🌟 {fc("UNIQUE & SMART TOOLS")}</b>
• <code>.dmdel</code> — {fc("ALL DELETED DMS FROM LAST 24 HOURS")}
• <code>.snipe</code> — {fc("SHOW LAST DELETED MSG IN THIS CHAT")}
• <code>.status</code> — {fc("VIEW ALL ACTIVE ON/OFF TOGGLES")}
• <code>.timer &lt;sec&gt; &lt;msg&gt;</code> — {fc("SELF-DESTRUCTING TEXT MSG")}
• <code>.schedule &lt;min&gt; &lt;msg&gt;</code> — {fc("AUTO-SEND MSG LATER")}
• <code>.copy &lt;msg_link&gt;</code> — {fc("SAVE RESTRICTED CHANNEL POST")}
• <code>.sp on</code> | <code>.sp off</code> — {fc("AUTO SPOILER (BLUR) MODE")}
• <code>.v2a</code> — {fc("EXTRACT AUDIO FROM REPLIED VIDEO")}

<b>⚡ {fc("ULTRA-FAST SPAM & LIVE MANAGER (25X)")}</b>
• <code>.spam &lt;count&gt; &lt;text&gt;</code> — {fc("FAST SERIF CAPS SPAM")}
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

<b>👑 {fc("PREMIUM STYLE & FLEX")}</b>
• <code>.boss</code> — {fc("PREMIUM ANIMATED BOSS CARD")}
• <code>.font on</code> | <code>.font off</code> — {fc("AUTO SERIF CAPS ON ALL CHATS")}
• <code>.quote on</code> | <code>.quote off</code> — {fc("AUTO BLOCKQUOTE ON ALL CHATS")}
• <code>.online on</code> | <code>.online off</code> — {fc("24/7 ALWAYS ONLINE")}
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
    await danger_anim(event, "LOADING COMMANDS", delay=0.11)
    await safe_edit(event, HELP_TEXT)


# ==========================================
# 🌟 UNIQUE & SMART FEATURES (.status, .dmdel, .snipe, .timer, .schedule, .copy, .sp, .v2a)
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]status$"))
async def status_cmd(event):
    def _b(flag):
        return f"🟢 {fc('ON')}" if flag else f"🔴 {fc('OFF')}"

    await safe_edit(
        event,
        f"⚙️ <b>{BOSS_TAG} • {fc('LIVE TOGGLE STATUS')}</b>\n\n"
        f"<blockquote>"
        f"• <b>{fc('FONT')}:</b> {_b(STATE['autofont'])}\n"
        f"• <b>{fc('QUOTE')}:</b> {_b(STATE['autoquote'])}\n"
        f"• <b>{fc('SPOILER')}:</b> {_b(STATE['autospoiler'])}\n"
        f"• <b>{fc('ONLINE 24/7')}:</b> {_b(STATE['always_online'])}\n"
        f"• <b>{fc('AFK')}:</b> {_b(STATE['afk'])}\n"
        f"• <b>{fc('PM PERMIT')}:</b> {_b(STATE['pmpermit'])}\n"
        f"• <b>{fc('AUTO REACT')}:</b> {_b(STATE['autoreact'])}\n"
        f"• <b>{fc('DEL LOGGER')}:</b> {_b(STATE['delog'])}\n"
        f"• <b>{fc('ANTI-EDIT')}:</b> {_b(STATE['antiedit'])}\n"
        f"• <b>{fc('KW ALERT')}:</b> {_b(STATE['kwalert'])}\n"
        f"• <b>{fc('LIVE BIO')}:</b> {_b(STATE['livebio'])}"
        f"</blockquote>",
    )


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]dmdel$"))
async def dmdel_cmd(event):
    now = time.time()
    STATE["deleted_dms"] = [item for item in STATE["deleted_dms"] if now - item[3] <= 86400]
    if not STATE["deleted_dms"]:
        return await safe_edit(event, f"📭 <b>{BOSS_TAG} • {fc('NO DELETED DMS IN LAST 24 HOURS.')}</b>")

    lines = [f"🕵️ <b>{BOSS_TAG} • {fc('DELETED DMS (LAST 24H)')}</b>\n"]
    for idx, (sname, sid, txt, ts) in enumerate(STATE["deleted_dms"][-20:], 1):
        t_str = datetime.fromtimestamp(ts).strftime("%I:%M %p")
        lines.append(
            f"<b>{idx}. {html.escape(fc(sname))}</b> (<code>{sid}</code>) • <i>{t_str}</i>\n"
            f"<blockquote>{html.escape(txt[:250])}</blockquote>"
        )
    out = "\n".join(lines)
    await safe_edit(event, out[:4000])


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]snipe$"))
async def snipe_cmd(event):
    data = STATE["last_deleted"].get(event.chat_id)
    if not data:
        return await safe_edit(event, f"❌ <b>{fc('NO RECENTLY DELETED MESSAGE IN THIS CHAT.')}</b>")
    sname, sid, txt, ts = data
    t_str = datetime.fromtimestamp(ts).strftime("%I:%M:%S %p")
    await safe_edit(
        event,
        f"🎯 <b>{BOSS_TAG} • {fc('SNIPED DELETED MESSAGE')}</b>\n"
        f"• <b>{fc('FROM')}:</b> {html.escape(fc(sname))} (<code>{sid}</code>)\n"
        f"• <b>{fc('TIME')}:</b> <code>{t_str}</code>\n"
        f"<blockquote>{html.escape(txt[:3000])}</blockquote>",
    )


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]timer (\d+) (.+)"))
async def timer_cmd(event):
    secs = int(event.pattern_match.group(1))
    msg = fc(event.pattern_match.group(2))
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
    msg = fc(event.pattern_match.group(2))
    await safe_edit(event, f"🕒 <b>{fc('MESSAGE SCHEDULED FOR')} <code>{mins}M</code>!</b>")
    await asyncio.sleep(1.5)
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
    await danger_anim(event, "EXTRACTING POST", delay=0.11)
    try:
        m_priv = re.match(r"https?://t\.me/c/(\d+)/(\d+)", link)
        m_pub = re.match(r"https?://t\.me/([A-Za-z0-9_]+)/(\d+)", link)
        if m_priv:
            chat_id = int(f"-100{m_priv.group(1)}")
            msg_id = int(m_priv.group(2))
        elif m_pub:
            chat_id = m_pub.group(1)
            msg_id = int(m_pub.group(2))
        else:
            return await safe_edit(event, f"❌ <b>{fc('INVALID TELEGRAM MESSAGE LINK!')}</b>")

        msg = await client.get_messages(chat_id, ids=msg_id)
        if not msg:
            return await safe_edit(event, f"❌ <b>{fc('MESSAGE NOT FOUND OR NO ACCESS!')}</b>")

        if msg.media:
            file = await msg.download_media()
            if file:
                try:
                    cap = msg.text or f"🔒 <b>{BOSS_TAG} • {fc('COPIED MEDIA')}</b>"
                    await client.send_file("me", file, caption=cap, parse_mode="html")
                finally:
                    if os.path.exists(file):
                        os.remove(file)
        elif msg.text:
            await client.send_message("me", msg.text)

        await safe_edit(event, f"✅ <b>{fc('SAVED TO SAVED MESSAGES!')}</b>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>{fc('COPY ERROR')}:</b> <code>{html.escape(fc(str(e)[:250]))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]v2a$"))
async def v2a_cmd(event):
    reply = await event.get_reply_message()
    if not reply or not reply.media:
        return await safe_edit(event, f"❌ <b>{fc('REPLY TO A VIDEO WITH .v2a!')}</b>")
    await danger_anim(event, "EXTRACTING AUDIO", delay=0.11)
    vid_path = None
    aud_path = f"v2a_{event.chat_id}_{event.id}.mp3"
    try:
        vid_path = await reply.download_media()
        if not vid_path:
            return await safe_edit(event, f"❌ <b>{fc('COULD NOT DOWNLOAD VIDEO!')}</b>")
        proc = await asyncio.create_subprocess_exec(
            "ffmpeg", "-y", "-i", vid_path, "-vn", "-ab", "192k", aud_path,
            stdout=asyncio.subprocess.DEVNULL,
            stderr=asyncio.subprocess.DEVNULL,
        )
        await proc.communicate()
        if proc.returncode != 0 or not os.path.exists(aud_path):
            return await safe_edit(event, f"❌ <b>{fc('FFMPEG FAILED OR NOT INSTALLED!')}</b>")
        await client.send_file(
            event.chat_id,
            aud_path,
            caption=f"🎧 <b>{BOSS_TAG} • {fc('EXTRACTED AUDIO')}</b>",
            parse_mode="html",
            reply_to=reply.id,
        )
        await event.delete()
    except FileNotFoundError:
        await safe_edit(event, f"❌ <b>{fc('FFMPEG NOT FOUND ON SERVER!')}</b>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>{fc('V2A ERROR')}:</b> <code>{html.escape(fc(str(e)[:200]))}</code>")
    finally:
        for p in (vid_path, aud_path):
            if p and os.path.exists(p):
                try:
                    os.remove(p)
                except Exception:
                    pass


# ==========================================
# ✨ AUTO SERIF CAPS (.font), QUOTE (.quote) & SPOILER (.sp)
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]font (on|off)$"))
async def font_toggle(event):
    STATE["autofont"] = event.pattern_match.group(1) == "on"
    status = fc("ON") + " 🟢" if STATE["autofont"] else fc("OFF") + " 🔴"
    await safe_edit(event, f"🔤 <b>{fc('AUTO SERIF CAPS FONT')}:</b> <code>{status}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]quote (on|off)$"))
async def quote_toggle(event):
    STATE["autoquote"] = event.pattern_match.group(1) == "on"
    status = fc("ON") + " 🟢" if STATE["autoquote"] else fc("OFF") + " 🔴"
    await safe_edit(event, f"💬 <b>{fc('AUTO BLOCKQUOTE MODE')}:</b> <code>{status}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]sp (on|off)$"))
async def spoiler_toggle(event):
    STATE["autospoiler"] = event.pattern_match.group(1) == "on"
    status = fc("ON") + " 🟢" if STATE["autospoiler"] else fc("OFF") + " 🔴"
    await safe_edit(event, f"🕶️ <b>{fc('AUTO SPOILER MODE')}:</b> <code>{status}</code>")


@client.on(events.NewMessage(outgoing=True))
async def auto_style_handler(event):
    if not (STATE["autofont"] or STATE["autoquote"] or STATE["autospoiler"]):
        return
    if not event.raw_text:
        return
    txt = event.raw_text
    if txt.startswith((".", "/")):
        return
    styled = fc(txt) if STATE["autofont"] else txt
    safe_txt = html.escape(styled)
    if STATE["autospoiler"]:
        safe_txt = f"<tg-spoiler>{safe_txt}</tg-spoiler>"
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
        f"   👑 <b>{BOSS_TAG} {fc('PREMIUM EDITION')}</b> 👑\n"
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
    await danger_anim(event, "SCANNING ACCOUNT", delay=0.11)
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
    await danger_anim(event, "SYSTEM CHECK", delay=0.11)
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

    await danger_anim(event, "DOWNLOADING VIDEO", delay=0.11)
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
    await danger_anim(event, "SEARCHING SONG", delay=0.11)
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
    await danger_anim(event, "GENERATING QR", delay=0.11)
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


@client.on(events.NewMessage(outgoing=True, pattern=r"^[./]addrad\s+([\s\S]+)"))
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
    await danger_anim(event, "BROADCASTING", delay=0.11)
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
# 📥 INCOMING, DELETED (.dmdel/.snipe/.delog) & EDITED HANDLERS
# ==========================================
@client.on(events.NewMessage(incoming=True))
async def incoming_handler(event):
    # Always cache incoming messages for .dmdel (24h DM vault), .snipe, .delog & .antiedit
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
    if not event.text:
        return
    old_data = STATE["msg_cache"].get(event.id)
    if old_data:
        cid, sender_id, sname, old_text, is_priv = old_data
        if old_text != event.text:
            STATE["msg_cache"][event.id] = (cid, sender_id, sname, event.text, is_priv)
            if STATE["antiedit"]:
                try:
                    await client.send_message(
                        "me",
                        f"📝 <b>{fc('EDITED MESSAGE DETECTED')}</b>\n"
                        f"• <b>{fc('FROM')}:</b> {html.escape(fc(sname))} (<code>{sender_id}</code>)\n"
                        f"• <b>{fc('OLD')}:</b> {html.escape(fc(old_text))}\n"
                        f"• <b>{fc('NEW')}:</b> {html.escape(fc(event.text))}",
                        parse_mode="html",
                    )
                except Exception:
                    pass


@client.on(events.MessageDeleted())
async def deleted_handler(event):
    now = time.time()
    for msg_id in event.deleted_ids:
        if msg_id in STATE["msg_cache"]:
            cid, sender_id, sname, text, is_priv = STATE["msg_cache"].pop(msg_id)

            # Save for .snipe
            STATE["last_deleted"][cid] = (sname, sender_id, text, now)

            # Save for 24h .dmdel vault
            if is_priv:
                STATE["deleted_dms"].append((sname, sender_id, text, now))
                STATE["deleted_dms"] = [i for i in STATE["deleted_dms"] if now - i[3] <= 86400]

            # Forward to Saved Messages if .delog is ON
            if STATE["delog"]:
                try:
                    await client.send_message(
                        "me",
                        f"🗑️ <b>{fc('DELETED MESSAGE')}</b>\n"
                        f"• <b>{fc('FROM')}:</b> {html.escape(fc(sname))} (<code>{sender_id}</code>)\n"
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
    await danger_anim(event, "MARKING ALL READ", delay=0.11)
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
    await danger_anim(event, "CREATING QUOTE", delay=0.11)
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
    await danger_anim(event, "SCANNING TARGET", delay=0.11)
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
    await danger_anim(event, "CLEANING ZOMBIES", delay=0.11)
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
    await danger_anim(event, "EXECUTING BAN", delay=0.1)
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
    await danger_anim(event, "SILENCING TARGET", delay=0.1)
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
    await danger_anim(event, "CLONING IDENTITY", delay=0.11)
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
    print("☠️ 𝐁𝐎𝐒𝐒 KRISH Userbot V8 Lightweight is Online!")

    guide_msg = await client.send_message(
        "me",
        f"🚀 <b>{BOSS_TAG} • {OWNER_NAME} {fc('USERBOT V8 STARTED!')}</b>\n"
        f"{HELP_TEXT}\n"
        f"<b>📌 {fc('QUICK EXAMPLES')}:</b>\n"
        f"• <code>.dmdel</code> — {fc('ALL DELETED DMS FROM LAST 24 HOURS')}\n"
        f"• <code>.snipe</code> — {fc('CATCH LAST DELETED MSG IN ANY CHAT')}\n"
        f"• <code>.status</code> — {fc('CHECK ALL ON/OFF TOGGLES')}\n"
        f"• <code>.timer 10 secret</code> — {fc('AUTO-DELETES AFTER 10 SEC')}\n"
        f"• <code>.boss</code> — {fc('ANIMATED BOSS FLEX CARD')}\n"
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
