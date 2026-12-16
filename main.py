import os
import html
import time
import glob
import random
import asyncio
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
# 🔤 SMALL-CAPS FONT CONVERTER (EVERYWHERE)
# ==========================================
SMALL_CAPS_MAP = str.maketrans(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘǫʀꜱᴛᴜᴠᴡxʏᴢᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘǫʀꜱᴛᴜᴠᴡxʏᴢ",
)


def sc(text: str) -> str:
    """Convert any English text into stylish Small-Caps font."""
    if not text:
        return ""
    return str(text).translate(SMALL_CAPS_MAP)


# ==========================================
# ⚡ ULTRA-FAST SPAM SETTINGS
# ==========================================
SPAM_BATCH_SIZE = 25  # Sends 25 messages/stickers at once per burst

# ==========================================
# 📝 CUSTOM .RAD (RAID) TEXT LIST
# Put your custom texts here (automatically sent in Small-Caps)
# ==========================================
RAD_MESSAGES = [
    "Put your first custom text here...",
    "Put your second custom text here...",
    "Put your third custom text here...",
    "Put your fourth custom text here...",
]

# ==========================================
# 🎨 CUSTOM STICKERS LIST (Saved Messages IDs)
# Send stickers to Saved Messages, reply with .getstk, and paste IDs here
# ==========================================
CUSTOM_STICKERS = [19512, 19511, 19510, 19508, 19507, 19506, 19504, 19652, 19651, 19649, 19648, 19648, 19647, 19646, 19645, 19644, 19643, 19504, 19506, 19507, 19511, 19649
    # Example: 1024, 1025, 1026
]

# ==========================================
# 🎛️ GLOBAL TOGGLE STATES (ON / OFF)
# ==========================================
START_TIME = time.time()
SPAM_ACTIVE = False
LIVEBIO_TASK = None

STATE = {
    "afk": False,
    "afk_reason": "ʙᴜꜱʏ ʀɪɢʜᴛ ɴᴏᴡ",
    "afk_time": 0.0,
    "afk_notified": {},
    "pmpermit": False,
    "approved_users": set(),
    "pm_warns": {},
    "replyraid_users": set(),
    "autoreact": False,
    "autoreact_emoji": "🔥",
    "delog": False,
    "kwalert": False,
    "keywords": set(),
    "livebio": False,
    "autofwd_chats": set(),
    "filters": {},
    "msg_cache": {},
    "orig_profile": None,
}


# ==========================================
# 🛡️ SAFE HELPER FUNCTIONS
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


def _download_media_sync(url, out_prefix):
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


def _translate_sync(text, lang):
    return GoogleTranslator(source="auto", target=lang).translate(text)


def _tts_sync(text, filename):
    tts = gTTS(text=text, lang="en")
    tts.save(filename)


