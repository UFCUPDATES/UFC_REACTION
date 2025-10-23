from pyrogram import Client, filters
from pyrogram.types import Message
from pyrogram.errors import FloodWait, RPCError
import random
import asyncio
import time

# Your original emoji list
EMOJIS = [
    "🥰", "❤️", "😁", "💋", "😱", "😘", "❤️‍🔥", "👌", "🫡",
    "😍", "🫣", "🥶", "⚡", "🙈", "💯", "😎", "👀", "🥳",
    "🙊", "🎉", "🙏", "🙉"
]

# Hacker emojis you asked to add
HACKER_EMOJIS = [
    "💻", "👨‍💻", "👩‍💻", "🧠", "⚡", "🛰️", "🚀", "🕶️", "🔐", "📡",
    "🖥️", "⌨️", "🧬", "💾", "🧰", "🪄", "🦾", "🤖", "🌐", "📱",
    "🟦", "🟩", "🟪", "🔹", "🔸", "💠"
]

# Merge lists for more variety (remove duplicates if any)
ALL_EMOJIS = list(dict.fromkeys(EMOJIS + HACKER_EMOJIS))

# Simple per-chat cooldown to avoid reaction flooding
_chat_cooldown = {}          # chat_id -> last_reaction_timestamp (float)
_COOLDOWN_SECONDS = 0.8      # minimal seconds between reacts in same chat
_lock = asyncio.Lock()       # to protect cooldown dict in async env

@Client.on_message(filters.incoming & ~filters.edited)
async def react_to_messages(client: Client, message: Message):
    try:
        # 1) Basic filters: skip service messages, anonymous, bots, and commands
        if message.service:
            return
        if message.from_user is None:
            return
        if getattr(message.from_user, "is_bot", False):
            return
        # Avoid reacting to your own messages (if using userbot) or the bot account
        me = await client.get_me()
        if message.from_user.id == me.id:
            return
        # Skip commands (starting with '/')
        text = (message.text or message.caption or "")
        if text.strip().startswith("/"):
            return

        # 2) Per-chat cooldown check
        chat_id = message.chat.id
        now = time.time()
        async with _lock:
            last = _chat_cooldown.get(chat_id, 0)
            if now - last < _COOLDOWN_SECONDS:
                # too soon in this chat — skip reacting
                return
            # reserve slot (prevents race conditions)
            _chat_cooldown[chat_id] = now

        # 3) Small randomized delay to look natural and avoid rate-limits
        await asyncio.sleep(random.uniform(0.15, 0.6))

        # 4) Choose random emoji and react
        emoji = random.choice(ALL_EMOJIS)
        await message.react(emoji)

    except FloodWait as fw:
        # If Telegram asks to wait, sleep for required seconds
        print(f"⚠️ FloodWait: sleeping for {fw.x} seconds")
        await asyncio.sleep(fw.x)
    except RPCError as rpc_err:
        # Generic pyrogram/MTProto errors (forbidden, bad request, etc.)
        print(f"⚠️ RPCError while reacting ({message.chat.id}): {rpc_err}")
    except Exception as e:
        # Catch-all (do not crash your bot)
        print(f"⚠️ Unexpected error reacting to message ({message.chat.id}): {e}")
    finally:
        # Optional: cleanup cooldown entries older than some threshold to avoid unbounded growth
        # (non-blocking clean)
        try:
            async with _lock:
                # remove entries older than 300 seconds
                cutoff = time.time() - 300
                keys_to_del = [k for k, v in _chat_cooldown.items() if v < cutoff]
                for k in keys_to_del:
                    del _chat_cooldown[k]
        except Exception:
            pass
