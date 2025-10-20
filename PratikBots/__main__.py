import asyncio
import importlib
import threading
import platform
from flask import Flask
from pyrogram import idle
from pyrogram.types import BotCommand
from PratikBots import LOGGER, PratikBots, load_clone_owners
from PratikBots.modules import ALL_MODULES
from PratikBots.modules.Clone import restart_bots
import config
from config import OWNER_ID

# Flask setup
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is running fine ✅"

def run_flask():
    app.run(host="0.0.0.0", port=8000)

async def anony_boot():
    try:
        # Start bot
        await PratikBots.start()

        # Notify owner
        try:
            await PratikBots.send_message(int(OWNER_ID), f"**{getattr(PratikBots, 'mention', 'Bot')} is started ✅**")
        except Exception:
            LOGGER.info("Bot started, but failed to notify owner.")

        # Load clones
        await load_clone_owners()
        asyncio.create_task(restart_bots())

        # Import modules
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
        except Exception as ex:
            LOGGER.error(f"Failed to set bot commands: {ex}")

        LOGGER.info(f"@{getattr(PratikBots, 'username', 'Unknown')} started successfully.")
        await idle()

    except Exception as ex:
        LOGGER.error(f"Startup failed: {ex}")

if __name__ == "__main__":
    # Flask thread
    threading.Thread(target=run_flask, daemon=True).start()

    # ✅ Fix: create a proper event loop and set it manually
    if platform.system() != "Windows":
        import uvloop
        loop = uvloop.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(anony_boot())
    else:
        asyncio.run(anony_boot())