# ==========================================
# 📖 STYLISH ENGLISH HELP MENU (.help & Saved Messages)
# ==========================================
HELP_TEXT = """
✦ <b>ʙᴏꜱꜱ ᴜꜱᴇʀʙᴏᴛ ᴄᴏᴍᴍᴀɴᴅ ᴄᴇɴᴛᴇʀ</b> ✦
<i>(ᴛᴀᴘ ᴀɴʏ ᴄᴏᴍᴍᴀɴᴅ ᴛᴏ ᴄᴏᴘʏ)</i>

<b>⚡ ᴜʟᴛʀᴀ-ꜰᴀꜱᴛ ꜱᴘᴀᴍ &amp; ʙᴜʟᴋ (25x ʙᴜʀꜱᴛ)</b>
• <code>.spam &lt;count&gt; &lt;text&gt;</code> — ᴜʟᴛʀᴀ-ꜰᴀꜱᴛ ꜱᴘᴀᴍ ɪɴ ꜱᴍᴀʟʟ-ᴄᴀᴘꜱ
• <code>.delayspam &lt;sec&gt; &lt;count&gt; &lt;text&gt;</code> — ꜱᴘᴀᴍ ᴡɪᴛʜ ᴛɪᴍᴇ ᴅᴇʟᴀʏ
• <code>.rad &lt;count&gt;</code> — ᴜʟᴛʀᴀ-ꜰᴀꜱᴛ ꜱᴘᴀᴍ ꜰʀᴏᴍ ᴄᴜꜱᴛᴏᴍ ᴛᴇxᴛ ʟɪꜱᴛ
• <code>.stkspam &lt;count&gt;</code> — ᴜʟᴛʀᴀ-ꜰᴀꜱᴛ ᴄᴜꜱᴛᴏᴍ ꜱᴛɪᴄᴋᴇʀ ꜱᴘᴀᴍ
• <code>.dmspam &lt;@user&gt; &lt;count&gt; &lt;text&gt;</code> — ᴜʟᴛʀᴀ-ꜰᴀꜱᴛ ᴅᴍ ꜱᴘᴀᴍ
• <code>.gcast &lt;text&gt;</code> — ʙʀᴏᴀᴅᴄᴀꜱᴛ ᴛᴏ ᴀʟʟ ɢʀᴏᴜᴘꜱ
• <code>.replyraid on</code> | <code>.replyraid off</code> — ᴀᴜᴛᴏ ʀᴇᴘʟʏ ʀᴀɪᴅ ᴏɴ ᴜꜱᴇʀ
• <code>.stop</code> — ꜱᴛᴏᴘ ᴀʟʟ ʀᴜɴɴɪɴɢ ꜱᴘᴀᴍꜱ ɪɴꜱᴛᴀɴᴛʟʏ

<b>📥 ᴍᴇᴅɪᴀ &amp; ᴅᴏᴡɴʟᴏᴀᴅᴇʀ</b>
• <code>.dl &lt;link&gt;</code> — ᴅᴏᴡɴʟᴏᴀᴅ ᴠɪᴅᴇᴏ ꜰʀᴏᴍ ɪɢ/ʏᴛ/x/ꜰʙ
• <code>.save</code> — ꜱᴀᴠᴇ ᴛɪᴍᴇʀ ᴘʜᴏᴛᴏ/ᴠɪᴅᴇᴏ ᴛᴏ ꜱᴀᴠᴇᴅ ᴍᴇꜱꜱᴀɢᴇꜱ
• <code>.getstk</code> — ɢᴇᴛ ꜱᴛɪᴄᴋᴇʀ ɪᴅ (ʀᴇᴘʟʏ ɪɴ ꜱᴀᴠᴇᴅ ᴍᴇꜱꜱᴀɢᴇꜱ)
• <code>.q</code> — ᴛᴜʀɴ ʀᴇᴘʟɪᴇᴅ ᴍᴇꜱꜱᴀɢᴇ ɪɴᴛᴏ ǫᴜᴏᴛᴇ ꜱᴛɪᴄᴋᴇʀ
• <code>.tts &lt;text&gt;</code> — ᴄᴏɴᴠᴇʀᴛ ᴛᴇxᴛ ᴛᴏ ᴠᴏɪᴄᴇ ɴᴏᴛᴇ

<b>❤️ ʟᴏᴠᴇ &amp; ᴀɴɪᴍᴀᴛɪᴏɴꜱ</b>
• <code>.love</code> — ʜᴇᴀʀᴛ ᴇᴍᴏᴊɪ + ɪ ʟᴏᴠᴇ ʏᴏᴜ ᴀɴɪᴍᴀᴛɪᴏɴ
• <code>.hug</code> — ᴄᴜᴛᴇ ʜᴜɢ ᴀɴɪᴍᴀᴛɪᴏɴ
• <code>.heart</code> — ᴄᴏʟᴏʀꜰᴜʟ ʜᴇᴀʀᴛʙᴇᴀᴛ ᴀɴɪᴍᴀᴛɪᴏɴ
• <code>.kiss</code> — ꜰʟʏɪɴɢ ᴋɪꜱꜱ ᴀɴɪᴍᴀᴛɪᴏɴ
• <code>.type &lt;text&gt;</code> — ᴛʏᴘɪɴɢ ᴇꜰꜰᴇᴄᴛ ᴀɴɪᴍᴀᴛɪᴏɴ
• <code>.hack</code> — ꜰᴀᴋᴇ ʜᴀᴄᴋɪɴɢ ᴘʀᴏɢʀᴇꜱꜱ ᴀɴɪᴍᴀᴛɪᴏɴ

<b>🤖 ᴀᴜᴛᴏᴍᴀᴛɪᴏɴ (ᴏɴ / ᴏꜰꜰ)</b>
• <code>.afk on &lt;reason&gt;</code> | <code>.afk off</code> — ʙᴏꜱꜱ ᴀꜰᴋ ᴀᴜᴛᴏ-ʀᴇᴘʟʏ
• <code>.pmpermit on</code> | <code>.pmpermit off</code> | <code>.approve</code> — ᴅᴍ ɢᴜᴀʀᴅ
• <code>.autoreact on &lt;emoji&gt;</code> | <code>.autoreact off</code> — ᴀᴜᴛᴏ ʀᴇᴀᴄᴛ
• <code>.delog on</code> | <code>.delog off</code> — ᴅᴇʟᴇᴛᴇᴅ ᴍᴇꜱꜱᴀɢᴇ ʟᴏɢɢᴇʀ
• <code>.kwalert on &lt;word&gt;</code> | <code>.kwalert off</code> — ᴋᴇʏᴡᴏʀᴅ ᴀʟᴇʀᴛ
• <code>.autofwd on</code> | <code>.autofwd off</code> — ᴀᴜᴛᴏ ꜰᴏʀᴡᴀʀᴅ ᴛᴏ ꜱᴀᴠᴇᴅ
• <code>.livebio on</code> | <code>.livebio off</code> — ʟɪᴠᴇ ᴄʟᴏᴄᴋ ʙɪᴏ
• <code>.filter &lt;word&gt; &lt;reply&gt;</code> | <code>.delfilter &lt;word&gt;</code> — ᴀᴜᴛᴏ ꜰɪʟᴛᴇʀ

<b>🛠️ ɢʀᴏᴜᴘ &amp; ᴜᴛɪʟɪᴛʏ</b>
• <code>.ping</code> | <code>.alive</code> — ᴄʜᴇᴄᴋ ꜱᴘᴇᴇᴅ &amp; ᴜᴘᴛɪᴍᴇ
• <code>.purge</code> — ᴅᴇʟᴇᴛᴇ ᴀʟʟ ᴍᴇꜱꜱᴀɢᴇꜱ ʙᴇʟᴏᴡ ʀᴇᴘʟʏ
• <code>.tagall &lt;msg&gt;</code> — ᴍᴇɴᴛɪᴏɴ ᴇᴠᴇʀʏᴏɴᴇ ɪɴ ɢʀᴏᴜᴘ
• <code>.info</code> | <code>.id</code> — ɢᴇᴛ ᴜꜱᴇʀ &amp; ᴄʜᴀᴛ ɪᴅ/ɪɴꜰᴏ
• <code>.tr &lt;lang&gt;</code> — ᴛʀᴀɴꜱʟᴀᴛᴇ ʀᴇᴘʟɪᴇᴅ ᴍᴇꜱꜱᴀɢᴇ (ᴇx: .tr en)
• <code>.zombies</code> — ʀᴇᴍᴏᴠᴇ ᴅᴇʟᴇᴛᴇᴅ ᴀᴄᴄᴏᴜɴᴛꜱ
• <code>.ban</code> | <code>.unban</code> | <code>.mute</code> | <code>.unmute</code> | <code>.pin</code> — ᴀᴅᴍɪɴ ᴛᴏᴏʟꜱ

<b>🎭 ꜰᴜɴ &amp; ꜰʟᴇx</b>
• <code>.mock</code> — ᴍᴏᴄᴋɪɴɢ ᴛᴇxᴛ ʀᴇᴘʟʏ
• <code>.fake typing</code> | <code>voice</code> | <code>game</code> — ꜰᴀᴋᴇ ᴄʜᴀᴛ ᴀᴄᴛɪᴏɴ
• <code>.clone</code> | <code>.revert</code> — ᴄʟᴏɴᴇ ᴏʀ ʀᴇꜱᴛᴏʀᴇ ᴘʀᴏꜰɪʟᴇ
• <code>.eval &lt;code&gt;</code> — ʀᴜɴ ʟɪᴠᴇ ᴘʏᴛʜᴏɴ ᴄᴏᴅᴇ
"""


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.help$"))
async def help_cmd(event):
    await safe_edit(event, HELP_TEXT)


# ==========================================
# ⚡ PING & ALIVE
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^\.ping$"))
async def ping_cmd(event):
    start = time.perf_counter()
    await safe_edit(event, "⚡ <b>ᴘɪɴɢɪɴɢ...</b>")
    ms = round((time.perf_counter() - start) * 1000, 2)
    await safe_edit(event, f"⚡ <b>ᴘᴏɴɢ!</b> <code>{ms}ᴍꜱ</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.alive$"))
