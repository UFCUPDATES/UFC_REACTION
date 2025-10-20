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

# ✅ Use uvloop for better performance (non-Windows)
if platform.system() != "Windows":
    import uvloop
    uvloop.install()

# Flask setup
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is running fine ✅"

def run_flask():
    app.run(host="0.0.0.0", port=8000)

async def anony_boot():
    try:
        await PratikBots.start()
        try:
            await PratikBots.send_message(int(OWNER_ID), f"**{PratikBots.mention} is started ✅**")
        except Exception:
            LOGGER.info("Bot started, but failed to notify owner.")

        await load_clone_owners()
        asyncio.create_task(restart_bots())

        # Import all modules
        for all_module in ALL_MODULES:
            importlib.import_module(f"PratikBots.modules.{all_module}")
            LOGGER.info(f"Imported module: {all_module}")

        # Set commands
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

        LOGGER.info(f"@{PratikBots.username} started successfully.")

        # Keep bot alive
        await idle()

    except Exception as ex:
        LOGGER.error(f"Startup failed: {ex}")

    finally:
        await PratikBots.stop()
        LOGGER.info("Bot stopped.")


if __name__ == "__main__":
    # Flask in a daemon thread
    threading.Thread(target=run_flask, daemon=True).start()

    # ✅ Run bot safely in Python 3.10+
    asyncio.run(anony_boot())