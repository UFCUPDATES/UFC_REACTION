import asyncio
import importlib
import threading
import platform
from flask import Flask
from pyrogram import idle
from pyrogram.types import BotCommand

import config
from config import OWNER_ID
from PratikBots import LOGGER, PratikBots, load_clone_owners
from PratikBots.modules import ALL_MODULES
from PratikBots.modules.Clone import restart_bots

# ❌ Do not install uvloop with asyncio.run()
# if platform.system() != "Windows":
#     import uvloop
#     uvloop.install()

# Flask setup
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is running fine ✅"

def run_flask():
    app.run(host="0.0.0.0", port=8000)

async def anony_boot():
    try:
        # Start the bot
        await PratikBots.start()

        # Notify owner safely
        try:
            owner_id = int(OWNER_ID)
            mention = getattr(PratikBots, "mention", "Bot")
            await PratikBots.send_message(owner_id, f"**{mention} is started ✅**")
        except Exception:
            LOGGER.info("Bot started, but failed to notify owner.")

        # Load clone owners safely
        try:
            await load_clone_owners()
            asyncio.create_task(restart_bots())
        except Exception as e:
            LOGGER.error(f"Clone startup failed: {e}")

        # Import all modules dynamically
        for all_module in ALL_MODULES:
            try:
                importlib.import_module(f"PratikBots.modules.{all_module}")
                LOGGER.info(f"Imported module: {all_module}")
            except Exception as e:
                LOGGER.error(f"Failed to import module {all_module}: {e}")

        # Set bot commands
        try:
            await PratikBots.set_bot_commands([
                BotCommand("start", "Start the bot"),
                BotCommand("clone", "Make your own reaction bot"),
                BotCommand("cloned", "Get cloned bot list"),
                BotCommand("ping", "Check bot status"),
                BotCommand("id", "Get user ID"),
                BotCommand("stats", "Bot stats"),
                BotCommand("gcast", "Broadcast message"),
            ])
            LOGGER.info("Bot commands set successfully.")
        except Exception as ex:
            LOGGER.error(f"Failed to set bot commands: {ex}")

        # Log bot username safely
        try:
            username = getattr(PratikBots, "username", "UnknownBot")
            LOGGER.info(f"@{username} started successfully.")
        except Exception:
            LOGGER.info("Bot started, but username not available.")

        # Keep bot running
        await idle()

    except Exception as ex:
        LOGGER.error(f"Startup failed: {ex}")

if __name__ == "__main__":
    # Run Flask in background thread
    threading.Thread(target=run_flask, daemon=True).start()

    # Start bot in asyncio loop
    asyncio.run(anony_boot())