async def alive_cmd(event):
    uptime = int(time.time() - START_TIME)
    hrs, rem = divmod(uptime, 3600)
    mins, secs = divmod(rem, 60)
    frames = [
        "⚡ <b>ᴄʜᴇᴄᴋɪɴɢ ꜱʏꜱᴛᴇᴍ...</b> [██░░░░░░░░]",
        "⚡ <b>ᴄʜᴇᴄᴋɪɴɢ ꜱʏꜱᴛᴇᴍ...</b> [██████░░░░]",
        "⚡ <b>ᴄʜᴇᴄᴋɪɴɢ ꜱʏꜱᴛᴇᴍ...</b> [██████████]",
    ]
    for f in frames:
        await safe_edit(event, f)
        await asyncio.sleep(0.22)
    await safe_edit(
        event,
        f"✦ <b>ʙᴏꜱꜱ ᴜꜱᴇʀʙᴏᴛ ɪꜱ ᴀʟɪᴠᴇ</b> ✦\n\n"
        f"• <b>ᴜᴘᴛɪᴍᴇ:</b> <code>{hrs}ʜ {mins}ᴍ {secs}ꜱ</code>\n"
        f"• <b>ꜱᴛᴀᴛᴜꜱ:</b> <code>ᴜʟᴛʀᴀ-ꜰᴀꜱᴛ ᴏɴʟɪɴᴇ ⚡</code>\n"
        f"• <b>ʜᴇʟᴘ:</b> <code>.help</code>",
    )


# ==========================================
# 📥 MULTI-PLATFORM VIDEO DOWNLOADER (.dl)
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^\.dl(?:\s+(.+))?$"))
async def dl_cmd(event):
    url = event.pattern_match.group(1)
    if not url:
        reply = await event.get_reply_message()
        if reply and reply.text:
            url = reply.text.strip()
    if not url or not url.startswith(("http://", "https://")):
        return await safe_edit(event, "❌ <b>ᴘʟᴇᴀꜱᴇ ᴘʀᴏᴠɪᴅᴇ ᴀ ᴠᴀʟɪᴅ ʟɪɴᴋ!</b> <code>.dl https://...</code>")

    await safe_edit(event, "📥 <b>ᴅᴏᴡɴʟᴏᴀᴅɪɴɢ ᴍᴇᴅɪᴀ...</b> ⏳")
    out_prefix = f"dl_{event.chat_id}_{event.id}"
    filepath = None
    try:
        filepath, title = await asyncio.to_thread(_download_media_sync, url.strip(), out_prefix)
        if not filepath or not os.path.exists(filepath):
            return await safe_edit(event, "❌ <b>ᴅᴏᴡɴʟᴏᴀᴅ ꜰᴀɪʟᴇᴅ! ᴄʜᴇᴄᴋ ʟɪɴᴋ.</b>")

        await safe_edit(event, "📤 <b>ᴜᴘʟᴏᴀᴅɪɴɢ ᴛᴏ ᴛᴇʟᴇɢʀᴀᴍ...</b> ⚡")
        safe_title = html.escape(sc(str(title)[:200]))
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
        await safe_edit(event, f"❌ <b>ᴅᴏᴡɴʟᴏᴀᴅ ᴇʀʀᴏʀ:</b>\n<code>{html.escape(sc(str(e)[:300]))}</code>")
    finally:
        for f in glob.glob(f"{out_prefix}.*"):
            try:
                os.remove(f)
            except Exception:
                pass


# ==========================================
# ❤️ LOVE, HUG, HEART, KISS & HACK ANIMATIONS
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^\.love$"))
async def love_cmd(event):
    heart_frames = [
        "🤍🤍🤍🤍🤍🤍🤍\n🤍🤍🤍🤍🤍🤍🤍\n🤍🤍🤍❤️🤍🤍🤍\n🤍🤍🤍🤍🤍🤍🤍\n🤍🤍🤍🤍🤍🤍🤍",
        "🤍🤍🤍🤍🤍🤍🤍\n🤍❤️🤍🤍🤍❤️🤍\n🤍🤍❤️❤️❤️🤍🤍\n🤍🤍🤍❤️🤍🤍🤍\n🤍🤍🤍🤍🤍🤍🤍",
        "🤍❤️❤️🤍❤️❤️🤍\n❤️❤️❤️❤️❤️❤️❤️\n❤️❤️❤️❤️❤️❤️❤️\n🤍❤️❤️❤️❤️❤️🤍\n🤍🤍❤️❤️❤️🤍🤍\n🤍🤍🤍❤️🤍🤍🤍",
        "🤍💖💖🤍💖💖🤍\n💖💖💖💖💖💖💖\n💖💖💖💖💖💖💖\n🤍💖💖💖💖💖🤍\n🤍🤍💖💖💖🤍🤍\n🤍🤍🤍💖🤍🤍🤍",
        "🤍❤️❤️🤍❤️❤️🤍\n❤️❤️❤️❤️❤️❤️❤️\n❤️❤️❤️❤️❤️❤️❤️\n🤍❤️❤️❤️❤️❤️🤍\n🤍🤍❤️❤️❤️🤍🤍\n🤍🤍🤍❤️🤍🤍🤍\n\n✨ <b>ɪ  ʟ ᴏ ᴠ ᴇ  ʏ ᴏ ᴜ</b>  ❤️✨",
    ]
    for frame in heart_frames:
        await safe_edit(event, frame)
        await asyncio.sleep(0.55)


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.hug$"))
async def hug_cmd(event):
    hug_frames = [
        "🏃‍♂️ 💨 💨 💨        🧍‍♀️",
        "      🏃‍♂️ 💨 💨    🧍‍♀️",
        "            🏃‍♂️ 💨 🧍‍♀️",
        "               🫂✨",
        "         💖 🫂 💖\n\n✨ <b>ꜱᴇɴᴅɪɴɢ ʏᴏᴜ ᴀ ʙɪɢ ᴡᴀʀᴍ ʜᴜɢ!</b> 🫂❤️",
    ]
    for frame in hug_frames:
        await safe_edit(event, frame)
        await asyncio.sleep(0.5)


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.heart$"))
async def heart_cmd(event):
    hearts = ["❤️", "🧡", "💛", "💚", "💙", "💜", "💖", "💝", "❤️‍🔥"]
    for h in hearts:
        await safe_edit(event, f"{h * 3}\n{h} <b>ꜰᴏʀ ʏᴏᴜ</b> {h}\n{h * 3}")
        await asyncio.sleep(0.35)


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.kiss$"))
async def kiss_cmd(event):
    kiss_frames = [
        "😘            😊",
        "😘 💋         😊",
        "😘     💋     😊",
        "😘         💋 😊",
        "😘           😍💖\n\n💋 <b>ᴍᴡᴀᴀᴀʜʜʜ!</b> ❤️✨",
    ]
    for frame in kiss_frames:
        await safe_edit(event, frame)
        await asyncio.sleep(0.45)


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.hack$"))
async def hack_cmd(event):
    steps = [
        "💻 <b>ɪɴɪᴛɪᴀʟɪᴢɪɴɢ ʜᴀᴄᴋ...</b> [██░░░░░░░░] 20%",
        "🔓 <b>ʙʏᴘᴀꜱꜱɪɴɢ ꜰɪʀᴇᴡᴀʟʟ...</b> [█████░░░░░] 50%",
        "📡 <b>ᴇxᴛʀᴀᴄᴛɪɴɢ ᴅᴀᴛᴀ...</b> [████████░░] 80%",
        "✅ <b>ꜱʏꜱᴛᴇᴍ ʜᴀᴄᴋᴇᴅ ꜱᴜᴄᴄᴇꜱꜱꜰᴜʟʟʏ!</b> [██████████] 100% ⚡",
    ]
    for s in steps:
        await safe_edit(event, s)
        await asyncio.sleep(0.6)


