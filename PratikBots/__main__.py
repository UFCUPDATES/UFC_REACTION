import asyncio
import importlib
import threading
import platform
import os
from flask import Flask
from pyrogram import idle
from pyrogram.types import BotCommand

# ✅ Import from proper module structure
from PratikBots import LOGGER, load_clone_owners
from PratikBots.bot import PratikBot  # Class defined in bot.py
from PratikBots.modules import ALL_MODULES
from PratikBots.modules.Clone import restart_bots
import config
from config import OWNER_ID

# -------------------- Flask setup -------------------- #
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is running fine ✅"

def run_flask():
    port = int(os.environ.get("PORT", 8000))
    app.run(host="0.0.0.0", port=port)

# -------------------- Bot startup -------------------- #
async def anony_boot():
    try:
        # Start bot
        await PratikBot.start()  # Note: Class instance if needed

        # Notify owner
        try:
            await PratikBot.send_message(int(OWNER_ID), f"**{getattr(PratikBot, 'mention', 'Bot')} is started ✅**")
        except Exception:
            LOGGER.info("Bot started, but failed to notify owner.")

        # Load clone owners
        await load_clone_owners()

        # Restart cloned bots safely
        await restart_bots()

        # Import modules dynamically
        for all_module in ALL_MODULES:
            importlib.import_module(f"PratikBots.modules.{all_module}")
            LOGGER.info(f"Imported module: {all_module}")

        # Set bot commands
        try:
            await PratikBot.set_bot_commands([
                BotCommand("start", "Start the bot"),
                BotCommand("clone", "Make your own reaction bot"),
                BotCommand("cloned", "Get cloned bot list"),
                BotCommand("ping", "Check bot status"),
                BotCommand("id", "Get user ID"),
                BotCommand("stats", "Bot stats"),
                BotCommand("gcast", "Broadcast message"),
            ])
        except Exception as ex:
            LOGGER.error(f"Failed to set bot commands: {ex}")

        LOGGER.info(f"@{getattr(PratikBot, 'username', 'Unknown')} started successfully.")

        # Keep bot running
        await idle()

    except Exception as ex:
        LOGGER.error(f"Startup failed: {ex}")
    finally:
        # Safe stop
        try:
            await PratikBot.stop()
        except Exception:
            pass

# -------------------- Main -------------------- #
if __name__ == "__main__":
    threading.Thread(target=run_flask, daemon=True).start()

    # UVLoop + Asyncio fix
    if platform.system() != "Windows":
        import uvloop
        loop = uvloop.new_event_loop()
    else:
        loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    try:
        loop.run_until_complete(anony_boot())
    finally:
        pending = asyncio.all_tasks(loop=loop)
        for task in pending:
            task.cancel()
        loop.run_until_complete(asyncio.gather(*pending, return_exceptions=True))
        loop.close()
