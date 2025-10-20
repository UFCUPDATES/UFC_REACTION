import sys
import asyncio
import importlib
import threading
from flask import Flask
import config
from pyrogram import idle
from pyrogram.types import BotCommand
from config import OWNER_ID
from PratikBots import LOGGER, PratikBots, load_clone_owners
from PratikBots.modules import ALL_MODULES
from PratikBots.modules.Clone import restart_bots

# ✅ Fix uvloop + async loop setup
import platform
if platform.system() != "Windows":
    import uvloop
    uvloop.install()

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
            LOGGER.info(f"Bot started, but failed to notify owner.")

        # Load clone owners after bot start
        await load_clone_owners()

        # Start clone restart process
        asyncio.create_task(restart_bots())

        # Import modules AFTER start
        for all_module in ALL_MODULES:
            importlib.import_module("PratikBots.modules." + all_module)
            LOGGER.info(f"Imported module: {all_module}")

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

        LOGGER.info(f"@{PratikBots.username} started successfully.")
        await idle()

    except Exception as ex:
        LOGGER.error(f"Startup failed: {ex}")


if __name__ == "__main__":
    # Run Flask in background
    threading.Thread(target=run_flask).start()

    # ✅ Fix: use asyncio.run (auto event loop handling)
    asyncio.run(anony_boot())

    LOGGER.info("Stopping PratikBots bot...")