# ==========================================
# 🔥 ULTRA-FAST BURST SPAM (25x CONCURRENT + SMALL CAPS)
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^\.stop$"))
async def stop_cmd(event):
    global SPAM_ACTIVE
    SPAM_ACTIVE = False
    await safe_edit(event, "🛑 <b>ᴀʟʟ ꜱᴘᴀᴍ ᴛᴀꜱᴋꜱ ꜱᴛᴏᴘᴘᴇᴅ.</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.spam (\d+) (.+)"))
async def spam_cmd(event):
    count = int(event.pattern_match.group(1))
    text = sc(event.pattern_match.group(2))
    reply_to = event.reply_to_msg_id
    await event.delete()
    await ultra_fast_burst(
        count,
        lambda: client.send_message(event.chat_id, text, reply_to=reply_to),
    )


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.delayspam ([\d\.]+) (\d+) (.+)"))
async def delayspam_cmd(event):
    global SPAM_ACTIVE
    delay = float(event.pattern_match.group(1))
    count = int(event.pattern_match.group(2))
    text = sc(event.pattern_match.group(3))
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


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.rad (\d+)$"))
async def rad_cmd(event):
    count = int(event.pattern_match.group(1))
    if not RAD_MESSAGES:
        return await safe_edit(event, "❌ <b>ʀᴀᴅ_ᴍᴇꜱꜱᴀɢᴇꜱ ʟɪꜱᴛ ɪꜱ ᴇᴍᴘᴛʏ!</b>")
    reply_to = event.reply_to_msg_id
    await event.delete()
    await ultra_fast_burst(
        count,
        lambda: client.send_message(event.chat_id, sc(random.choice(RAD_MESSAGES)), reply_to=reply_to),
    )


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.getstk$"))
async def getstk_cmd(event):
    reply = await event.get_reply_message()
    if not reply or not reply.sticker:
        return await safe_edit(event, "❌ <b>ʀᴇᴘʟʏ ᴛᴏ ᴀ ꜱᴛɪᴄᴋᴇʀ ᴡɪᴛʜ .getstk!</b>")
    await safe_edit(
        event,
        f"✅ <b>ꜱᴛɪᴄᴋᴇʀ ɪᴅ:</b> <code>{reply.id}</code>\n"
        f"<i>(ʀᴜɴ ᴛʜɪꜱ ɪɴ ꜱᴀᴠᴇᴅ ᴍᴇꜱꜱᴀɢᴇꜱ &amp; ᴀᴅᴅ ɪᴅ ᴛᴏ ᴄᴜꜱᴛᴏᴍ_ꜱᴛɪᴄᴋᴇʀꜱ)</i>",
    )


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.stkspam (\d+)$"))
async def stkspam_cmd(event):
    count = int(event.pattern_match.group(1))
    if not CUSTOM_STICKERS:
        return await safe_edit(event, "❌ <b>ᴄᴜꜱᴛᴏᴍ_ꜱᴛɪᴄᴋᴇʀꜱ ʟɪꜱᴛ ɪꜱ ᴇᴍᴘᴛʏ!</b>")
    reply_to = event.reply_to_msg_id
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


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.dmspam (\S+) (\d+) (.+)"))
async def dmspam_cmd(event):
    target = event.pattern_match.group(1)
    count = int(event.pattern_match.group(2))
    text = sc(event.pattern_match.group(3))
    await safe_edit(event, f"🚀 <b>ᴜʟᴛʀᴀ-ꜰᴀꜱᴛ ᴅᴍ ꜱᴘᴀᴍ ꜱᴛᴀʀᴛᴇᴅ ᴏɴ</b> <code>{html.escape(target)}</code>")
    await ultra_fast_burst(
        count,
        lambda: client.send_message(target, text),
    )


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.gcast (.+)"))
async def gcast_cmd(event):
    text = sc(event.pattern_match.group(1))
    await safe_edit(event, "📢 <b>ʙʀᴏᴀᴅᴄᴀꜱᴛɪɴɢ ᴛᴏ ᴀʟʟ ɢʀᴏᴜᴘꜱ...</b>")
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
    await safe_edit(event, f"✅ <b>ʙʀᴏᴀᴅᴄᴀꜱᴛ ᴅᴏɴᴇ!</b> ꜱᴇɴᴛ ᴛᴏ <code>{sent}</code> ɢʀᴏᴜᴘꜱ.")


# ==========================================
# 🎯 REPLY RAID (ON / OFF)
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^\.replyraid (on|off)$"))
async def replyraid_toggle(event):
    mode = event.pattern_match.group(1)
    reply = await event.get_reply_message()
    if not reply:
        return await safe_edit(event, "❌ <b>ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴜꜱᴇʀ ᴍᴇꜱꜱᴀɢᴇ!</b>")
    uid = reply.sender_id
    if mode == "on":
        STATE["replyraid_users"].add(uid)
        await safe_edit(event, f"🔥 <b>ʀᴇᴘʟʏ ʀᴀɪᴅ ᴏɴ</b> ꜰᴏʀ <code>{uid}</code>")
    else:
        STATE["replyraid_users"].discard(uid)
        await safe_edit(event, f"✅ <b>ʀᴇᴘʟʏ ʀᴀɪᴅ ᴏꜰꜰ</b> ꜰᴏʀ <code>{uid}</code>")


