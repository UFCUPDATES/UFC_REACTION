import asyncio
import importlib
import threading
from flask import Flask
from pyrogram import idle
from pyrogram.types import BotCommand

import config
from config import OWNER_ID
from PratikBots import LOGGER, PratikBots, load_clone_owners
from PratikBots.modules import ALL_MODULES
from PratikBots.modules.Clone import restart_bots

# --------------------------
# Flask setup (background)
# --------------------------
app = Flask(__name__)

@app.route("/")
def home():
    return "Bot is running fine ✅"

def run_flask():
    # Run Flask without blocking
    app.run(host="0.0.0.0", port=8000)

# --------------------------
# Pyrogram startup
# --------------------------
async def anony_boot():
    try:
        # Start main bot
        await PratikBots.start()
        try:
            await PratikBots.send_message(int(OWNER_ID), f"**{PratikBots.mention} is started ✅**")
        except Exception:
            LOGGER.info("Bot started, but failed to notify owner.")

        # Load clone owners
        await load_clone_owners()

        # Restart clone bots safely in same loop
        asyncio.create_task(restart_bots())

        # Import all modules dynamically
        for module_name in ALL_MODULES:
            importlib.import_module(f"PratikBots.modules.{module_name}")
            LOGGER.info(f"Imported module: {module_name}")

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

        # Keep bot alive
        await idle()

    except Exception as ex:
        LOGGER.error(f"Startup failed: {ex}")

# --------------------------
# Main entry point
# --------------------------
if __name__ == "__main__":
    # Run Flask in background thread
    flask_thread = threading.Thread(target=run_flask, daemon=True)
    flask_thread.start()

    # Run Pyrogram bot in same asyncio loop
    asyncio.run(anony_boot())