# ==========================================
# 🤖 AUTOMATION TOGGLES (ALL ON / OFF + BOSS AFK)
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^\.afk (on|off)(?: (.+))?"))
async def afk_toggle(event):
    mode = event.pattern_match.group(1)
    raw_reason = event.pattern_match.group(2) or "ʙᴜꜱʏ ʀɪɢʜᴛ ɴᴏᴡ"
    reason_sc = sc(raw_reason)
    if mode == "on":
        STATE["afk"] = True
        STATE["afk_reason"] = reason_sc
        STATE["afk_time"] = time.time()
        STATE["afk_notified"].clear()
        await safe_edit(
            event,
            f"🌙 <b>ʙᴏꜱꜱ ᴀꜰᴋ ᴍᴏᴅᴇ ᴏɴ</b>\n"
            f"<b>ꜱᴛᴀᴛᴜꜱ:</b> <code>ʙᴏꜱꜱ {html.escape(reason_sc)}</code>",
        )
    else:
        STATE["afk"] = False
        STATE["afk_notified"].clear()
        await safe_edit(event, "☀️ <b>ʙᴏꜱꜱ ɪꜱ ʙᴀᴄᴋ ᴏɴʟɪɴᴇ! (ᴀꜰᴋ ᴏꜰꜰ)</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.pmpermit (on|off)$"))
async def pmpermit_toggle(event):
    STATE["pmpermit"] = event.pattern_match.group(1) == "on"
    status = "ᴏɴ 🟢" if STATE["pmpermit"] else "ᴏꜰꜰ 🔴"
    await safe_edit(event, f"🛡️ <b>ᴘᴍ ᴘᴇʀᴍɪᴛ:</b> <code>{status}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.approve$"))
async def approve_cmd(event):
    if event.is_private:
        STATE["approved_users"].add(event.chat_id)
        STATE["pm_warns"].pop(event.chat_id, None)
        await safe_edit(event, "✅ <b>ᴜꜱᴇʀ ᴀᴘᴘʀᴏᴠᴇᴅ ʙʏ ʙᴏꜱꜱ.</b>")
    else:
        await safe_edit(event, "❌ <b>ᴛʜɪꜱ ᴄᴏᴍᴍᴀɴᴅ ᴡᴏʀᴋꜱ ᴏɴʟʏ ɪɴ ᴅᴍ.</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.autoreact (on|off)(?: (.+))?"))
async def autoreact_toggle(event):
    mode = event.pattern_match.group(1)
    emoji = event.pattern_match.group(2)
    if mode == "on":
        STATE["autoreact"] = True
        if emoji:
            STATE["autoreact_emoji"] = emoji.strip()
        await safe_edit(event, f"✨ <b>ᴀᴜᴛᴏ-ʀᴇᴀᴄᴛ ᴏɴ:</b> {html.escape(STATE['autoreact_emoji'])}")
    else:
        STATE["autoreact"] = False
        await safe_edit(event, "🔴 <b>ᴀᴜᴛᴏ-ʀᴇᴀᴄᴛ ᴏꜰꜰ</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.delog (on|off)$"))
async def delog_toggle(event):
    STATE["delog"] = event.pattern_match.group(1) == "on"
    status = "ᴏɴ 🟢" if STATE["delog"] else "ᴏꜰꜰ 🔴"
    await safe_edit(event, f"🕵️ <b>ᴅᴇʟᴇᴛᴇᴅ ᴍᴇꜱꜱᴀɢᴇ ʟᴏɢɢᴇʀ:</b> <code>{status}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.kwalert (on|off)(?: (.+))?"))
async def kwalert_toggle(event):
    mode = event.pattern_match.group(1)
    word = event.pattern_match.group(2)
    if mode == "on":
        STATE["kwalert"] = True
        if word:
            STATE["keywords"].add(word.lower().strip())
        words_str = html.escape(sc(", ".join(STATE["keywords"]) or "none"))
        await safe_edit(event, f"🔔 <b>ᴋᴇʏᴡᴏʀᴅ ᴀʟᴇʀᴛ ᴏɴ</b> | ᴡᴏʀᴅꜱ: <code>{words_str}</code>")
    else:
        STATE["kwalert"] = False
        await safe_edit(event, "🔕 <b>ᴋᴇʏᴡᴏʀᴅ ᴀʟᴇʀᴛ ᴏꜰꜰ</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.autofwd (on|off)$"))
async def autofwd_toggle(event):
    mode = event.pattern_match.group(1)
    if mode == "on":
        STATE["autofwd_chats"].add(event.chat_id)
        await safe_edit(event, "⏩ <b>ᴀᴜᴛᴏ-ꜰᴏʀᴡᴀʀᴅ ᴏɴ</b> <i>(ᴍᴇꜱꜱᴀɢᴇꜱ ᴡɪʟʟ ɢᴏ ᴛᴏ ꜱᴀᴠᴇᴅ ᴍᴇꜱꜱᴀɢᴇꜱ)</i>")
    else:
        STATE["autofwd_chats"].discard(event.chat_id)
        await safe_edit(event, "⏹️ <b>ᴀᴜᴛᴏ-ꜰᴏʀᴡᴀʀᴅ ᴏꜰꜰ</b> ꜰᴏʀ ᴛʜɪꜱ ᴄʜᴀᴛ.")


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.livebio (on|off)$"))
async def livebio_toggle(event):
    global LIVEBIO_TASK
    mode = event.pattern_match.group(1)
    if mode == "on":
        STATE["livebio"] = True
        if not LIVEBIO_TASK or LIVEBIO_TASK.done():
            LIVEBIO_TASK = asyncio.create_task(live_bio_loop())
        await safe_edit(event, "⏱️ <b>ʟɪᴠᴇ ʙɪᴏ ᴄʟᴏᴄᴋ ᴏɴ</b>")
    else:
        STATE["livebio"] = False
        if LIVEBIO_TASK and not LIVEBIO_TASK.done():
            LIVEBIO_TASK.cancel()
        await safe_edit(event, "🔴 <b>ʟɪᴠᴇ ʙɪᴏ ᴄʟᴏᴄᴋ ᴏꜰꜰ</b>")


async def live_bio_loop():
    while STATE["livebio"]:
        now = sc(datetime.now().strftime("%I:%M %p"))
        try:
            await client(functions.account.UpdateProfileRequest(about=f"⚡ ʙᴏꜱꜱ ᴏɴʟɪɴᴇ | 🕒 {now}"))
        except FloodWaitError as e:
            await asyncio.sleep(e.seconds)
        except Exception:
            pass
        await asyncio.sleep(60)


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.filter (\S+) (.+)"))
async def add_filter(event):
    word = event.pattern_match.group(1).lower()
    reply = sc(event.pattern_match.group(2))
    STATE["filters"][word] = reply
    await safe_edit(event, f"✅ <b>ꜰɪʟᴛᴇʀ ꜱᴀᴠᴇᴅ:</b> <code>{html.escape(sc(word))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.delfilter (\S+)"))
async def del_filter(event):
    word = event.pattern_match.group(1).lower()
    STATE["filters"].pop(word, None)
    await safe_edit(event, f"🗑️ <b>ꜰɪʟᴛᴇʀ ʀᴇᴍᴏᴠᴇᴅ:</b> <code>{html.escape(sc(word))}</code>")


# ==========================================
# 📥 INCOMING MESSAGE HANDLER
# ==========================================
@client.on(events.NewMessage(incoming=True))
async def incoming_handler(event):
    if STATE["delog"] and event.text:
        STATE["msg_cache"][event.id] = (event.chat_id, event.sender_id, event.text)
        if len(STATE["msg_cache"]) > 500:
            STATE["msg_cache"].pop(next(iter(STATE["msg_cache"])))

    if event.chat_id in STATE["autofwd_chats"]:
        try:
            await event.forward_to("me")
        except Exception:
            pass

    if event.sender_id in STATE["replyraid_users"] and RAD_MESSAGES:
        try:
            await event.reply(sc(random.choice(RAD_MESSAGES)))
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
                        f"🔔 <b>ᴋᴇʏᴡᴏʀᴅ '{html.escape(sc(kw))}' ᴅᴇᴛᴇᴄᴛᴇᴅ:</b>\n\n{html.escape(sc(event.text))}",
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
                    f"🌙 <b>ʙᴏꜱꜱ ɪꜱ ᴄᴜʀʀᴇɴᴛʟʏ ᴀꜰᴋ</b> ({mins}ᴍ ᴀɢᴏ)\n"
                    f"<b>ꜱᴛᴀᴛᴜꜱ:</b> <code>ʙᴏꜱꜱ {html.escape(STATE['afk_reason'])}</code>",
                    parse_mode="html",
                )
            except Exception:
                pass

    if STATE["pmpermit"] and event.is_private and event.sender_id not in STATE["approved_users"]:
        warns = STATE["pm_warns"].get(event.sender_id, 0) + 1
        STATE["pm_warns"][event.sender_id] = warns
        try:
            if warns >= 3:
                await event.reply("🚫 <b>ʙʟᴏᴄᴋᴇᴅ ꜰᴏʀ ꜱᴘᴀᴍᴍɪɴɢ ʙᴏꜱꜱ ᴅᴍ.</b>", parse_mode="html")
                await client(functions.contacts.BlockRequest(event.sender_id))
            else:
                await event.reply(
                    f"🛡️ <b>ʙᴏꜱꜱ ᴘᴍ ɢᴜᴀʀᴅ:</b> ᴘʟᴇᴀꜱᴇ ᴡᴀɪᴛ ꜰᴏʀ ʙᴏꜱꜱ ᴀᴘᴘʀᴏᴠᴀʟ. (ᴡᴀʀɴ {warns}/3)",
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
                    f"🗑️ <b>ᴅᴇʟᴇᴛᴇᴅ ᴍᴇꜱꜱᴀɢᴇ</b>\n"
                    f"• <b>ꜰʀᴏᴍ:</b> <code>{sender_id}</code>\n"
                    f"• <b>ᴛᴇxᴛ:</b> {html.escape(sc(text))}",
                    parse_mode="html",
                )
            except Exception:
                pass


# ==========================================
# 🛠️ GROUP & UTILITY TOOLS
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^\.purge$"))
async def purge_cmd(event):
    reply = await event.get_reply_message()
    if not reply:
        return await safe_edit(event, "❌ <b>ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴍᴇꜱꜱᴀɢᴇ ᴡɪᴛʜ .purge!</b>")
    try:
        msgs = [m.id async for m in client.iter_messages(event.chat_id, min_id=reply.id - 1)]
        await client.delete_messages(event.chat_id, msgs)
    except Exception as e:
        await safe_edit(event, f"❌ <b>ᴇʀʀᴏʀ:</b> <code>{html.escape(sc(str(e)))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.tagall(?: (.+))?"))
async def tagall_cmd(event):
    raw_text = event.pattern_match.group(1)
    text = f"📢 <b>{html.escape(sc(raw_text))}</b>" if raw_text else "📢 <b>ᴀᴛᴛᴇɴᴛɪᴏɴ ᴇᴠᴇʀʏᴏɴᴇ!</b>"
    await event.delete()
    mentions = []
    try:
        async for user in client.iter_participants(event.chat_id):
            if not user.bot:
                name = html.escape(sc(user.first_name or "User"))
                mentions.append(f"<a href='tg://user?id={user.id}'>{name}</a>")
            if len(mentions) == 5:
                await client.send_message(event.chat_id, f"{text}\n" + " ".join(mentions), parse_mode="html")
                mentions = []
                await asyncio.sleep(1.2)
        if mentions:
            await client.send_message(event.chat_id, f"{text}\n" + " ".join(mentions), parse_mode="html")
    except Exception:
        pass


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.save$"))
async def save_cmd(event):
    reply = await event.get_reply_message()
    if not reply or not reply.media:
        return await safe_edit(event, "❌ <b>ʀᴇᴘʟʏ ᴛᴏ ᴀɴʏ ᴍᴇᴅɪᴀ!</b>")
    await event.delete()
    file = None
    try:
        file = await reply.download_media()
        if file:
            await client.send_file("me", file, caption="🔒 <b>ꜱᴀᴠᴇᴅ ᴍᴇᴅɪᴀ</b>", parse_mode="html")
    except Exception:
        pass
    finally:
        if file and os.path.exists(file):
            os.remove(file)


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.q$"))
async def quote_cmd(event):
    reply = await event.get_reply_message()
    if not reply:
        return await safe_edit(event, "❌ <b>ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴍᴇꜱꜱᴀɢᴇ ᴡɪᴛʜ .q!</b>")
    await safe_edit(event, "🎨 <b>ᴄʀᴇᴀᴛɪɴɢ ǫᴜᴏᴛᴇ ꜱᴛɪᴄᴋᴇʀ...</b>")
    try:
        async with client.conversation("@QuotLyBot", timeout=15) as conv:
            await reply.forward_to("@QuotLyBot")
            resp = await conv.get_response()
            if resp and resp.media:
                await client.send_file(event.chat_id, resp.media, reply_to=reply.id)
                await event.delete()
            else:
                await safe_edit(event, "❌ <b>ᴄᴏᴜʟᴅ ɴᴏᴛ ᴄʀᴇᴀᴛᴇ ꜱᴛɪᴄᴋᴇʀ.</b>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>ǫᴜᴏᴛᴇ ᴇʀʀᴏʀ:</b> <code>{html.escape(sc(str(e)))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.id$"))
async def id_cmd(event):
    reply = await event.get_reply_message()
    uid = reply.sender_id if reply else event.sender_id
    await safe_edit(
        event,
        f"🆔 <b>ᴄʜᴀᴛ ɪᴅ:</b> <code>{event.chat_id}</code>\n🆔 <b>ᴜꜱᴇʀ ɪᴅ:</b> <code>{uid}</code>",
    )


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.info$"))
async def info_cmd(event):
    reply = await event.get_reply_message()
    try:
        user = await client.get_entity(reply.sender_id if reply else event.sender_id)
        fname = html.escape(sc(getattr(user, "first_name", "") or "N/A"))
        uname = getattr(user, "username", None)
        uname_str = f"@{html.escape(uname)}" if uname else "ɴᴏɴᴇ"
        await safe_edit(
            event,
            f"👤 <b>ᴜꜱᴇʀ ɪɴꜰᴏ</b>\n"
            f"• <b>ɴᴀᴍᴇ:</b> {fname}\n"
            f"• <b>ᴜꜱᴇʀɴᴀᴍᴇ:</b> {uname_str}\n"
            f"• <b>ɪᴅ:</b> <code>{user.id}</code>",
        )
    except Exception as e:
        await safe_edit(event, f"❌ <b>ᴇʀʀᴏʀ:</b> <code>{html.escape(sc(str(e)))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.tr (\w+)$"))
async def tr_cmd(event):
    lang = event.pattern_match.group(1)
    reply = await event.get_reply_message()
    if not reply or not reply.text:
        return await safe_edit(event, "❌ <b>ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴛᴇxᴛ ᴍᴇꜱꜱᴀɢᴇ!</b>")
    try:
        translated = await asyncio.to_thread(_translate_sync, reply.text, lang)
        await safe_edit(
            event,
            f"🌐 <b>ᴛʀᴀɴꜱʟᴀᴛᴇᴅ ({html.escape(sc(lang))}):</b>\n\n{html.escape(sc(translated))}",
        )
    except Exception as e:
        await safe_edit(event, f"❌ <b>ᴛʀᴀɴꜱʟᴀᴛᴇ ᴇʀʀᴏʀ:</b> <code>{html.escape(sc(str(e)))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.tts (.+)"))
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


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.zombies$"))
async def zombies_cmd(event):
    removed = 0
    try:
        async for user in client.iter_participants(event.chat_id):
            if user.deleted:
                try:
                    await client.kick_participant(event.chat_id, user.id)
                    removed += 1
                except Exception:
                    pass
        await safe_edit(event, f"🧟 <b>ᴄʟᴇᴀɴᴇᴅ <code>{removed}</code> ᴅᴇʟᴇᴛᴇᴅ ᴀᴄᴄᴏᴜɴᴛꜱ.</b>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>ᴇʀʀᴏʀ:</b> <code>{html.escape(sc(str(e)))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.ban$"))
async def ban_cmd(event):
    reply = await event.get_reply_message()
    if not reply:
        return await safe_edit(event, "❌ <b>ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴜꜱᴇʀ ᴍᴇꜱꜱᴀɢᴇ!</b>")
    try:
        await client.edit_permissions(event.chat_id, reply.sender_id, view_messages=False)
        await safe_edit(event, "🔨 <b>ᴜꜱᴇʀ ʙᴀɴɴᴇᴅ ʙʏ ʙᴏꜱꜱ.</b>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>ᴇʀʀᴏʀ:</b> <code>{html.escape(sc(str(e)))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.unban$"))
async def unban_cmd(event):
    reply = await event.get_reply_message()
    if not reply:
        return await safe_edit(event, "❌ <b>ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴜꜱᴇʀ ᴍᴇꜱꜱᴀɢᴇ!</b>")
    try:
        await client.edit_permissions(event.chat_id, reply.sender_id, view_messages=True)
        await safe_edit(event, "✅ <b>ᴜꜱᴇʀ ᴜɴʙᴀɴɴᴇᴅ ʙʏ ʙᴏꜱꜱ.</b>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>ᴇʀʀᴏʀ:</b> <code>{html.escape(sc(str(e)))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.mute$"))
async def mute_cmd(event):
    reply = await event.get_reply_message()
    if not reply:
        return await safe_edit(event, "❌ <b>ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴜꜱᴇʀ ᴍᴇꜱꜱᴀɢᴇ!</b>")
    try:
        await client.edit_permissions(event.chat_id, reply.sender_id, send_messages=False)
        await safe_edit(event, "🔇 <b>ᴜꜱᴇʀ ᴍᴜᴛᴇᴅ ʙʏ ʙᴏꜱꜱ.</b>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>ᴇʀʀᴏʀ:</b> <code>{html.escape(sc(str(e)))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.unmute$"))
async def unmute_cmd(event):
    reply = await event.get_reply_message()
    if not reply:
        return await safe_edit(event, "❌ <b>ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴜꜱᴇʀ ᴍᴇꜱꜱᴀɢᴇ!</b>")
    try:
        await client.edit_permissions(event.chat_id, reply.sender_id, send_messages=True)
        await safe_edit(event, "🔊 <b>ᴜꜱᴇʀ ᴜɴᴍᴜᴛᴇᴅ ʙʏ ʙᴏꜱꜱ.</b>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>ᴇʀʀᴏʀ:</b> <code>{html.escape(sc(str(e)))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.pin$"))
async def pin_cmd(event):
    reply = await event.get_reply_message()
    if not reply:
        return await safe_edit(event, "❌ <b>ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴍᴇꜱꜱᴀɢᴇ!</b>")
    try:
        await client.pin_message(event.chat_id, reply.id)
        await safe_edit(event, "📌 <b>ᴍᴇꜱꜱᴀɢᴇ ᴘɪɴɴᴇᴅ.</b>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>ᴇʀʀᴏʀ:</b> <code>{html.escape(sc(str(e)))}</code>")


# ==========================================
# 🎭 FUN & FLEX TOOLS
# ==========================================
@client.on(events.NewMessage(outgoing=True, pattern=r"^\.type (.+)"))
async def type_cmd(event):
    text = sc(event.pattern_match.group(1))
    out = ""
    for ch in text:
        out += ch
        await safe_edit(event, out + "▌", parse_mode=None)
        await asyncio.sleep(0.08)
    await safe_edit(event, out, parse_mode=None)


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.mock$"))
async def mock_cmd(event):
    reply = await event.get_reply_message()
    if reply and reply.text:
        mocked = "".join(c.upper() if i % 2 else c.lower() for i, c in enumerate(reply.text))
        await safe_edit(event, mocked, parse_mode=None)


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.fake (typing|voice|game)$"))
async def fake_cmd(event):
    act = event.pattern_match.group(1)
    await event.delete()
    mapping = {"typing": "typing", "voice": "record-audio", "game": "game"}
    async with client.action(event.chat_id, mapping[act]):
        await asyncio.sleep(15)


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.clone$"))
async def clone_cmd(event):
    reply = await event.get_reply_message()
    if not reply:
        return await safe_edit(event, "❌ <b>ʀᴇᴘʟʏ ᴛᴏ ᴀ ᴜꜱᴇʀ ᴍᴇꜱꜱᴀɢᴇ!</b>")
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
        await safe_edit(event, "🎭 <b>ᴘʀᴏꜰɪʟᴇ ᴄʟᴏɴᴇᴅ!</b>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>ᴇʀʀᴏʀ:</b> <code>{html.escape(sc(str(e)))}</code>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.revert$"))
async def revert_cmd(event):
    if STATE["orig_profile"]:
        fn, ln = STATE["orig_profile"]
        try:
            await client(functions.account.UpdateProfileRequest(first_name=fn, last_name=ln))
            await safe_edit(event, "✅ <b>ᴏʀɪɢɪɴᴀʟ ᴘʀᴏꜰɪʟᴇ ʀᴇꜱᴛᴏʀᴇᴅ!</b>")
        except Exception as e:
            await safe_edit(event, f"❌ <b>ᴇʀʀᴏʀ:</b> <code>{html.escape(sc(str(e)))}</code>")
    else:
        await safe_edit(event, "❌ <b>ɴᴏ ᴏʀɪɢɪɴᴀʟ ᴘʀᴏꜰɪʟᴇ ꜱᴀᴠᴇᴅ.</b>")


@client.on(events.NewMessage(outgoing=True, pattern=r"^\.eval (.+)"))
async def eval_cmd(event):
    code_str = event.pattern_match.group(1)
    try:
        res = eval(code_str)
        out = html.escape(str(res)[:3500])
        await safe_edit(event, f"💻 <b>ᴏᴜᴛᴘᴜᴛ:</b>\n<code>{out}</code>")
    except Exception as e:
        await safe_edit(event, f"❌ <b>ᴇʀʀᴏʀ:</b>\n<code>{html.escape(sc(str(e)))}</code>")


# ==========================================
# 🚀 START USERBOT & AUTO-SEND GUIDE TO SAVED MESSAGES
# ==========================================
async def start_bot():
    await client.start()
    print("⚡ Boss Ultra-Fast Userbot is Online!")

    guide_msg = await client.send_message(
        "me",
        f"🚀 <b>ʙᴏꜱꜱ ᴜꜱᴇʀʙᴏᴛ ꜱᴛᴀʀᴛᴇᴅ ꜱᴜᴄᴄᴇꜱꜱꜰᴜʟʟʏ!</b>\n"
        f"{HELP_TEXT}\n"
        f"<b>📌 ǫᴜɪᴄᴋ ᴇxᴀᴍᴘʟᴇꜱ:</b>\n"
        f"• <code>.spam 50 Hello</code> — ꜱᴇɴᴅꜱ ʜᴇʟʟᴏ ɪɴ 25x ᴜʟᴛʀᴀ-ꜰᴀꜱᴛ ʙᴜʀꜱᴛꜱ\n"
        f"• <code>.delayspam 2 10 Hi</code> — ꜱᴇɴᴅꜱ ʜɪ ᴇᴠᴇʀʏ 2 ꜱᴇᴄᴏɴᴅꜱ\n"
        f"• <code>.rad 30</code> — ᴜʟᴛʀᴀ-ꜰᴀꜱᴛ ꜱᴘᴀᴍ ꜰʀᴏᴍ ʏᴏᴜʀ ᴄᴜꜱᴛᴏᴍ ʟɪꜱᴛ\n"
        f"• <code>.stkspam 25</code> — ᴜʟᴛʀᴀ-ꜰᴀꜱᴛ ᴄᴜꜱᴛᴏᴍ ꜱᴛɪᴄᴋᴇʀ ʙᴜʀꜱᴛ\n"
        f"• <code>.dl https://instagram.com/reel/...</code> — ᴅᴏᴡɴʟᴏᴀᴅ ᴠɪᴅᴇᴏ\n"
        f"• <code>.afk on sleeping</code> — ᴀᴜᴛᴏ-ʀᴇᴘʟʏ: ʙᴏꜱꜱ ꜱʟᴇᴇᴘɪɴɢ\n"
        f"• <code>.love</code> | <code>.hug</code> | <code>.heart</code> | <code>.kiss</code> — ᴄᴜᴛᴇ ᴀɴɪᴍᴀᴛɪᴏɴꜱ\n"
        f"• <code>.stop</code> — ꜱᴛᴏᴘ ᴀɴʏ ꜱᴘᴀᴍ ɪɴꜱᴛᴀɴᴛʟʏ",
        parse_mode="html",
    )
    try:
        await client.pin_message("me", guide_msg.id)
    except Exception:
        pass

    await client.run_until_disconnected()


if __name__ == "__main__":
    client.loop.run_until_complete(start_bot())
